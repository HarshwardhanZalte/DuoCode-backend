"""WebSocket consumer for real-time task updates."""
import json
from channels.generic.websocket import AsyncWebsocketConsumer
from channels.db import database_sync_to_async
from .models import Task
from .serializers import TaskSerializer

TASK_GROUP = 'duocode_tasks'


class TaskConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        user = self.scope.get('user')
        if not user or not user.is_authenticated:
            await self.close(code=4001)
            return
        self.user = user
        await self.channel_layer.group_add(TASK_GROUP, self.channel_name)
        await self.accept()

    async def disconnect(self, close_code):
        await self.channel_layer.group_discard(TASK_GROUP, self.channel_name)

    async def receive(self, text_data):
        try:
            data = json.loads(text_data)
            action = data.get('action')
            if action == 'task_created':
                task = await self.get_task(data.get('task_id'))
                if task:
                    await self.channel_layer.group_send(TASK_GROUP, {
                        'type': 'task_update',
                        'action': 'created',
                        'task': await self.serialize_task(task),
                    })
            elif action == 'task_updated':
                task = await self.get_task(data.get('task_id'))
                if task:
                    await self.channel_layer.group_send(TASK_GROUP, {
                        'type': 'task_update',
                        'action': 'updated',
                        'task': await self.serialize_task(task),
                    })
            elif action == 'task_deleted':
                await self.channel_layer.group_send(TASK_GROUP, {
                    'type': 'task_update',
                    'action': 'deleted',
                    'task_id': data.get('task_id'),
                })
            elif action == 'task_reordered':
                await self.channel_layer.group_send(TASK_GROUP, {
                    'type': 'task_update',
                    'action': 'reordered',
                    'items': data.get('items', []),
                })
        except json.JSONDecodeError:
            pass

    async def task_update(self, event):
        await self.send(text_data=json.dumps({'type': 'task_update', **event}))

    @database_sync_to_async
    def get_task(self, task_id):
        try:
            return Task.objects.select_related('created_by', 'assigned_to').get(id=task_id)
        except Task.DoesNotExist:
            return None

    @database_sync_to_async
    def serialize_task(self, task):
        return TaskSerializer(task).data
