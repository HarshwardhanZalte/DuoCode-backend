from django.urls import path
from .views import CodeSessionListCreateView, CodeSessionDetailView, CodeExecuteView

urlpatterns = [
    path('sessions/', CodeSessionListCreateView.as_view(), name='code_sessions'),
    path('sessions/<uuid:id>/', CodeSessionDetailView.as_view(), name='code_session_detail'),
    path('execute/', CodeExecuteView.as_view(), name='code_execute'),
]
