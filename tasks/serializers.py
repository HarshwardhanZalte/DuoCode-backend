from rest_framework import serializers
from users.serializers import UserSerializer
from .models import Task


class TaskSerializer(serializers.ModelSerializer):
    created_by = UserSerializer(read_only=True)
    assigned_to = UserSerializer(read_only=True)
    assigned_to_id = serializers.PrimaryKeyRelatedField(
        source='assigned_to', queryset=__import__('django.contrib.auth', fromlist=['get_user_model']).get_user_model().objects.all(),
        allow_null=True, required=False
    )

    class Meta:
        model = Task
        fields = [
            'id', 'title', 'description', 'status', 'priority',
            'created_by', 'assigned_to', 'assigned_to_id',
            'order', 'due_date', 'tags', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_by', 'created_at', 'updated_at']
