from rest_framework import generics, status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from .models import Task
from .serializers import TaskSerializer


class TaskListCreateView(generics.ListCreateAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = TaskSerializer

    def get_queryset(self):
        qs = Task.objects.select_related('created_by', 'assigned_to').order_by('order', 'created_at')
        status_filter = self.request.query_params.get('status')
        if status_filter:
            qs = qs.filter(status=status_filter)
        return qs

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)


class TaskDetailView(generics.RetrieveUpdateDestroyAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = TaskSerializer
    queryset = Task.objects.all()
    lookup_field = 'id'


class TaskReorderView(APIView):
    """Bulk reorder tasks for drag-and-drop."""
    permission_classes = [IsAuthenticated]

    def post(self, request):
        items = request.data.get('items', [])
        for item in items:
            Task.objects.filter(id=item['id']).update(
                order=item['order'],
                status=item.get('status', 'pending')
            )
        return Response({'detail': 'Reordered successfully.'})
