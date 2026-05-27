# asgi.py - ORDER IS CRITICAL
import os
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'QuizWS.settings')

from django.core.asgi import get_asgi_application
django_app = get_asgi_application()  # ← Django fully initialized HERE

# Only import channels/routing AFTER django_app is created
from channels.routing import ProtocolTypeRouter, URLRouter
from channels.auth import AuthMiddlewareStack
from apps.routing import websocket_urlpatterns

application = ProtocolTypeRouter({
    "http": django_app,
    "websocket": AuthMiddlewareStack(
        URLRouter(websocket_urlpatterns)
    ),
})