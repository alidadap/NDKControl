from django.urls import path
from .consumers import SystemMonitorConsumer

websocket_urlpatterns = [
    path("ws/system/", SystemMonitorConsumer.as_asgi()), # type: ignore
]