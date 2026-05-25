"""WebRTC signaling consumer — relays offer/answer/ICE candidates."""
import json
from channels.generic.websocket import AsyncWebsocketConsumer

CALL_GROUP = 'duocode_calls'


class CallConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        user = self.scope.get('user')
        if not user or not user.is_authenticated:
            await self.close(code=4001)
            return
        self.user = user
        await self.channel_layer.group_add(CALL_GROUP, self.channel_name)
        await self.accept()

    async def disconnect(self, close_code):
        if hasattr(self, 'user'):
            # Notify partner that user left/hung up
            await self.channel_layer.group_send(CALL_GROUP, {
                'type': 'call_signal',
                'signal_type': 'call_ended',
                'from_user': self.user.id,
                'from_username': self.user.username,
                'data': {},
            })
            await self.channel_layer.group_discard(CALL_GROUP, self.channel_name)

    async def receive(self, text_data):
        try:
            data = json.loads(text_data)
            signal_type = data.get('type')

            # Relay all WebRTC signaling messages to the group
            await self.channel_layer.group_send(CALL_GROUP, {
                'type': 'call_signal',
                'signal_type': signal_type,
                'from_user': self.user.id,
                'from_username': self.user.username,
                'data': data.get('data', {}),
            })
        except json.JSONDecodeError:
            pass

    async def call_signal(self, event):
        # Don't echo back to sender
        if event.get('from_user') != self.user.id:
            await self.send(text_data=json.dumps({
                'type': event['signal_type'],
                'from_user': event['from_user'],
                'from_username': event['from_username'],
                'data': event['data'],
            }))
