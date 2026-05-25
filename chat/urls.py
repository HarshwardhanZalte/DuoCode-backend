from django.urls import path
from .views import MessageListView, MessageSearchView, PinnedMessageListView

urlpatterns = [
    path('messages/', MessageListView.as_view(), name='chat_messages'),
    path('messages/search/', MessageSearchView.as_view(), name='chat_search'),
    path('messages/pinned/', PinnedMessageListView.as_view(), name='chat_pinned'),
]
