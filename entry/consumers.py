from channels.db import database_sync_to_async
from channels.generic.websocket import AsyncJsonWebsocketConsumer

from .live import state


class GameConsumer(AsyncJsonWebsocketConsumer):
    async def connect(self):
        await self.channel_layer.group_add("game", self.channel_name)
        await self.accept()
        await self.send_json(await database_sync_to_async(state)())

    async def disconnect(self, close_code):
        await self.channel_layer.group_discard("game", self.channel_name)

    async def update(self, event):
        await self.send_json(event["data"])
