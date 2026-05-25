"""WebSocket consumer for real-time chat."""
import json
from channels.generic.websocket import AsyncWebsocketConsumer
from channels.db import database_sync_to_async
from django.contrib.auth import get_user_model
from django.utils import timezone
from .models import Message, Reaction, PinnedMessage
from .serializers import MessageSerializer, ReactionSerializer

User = get_user_model()

CHAT_GROUP = 'duocode_chat'


class ChatConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        user = self.scope.get('user')
        if not user or not user.is_authenticated:
            await self.close(code=4001)
            return

        self.user = user
        await self.channel_layer.group_add(CHAT_GROUP, self.channel_name)
        await self.accept()
        await self.mark_user_online(True)

        # Notify partner of online status
        await self.channel_layer.group_send(CHAT_GROUP, {
            'type': 'user_status',
            'user_id': self.user.id,
            'username': self.user.username,
            'is_online': True,
        })

    async def disconnect(self, close_code):
        if hasattr(self, 'user'):
            await self.mark_user_online(False)
            await self.channel_layer.group_send(CHAT_GROUP, {
                'type': 'user_status',
                'user_id': self.user.id,
                'username': self.user.username,
                'is_online': False,
                'last_seen': timezone.now().isoformat(),
            })
            await self.channel_layer.group_discard(CHAT_GROUP, self.channel_name)

    async def receive(self, text_data):
        try:
            data = json.loads(text_data)
            action = data.get('action')

            handlers = {
                'send_message': self.handle_send_message,
                'edit_message': self.handle_edit_message,
                'delete_message': self.handle_delete_message,
                'react': self.handle_react,
                'unreact': self.handle_unreact,
                'pin': self.handle_pin,
                'unpin': self.handle_unpin,
                'typing': self.handle_typing,
                'seen': self.handle_seen,
                'forward': self.handle_forward,
            }

            handler = handlers.get(action)
            if handler:
                await handler(data)
        except json.JSONDecodeError:
            pass

    async def handle_send_message(self, data):
        message = await self.create_message(data)
        serialized = await self.serialize_message(message)
        await self.channel_layer.group_send(CHAT_GROUP, {
            'type': 'chat_message',
            'message': serialized,
        })

    async def handle_edit_message(self, data):
        message = await self.edit_message(data.get('message_id'), data.get('content'))
        if message:
            serialized = await self.serialize_message(message)
            await self.channel_layer.group_send(CHAT_GROUP, {
                'type': 'message_edited',
                'message': serialized,
            })

    async def handle_delete_message(self, data):
        message_id = data.get('message_id')
        deleted = await self.delete_message(message_id)
        if deleted:
            await self.channel_layer.group_send(CHAT_GROUP, {
                'type': 'message_deleted',
                'message_id': message_id,
            })

    async def handle_react(self, data):
        reaction = await self.add_reaction(data.get('message_id'), data.get('emoji'))
        if reaction:
            await self.channel_layer.group_send(CHAT_GROUP, {
                'type': 'reaction_added',
                'message_id': data.get('message_id'),
                'reaction': {'id': reaction.id, 'user': self.user.username, 'emoji': data.get('emoji')},
            })

    async def handle_unreact(self, data):
        removed = await self.remove_reaction(data.get('message_id'), data.get('emoji'))
        if removed:
            await self.channel_layer.group_send(CHAT_GROUP, {
                'type': 'reaction_removed',
                'message_id': data.get('message_id'),
                'emoji': data.get('emoji'),
                'user_id': self.user.id,
            })

    async def handle_pin(self, data):
        pin = await self.pin_message(data.get('message_id'))
        if pin:
            await self.channel_layer.group_send(CHAT_GROUP, {
                'type': 'message_pinned',
                'message_id': data.get('message_id'),
                'pinned_by': self.user.username,
            })

    async def handle_unpin(self, data):
        await self.unpin_message(data.get('message_id'))
        await self.channel_layer.group_send(CHAT_GROUP, {
            'type': 'message_unpinned',
            'message_id': data.get('message_id'),
        })

    async def handle_typing(self, data):
        await self.channel_layer.group_send(CHAT_GROUP, {
            'type': 'typing_indicator',
            'user_id': self.user.id,
            'username': self.user.username,
            'is_typing': data.get('is_typing', False),
        })

    async def handle_seen(self, data):
        await self.mark_messages_seen()
        await self.channel_layer.group_send(CHAT_GROUP, {
            'type': 'messages_seen',
            'user_id': self.user.id,
            'username': self.user.username,
        })

    async def handle_forward(self, data):
        message = await self.forward_message(data.get('message_id'))
        if message:
            serialized = await self.serialize_message(message)
            await self.channel_layer.group_send(CHAT_GROUP, {
                'type': 'chat_message',
                'message': serialized,
            })

    # Channel layer event handlers (send to WebSocket)
    async def chat_message(self, event):
        await self.send(text_data=json.dumps({'type': 'chat_message', 'message': event['message']}))

    async def message_edited(self, event):
        await self.send(text_data=json.dumps({'type': 'message_edited', 'message': event['message']}))

    async def message_deleted(self, event):
        await self.send(text_data=json.dumps({'type': 'message_deleted', 'message_id': event['message_id']}))

    async def reaction_added(self, event):
        await self.send(text_data=json.dumps({'type': 'reaction_added', 'message_id': event['message_id'], 'reaction': event['reaction']}))

    async def reaction_removed(self, event):
        await self.send(text_data=json.dumps({'type': 'reaction_removed', 'message_id': event['message_id'], 'emoji': event['emoji'], 'user_id': event['user_id']}))

    async def message_pinned(self, event):
        await self.send(text_data=json.dumps({'type': 'message_pinned', 'message_id': event['message_id'], 'pinned_by': event['pinned_by']}))

    async def message_unpinned(self, event):
        await self.send(text_data=json.dumps({'type': 'message_unpinned', 'message_id': event['message_id']}))

    async def typing_indicator(self, event):
        if event['user_id'] != self.user.id:
            await self.send(text_data=json.dumps({'type': 'typing', 'username': event['username'], 'is_typing': event['is_typing']}))

    async def messages_seen(self, event):
        await self.send(text_data=json.dumps({'type': 'messages_seen', 'user_id': event['user_id'], 'username': event['username']}))

    async def user_status(self, event):
        await self.send(text_data=json.dumps({
            'type': 'user_status',
            'user_id': event['user_id'],
            'username': event['username'],
            'is_online': event['is_online'],
            'last_seen': event.get('last_seen'),
        }))

    # Database helpers
    @database_sync_to_async
    def create_message(self, data):
        reply_to_id = data.get('reply_to')
        reply_to = None
        if reply_to_id:
            try:
                reply_to = Message.objects.get(id=reply_to_id)
            except Message.DoesNotExist:
                pass
        msg = Message.objects.create(
            sender=self.user,
            content=data.get('content', ''),
            message_type=data.get('message_type', 'text'),
            language=data.get('language', ''),
            file_url=data.get('file_url', ''),
            file_name=data.get('file_name', ''),
            file_size=data.get('file_size'),
            reply_to=reply_to,
            status='sent',
        )
        return msg

    @database_sync_to_async
    def serialize_message(self, message):
        return MessageSerializer(message).data

    @database_sync_to_async
    def edit_message(self, message_id, content):
        try:
            msg = Message.objects.get(id=message_id, sender=self.user, is_deleted=False)
            msg.content = content
            msg.is_edited = True
            msg.save()
            return msg
        except Message.DoesNotExist:
            return None

    @database_sync_to_async
    def delete_message(self, message_id):
        try:
            msg = Message.objects.get(id=message_id, sender=self.user)
            msg.is_deleted = True
            msg.content = '[Message deleted]'
            msg.save()
            return True
        except Message.DoesNotExist:
            return False

    @database_sync_to_async
    def add_reaction(self, message_id, emoji):
        try:
            message = Message.objects.get(id=message_id)
            reaction, _ = Reaction.objects.get_or_create(message=message, user=self.user, emoji=emoji)
            return reaction
        except Message.DoesNotExist:
            return None

    @database_sync_to_async
    def remove_reaction(self, message_id, emoji):
        try:
            Reaction.objects.filter(message_id=message_id, user=self.user, emoji=emoji).delete()
            return True
        except Exception:
            return False

    @database_sync_to_async
    def pin_message(self, message_id):
        try:
            message = Message.objects.get(id=message_id)
            pin, _ = PinnedMessage.objects.get_or_create(message=message, pinned_by=self.user)
            return pin
        except Message.DoesNotExist:
            return None

    @database_sync_to_async
    def unpin_message(self, message_id):
        PinnedMessage.objects.filter(message_id=message_id).delete()

    @database_sync_to_async
    def mark_messages_seen(self):
        Message.objects.exclude(sender=self.user).filter(status='sent').update(status='seen')

    @database_sync_to_async
    def mark_user_online(self, is_online):
        User.objects.filter(id=self.user.id).update(
            is_online=is_online,
            last_seen=timezone.now()
        )

    @database_sync_to_async
    def forward_message(self, message_id):
        try:
            original = Message.objects.get(id=message_id)
            msg = Message.objects.create(
                sender=self.user,
                content=original.content,
                message_type=original.message_type,
                language=original.language,
                file_url=original.file_url,
                file_name=original.file_name,
                file_size=original.file_size,
                forwarded_from=original,
                status='sent',
            )
            return msg
        except Message.DoesNotExist:
            return None
