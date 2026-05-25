"""WebSocket consumer for code sync — broadcasts cursor/awareness for Yjs."""
import json
from channels.generic.websocket import AsyncWebsocketConsumer

CODE_GROUP = 'duocode_code'


class CodeConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        user = self.scope.get('user')
        if not user or not user.is_authenticated:
            await self.close(code=4001)
            return
        self.user = user
        await self.channel_layer.group_add(CODE_GROUP, self.channel_name)
        await self.accept()

    async def disconnect(self, close_code):
        if hasattr(self, 'user'):
            await self.channel_layer.group_send(CODE_GROUP, {
                'type': 'code_event',
                'event': 'user_left',
                'user_id': self.user.id,
                'username': self.user.username,
            })
            await self.channel_layer.group_discard(CODE_GROUP, self.channel_name)

    async def receive(self, text_data):
        try:
            data = json.loads(text_data)
            event_type = data.get('type', 'awareness')
            await self.channel_layer.group_send(CODE_GROUP, {
                'type': 'code_event',
                'event': event_type,
                'user_id': self.user.id,
                'username': self.user.username,
                'payload': data.get('payload', {}),
            })
        except json.JSONDecodeError:
            pass

    async def code_event(self, event):
        # Don't echo back to sender
        if event.get('user_id') != self.user.id:
            await self.send(text_data=json.dumps({
                'type': event['event'],
                'user_id': event['user_id'],
                'username': event['username'],
                'payload': event.get('payload', {}),
            }))
