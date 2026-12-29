import os
from django.core.asgi import get_asgi_application

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
django_app = get_asgi_application()

from channels.routing import ProtocolTypeRouter, URLRouter
from django.urls import path
from entry.live import GameConsumer

application = ProtocolTypeRouter({
    "http": django_app,
    "websocket": URLRouter([path("ws/", GameConsumer.as_asgi())]),
})