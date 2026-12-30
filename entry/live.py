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


def teams_data():
    return list(Team.objects.order_by("-score", "name").values("id", "name", "color", "score"))


def set_stage(payload):
    cache.set(KEY_STAGE, payload, timeout=60 * 60 * 12)
    send({"stage": payload})


def set_timer(seconds):
    sec = max(1, int(seconds))
    ends = timezone.now() + timezone.timedelta(seconds=sec)
    cache.set(KEY_TIMER, ends.isoformat(), timeout=60 * 60 * 12)
    send({"timer": sec, "timer_ends": ends.isoformat()})


def set_winner_mode(enabled: bool):
    cache.set(KEY_WINNER, bool(enabled), timeout=60 * 60 * 12)
    broadcast()


def game_data():
    k = Karaoke.objects.select_related("team").order_by("-id").first()
    karaoke = None
    if k:
        karaoke = {
            "team": k.team.name,
            "scores": list((k.scores or {}).values()),
            "done": k.done,
            "average": k.average,
            "left": k.left,
        }

    timer_left = 0
    ends_raw = cache.get(KEY_TIMER)
    if ends_raw:
        try:
            dt = timezone.datetime.fromisoformat(ends_raw)
            if timezone.is_naive(dt):
                dt = timezone.make_aware(dt)
            timer_left = max(0, int((dt - timezone.now()).total_seconds()))
        except ValueError:
            timer_left = 0

    return {
        "teams": teams_data(),
        "karaoke": karaoke,
        "stage": cache.get(KEY_STAGE),
        "timer_left": timer_left,
        "winner_mode": bool(cache.get(KEY_WINNER, False)),
    }


def broadcast(sound=None):
    layer = get_channel_layer()
    if not layer:
        return
    async_to_sync(layer.group_send)(GROUP, {"type": "update", "sound": sound, **game_data()})


def send(payload):
    layer = get_channel_layer()
    if not layer:
        return
    async_to_sync(layer.group_send)(GROUP, {"type": "update", **payload})


class GameConsumer(AsyncJsonWebsocketConsumer):
    async def connect(self):
        await self.channel_layer.group_add(GROUP, self.channel_name)
        await self.accept()
        await self.send_json(await database_sync_to_async(game_data)())

    async def disconnect(self, code):
        await self.channel_layer.group_discard(GROUP, self.channel_name)

    async def update(self, event):
        await self.send_json({k: v for k, v in event.items() if k != "type"})