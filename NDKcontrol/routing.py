from importlib import import_module
from .settings import CUSTOM_APPS

websocket_urlpatterns = []

for app in CUSTOM_APPS:
    try:
        module = import_module(f"{app}.routing")
        websocket_urlpatterns.extend(
            module.websocket_urlpatterns
        )
    except ModuleNotFoundError:
        pass
module = import_module("pages.routing")
websocket_urlpatterns.extend(module.websocket_urlpatterns)
