"""WebSocket URL routing for DuoCode."""
from django.urls import re_path
from chat.consumers import ChatConsumer
from tasks.consumers import TaskConsumer
from calls.consumers import CallConsumer
from code_sync.consumers import CodeConsumer

websocket_urlpatterns = [
    re_path(r'ws/chat/$', ChatConsumer.as_asgi()),
    re_path(r'ws/tasks/$', TaskConsumer.as_asgi()),
    re_path(r'ws/calls/$', CallConsumer.as_asgi()),
    re_path(r'ws/code/$', CodeConsumer.as_asgi()),
]
