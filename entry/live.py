from asgiref.sync import async_to_sync
from channels.db import database_sync_to_async
from channels.generic.websocket import AsyncJsonWebsocketConsumer
from channels.layers import get_channel_layer
from django.core.cache import cache
from django.utils import timezone

from .models import Karaoke, Team

GROUP = "game"
KEY_STAGE = "gn:stage"
KEY_TIMER = "gn:timer_ends"
KEY_WINNER = "gn:winner_mode"
KEY_TV_MODE = "gn:tv_mode"
KEY_DJ = "gn:dj"

STATE_TTL = 60 * 60 * 12
TV_MODES = {"board", "stage", "qr", "karaoke", "winner"}


def teams_data():
    return list(
        Team.objects.order_by("-score", "name").values("id", "name", "color", "score")
    )


def default_dj_state():
    return {
        "holder_type": "admin",
        "holder_id": None,
        "holder_name": "Host / Admin",
        "team_name": "Control Room",
        "team_color": "#38bdf8",
        "title": "",
        "url": "",
        "playing": False,
        "updated_at": timezone.now().isoformat(),
    }


def get_dj_state():
    data = cache.get(KEY_DJ)
    if not isinstance(data, dict):
        return default_dj_state()
    merged = default_dj_state()
    merged.update(data)
    return merged


def set_dj_state(patch: dict):
    current = get_dj_state()
    current.update(patch)
    current["updated_at"] = timezone.now().isoformat()
    cache.set(KEY_DJ, current, timeout=STATE_TTL)
    broadcast()
    return current


def get_tv_mode():
    mode = cache.get(KEY_TV_MODE)
    if mode in TV_MODES:
        return mode
    if cache.get(KEY_WINNER):
        return "winner"
    return "board"


def set_tv_mode(mode: str):
    target = mode if mode in TV_MODES else "board"
    cache.set(KEY_TV_MODE, target, timeout=STATE_TTL)
    cache.set(KEY_WINNER, target == "winner", timeout=STATE_TTL)
    broadcast()
    return target


def set_stage(payload):
    cache.set(KEY_STAGE, payload, timeout=STATE_TTL)
    if payload:
        cache.set(KEY_TV_MODE, "stage", timeout=STATE_TTL)
        cache.set(KEY_WINNER, False, timeout=STATE_TTL)
    broadcast()


def clear_stage():
    cache.delete(KEY_STAGE)
    cache.delete(KEY_TIMER)
    if get_tv_mode() == "stage":
        cache.set(KEY_TV_MODE, "board", timeout=STATE_TTL)
    broadcast()


def set_timer(seconds):
    sec = max(1, int(seconds))
    ends = timezone.now() + timezone.timedelta(seconds=sec)
    cache.set(KEY_TIMER, ends.isoformat(), timeout=STATE_TTL)
    send(
        {
            "timer": sec,
            "timer_ends": ends.isoformat(),
            "tv_mode": get_tv_mode(),
        }
    )


def set_winner_mode(enabled: bool):
    set_tv_mode("winner" if enabled else "board")


def _timer_left_seconds():
    ends_raw = cache.get(KEY_TIMER)
    if not ends_raw:
        return 0
    try:
        dt = timezone.datetime.fromisoformat(ends_raw)
        if timezone.is_naive(dt):
            dt = timezone.make_aware(dt)
        return max(0, int((dt - timezone.now()).total_seconds()))
    except (ValueError, TypeError):
        return 0


def game_data():
    karaoke_obj = Karaoke.objects.select_related("team").order_by("-id").first()
    karaoke = None
    if karaoke_obj:
        raw_scores = karaoke_obj.scores or {}
        karaoke = {
            "id": karaoke_obj.id,
            "team": karaoke_obj.team.name,
            "scores": list(raw_scores.values()) if isinstance(raw_scores, dict) else [],
            "done": karaoke_obj.done,
            "average": karaoke_obj.average,
            "left": karaoke_obj.left,
        }

    tv_mode = get_tv_mode()
    return {
        "teams": teams_data(),
        "karaoke": karaoke,
        "stage": cache.get(KEY_STAGE),
        "timer_left": _timer_left_seconds(),
        "tv_mode": tv_mode,
        "winner_mode": tv_mode == "winner",
        "dj": get_dj_state(),
    }


def broadcast(sound=None):
    layer = get_channel_layer()
    if not layer:
        return
    payload = {"type": "update", **game_data()}
    if sound:
        payload["sound"] = sound
    async_to_sync(layer.group_send)(GROUP, payload)


def send(payload):
    layer = get_channel_layer()
    if not layer:
        return
    async_to_sync(layer.group_send)(GROUP, {"type": "update", **payload})


class GameConsumer(AsyncJsonWebsocketConsumer):
    async def connect(self):
        await self.channel_layer.group_add(GROUP, self.channel_name)
        await self.accept()
        snapshot = await database_sync_to_async(game_data)()
        await self.send_json(snapshot)

    async def disconnect(self, code):
        await self.channel_layer.group_discard(GROUP, self.channel_name)

    async def update(self, event):
        data = {k: v for k, v in event.items() if k != "type"}
        await self.send_json(data)