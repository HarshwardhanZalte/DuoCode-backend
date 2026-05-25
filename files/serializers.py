from rest_framework import serializers
from users.serializers import UserSerializer
from .models import SharedFile


class SharedFileSerializer(serializers.ModelSerializer):
    uploaded_by = UserSerializer(read_only=True)
    file_url = serializers.SerializerMethodField()

    class Meta:
        model = SharedFile
        fields = ['id', 'uploaded_by', 'file', 'file_url', 'filename', 'size', 'file_type', 'mime_type', 'created_at']
        read_only_fields = ['id', 'uploaded_by', 'size', 'file_type', 'mime_type', 'created_at']

    def get_file_url(self, obj):
        request = self.context.get('request')
        if obj.file and request:
            return request.build_absolute_uri(obj.file.url)
        return None
