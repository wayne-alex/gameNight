import math
import time
from collections import Counter

from asgiref.sync import async_to_sync
from channels.db import database_sync_to_async
from channels.generic.websocket import AsyncJsonWebsocketConsumer
from channels.layers import get_channel_layer
from django.core.cache import cache

from .models import AWARDS, Game, Player, ScoreEvent, Team, Vote, Wish

TTL = 60 * 60 * 24


def put(key, value):
    cache.set("gn:" + key, value, TTL)


def get(key, default=None):
    value = cache.get("gn:" + key)
    return default if value is None else value


def buzz():
    return get("buzz") or {"open": False, "list": [], "tried": [], "only": None}


def awards():
    out = []
    for key, title in AWARDS.items():
        tally = Counter(v.choice.name for v in Vote.objects.filter(category=key).select_related("choice"))
        top = max(tally.values(), default=0)
        out.append({"title": title, "names": [n for n, c in tally.items() if c == top], "votes": top})
    return out


def state():
    games = list(Game.objects.order_by("order", "name"))
    i = next((n for n, g in enumerate(games) if g.id == get("game")), None)
    return {
        "teams": [{"id": t.id, "name": t.name, "color": t.color, "score": t.score,
                   "members": [p.name for p in t.players.all()]}
                  for t in Team.objects.prefetch_related("players").order_by("-score", "name")],
        "buzz": buzz(),
        "guests": Player.objects.count(),
        "games": [g.name for g in games],
        "message": get("message", ""),
        "mute": get("mute", False),
        "double": get("double", False),
        "voting": get("voting", False),
        "votes": Vote.objects.count(),
        "awards": awards() if get("mode") == "awards" else [],
        "pick": get("pick"),
        "tid": get("timer"),
        "left": max(0, math.ceil((get("timer") or 0) - time.time())),
        "wishes": [f"{w.text} ({w.player.name})" for w in Wish.objects.filter(approved=True).select_related("player").order_by("-id")[:15]],
        "pending": Wish.objects.filter(approved=False).count(),
        "stage": get("stage"),
        "mode": get("mode", "board"),
        "now": games[i].name if i is not None else "",
        "next": games[i + 1].name if i is not None and i + 1 < len(games) else "",
        "history": [
            {"team": e.team.name, "points": e.points, "game": e.game}
            for e in ScoreEvent.objects.select_related("team").order_by("-id")[:12]
        ],
    }


def broadcast(**extra):
    async_to_sync(get_channel_layer().group_send)("game", {"type": "update", "data": {**state(), **extra}})


class GameConsumer(AsyncJsonWebsocketConsumer):
    async def connect(self):
        await self.channel_layer.group_add("game", self.channel_name)
        await self.accept()
        await self.send_json(await database_sync_to_async(state)())

    async def disconnect(self, code):
        await self.channel_layer.group_discard("game", self.channel_name)

    async def update(self, event):
        await self.send_json(event["data"])
