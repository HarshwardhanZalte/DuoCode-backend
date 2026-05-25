from django.urls import path
from .views import TaskListCreateView, TaskDetailView, TaskReorderView

urlpatterns = [
    path('', TaskListCreateView.as_view(), name='task_list_create'),
    path('<uuid:id>/', TaskDetailView.as_view(), name='task_detail'),
    path('reorder/', TaskReorderView.as_view(), name='task_reorder'),
]
