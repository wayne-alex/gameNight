from asgiref.sync import async_to_sync
from channels.db import database_sync_to_async
from channels.generic.websocket import AsyncJsonWebsocketConsumer
from channels.layers import get_channel_layer

from .models import Team, Karaoke


def teams_data():
    return list(Team.objects.order_by("-score", "name").values("id", "name", "color", "score"))


def broadcast(sound=None):
    async_to_sync(get_channel_layer().group_send)(
        "game", {"type": "update", "teams": teams_data(), "sound": sound})


def game_data():
    k = Karaoke.objects.select_related("team").last()
    karaoke = None
    if k:
        karaoke = {"team": k.team.name, "scores": list(k.scores.values()),
                   "done": k.done, "average": k.average, "left": k.left}
    return {"teams": teams_data(), "karaoke": karaoke}


def broadcast(sound=None):
    async_to_sync(get_channel_layer().group_send)(
        "game", {"type": "update", "sound": sound, **game_data()})


def send(payload):
    async_to_sync(get_channel_layer().group_send)("game", {"type": "update", **payload})


class GameConsumer(AsyncJsonWebsocketConsumer):
    async def connect(self):
        await self.channel_layer.group_add("game", self.channel_name)
        await self.accept()
        await self.send_json(await database_sync_to_async(game_data)())

    async def disconnect(self, code):
        await self.channel_layer.group_discard("game", self.channel_name)

    async def update(self, event):
        await self.send_json(event)
