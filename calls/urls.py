from django.urls import path
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from .models import CallLog
from rest_framework import serializers


class CallLogSerializer(serializers.ModelSerializer):
    class Meta:
        model = CallLog
        fields = ['id', 'initiator', 'call_type', 'status', 'started_at', 'ended_at']
        read_only_fields = ['id', 'started_at']


class CallLogView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        logs = CallLog.objects.select_related('initiator').order_by('-started_at')[:20]
        return Response(CallLogSerializer(logs, many=True).data)

    def post(self, request):
        call = CallLog.objects.create(
            initiator=request.user,
            call_type=request.data.get('call_type', 'voice'),
            status='initiated',
        )
        return Response(CallLogSerializer(call).data)


urlpatterns = [
    path('logs/', CallLogView.as_view(), name='call_logs'),
]
