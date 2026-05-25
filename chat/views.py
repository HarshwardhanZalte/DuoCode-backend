"""REST views for chat: message history, search, pins."""
from rest_framework import generics, status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from .models import Message, PinnedMessage
from .serializers import MessageSerializer, PinnedMessageSerializer


class MessageListView(generics.ListAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = MessageSerializer

    def get_queryset(self):
        return Message.objects.select_related('sender', 'reply_to__sender', 'forwarded_from__sender').prefetch_related('reactions__user').order_by('created_at')


class MessageSearchView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        q = request.query_params.get('q', '')
        if not q:
            return Response([])
        messages = Message.objects.filter(
            content__icontains=q,
            is_deleted=False
        ).select_related('sender').order_by('-created_at')[:20]
        return Response(MessageSerializer(messages, many=True).data)


class PinnedMessageListView(generics.ListAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = PinnedMessageSerializer

    def get_queryset(self):
        return PinnedMessage.objects.select_related('message__sender', 'pinned_by').order_by('-pinned_at')
