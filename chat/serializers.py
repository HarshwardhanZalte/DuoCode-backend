"""Serializers for the chat app."""
from rest_framework import serializers
from users.serializers import UserSerializer
from .models import Message, Reaction, PinnedMessage


class ReactionSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)

    class Meta:
        model = Reaction
        fields = ['id', 'user', 'emoji', 'created_at']


class MessageSerializer(serializers.ModelSerializer):
    sender = UserSerializer(read_only=True)
    reactions = ReactionSerializer(many=True, read_only=True)
    reply_to_message = serializers.SerializerMethodField()
    forwarded_from_message = serializers.SerializerMethodField()

    class Meta:
        model = Message
        fields = [
            'id', 'sender', 'content', 'message_type', 'status',
            'reply_to', 'reply_to_message',
            'is_edited', 'is_deleted',
            'language', 'file_url', 'file_name', 'file_size',
            'forwarded_from', 'forwarded_from_message',
            'reactions', 'created_at', 'updated_at',
        ]
        read_only_fields = ['id', 'sender', 'created_at', 'updated_at']

    def get_reply_to_message(self, obj):
        if obj.reply_to:
            return {
                'id': str(obj.reply_to.id),
                'content': obj.reply_to.content if not obj.reply_to.is_deleted else '[deleted]',
                'sender': obj.reply_to.sender.username,
                'message_type': obj.reply_to.message_type,
            }
        return None

    def get_forwarded_from_message(self, obj):
        if obj.forwarded_from:
            return {
                'id': str(obj.forwarded_from.id),
                'sender': obj.forwarded_from.sender.username,
            }
        return None


class PinnedMessageSerializer(serializers.ModelSerializer):
    message = MessageSerializer(read_only=True)
    pinned_by = UserSerializer(read_only=True)

    class Meta:
        model = PinnedMessage
        fields = ['id', 'message', 'pinned_by', 'pinned_at']
