"""File upload and management views."""
import mimetypes
from rest_framework import generics, status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework.parsers import MultiPartParser, FormParser
from .models import SharedFile
from .serializers import SharedFileSerializer


def detect_file_type(mime_type, filename):
    if mime_type and mime_type.startswith('image/'):
        return 'image'
    elif mime_type and mime_type.startswith('video/'):
        return 'video'
    elif mime_type and mime_type.startswith('text/'):
        return 'code'
    elif filename.endswith(('.pdf', '.doc', '.docx', '.xls', '.xlsx', '.ppt', '.pptx')):
        return 'document'
    elif filename.endswith(('.zip', '.tar', '.gz', '.rar', '.7z')):
        return 'archive'
    return 'other'


class FileUploadView(APIView):
    permission_classes = [IsAuthenticated]
    parser_classes = [MultiPartParser, FormParser]

    def post(self, request):
        file = request.FILES.get('file')
        if not file:
            return Response({'error': 'No file provided.'}, status=status.HTTP_400_BAD_REQUEST)

        mime_type, _ = mimetypes.guess_type(file.name)
        file_type = detect_file_type(mime_type or '', file.name)

        shared_file = SharedFile.objects.create(
            uploaded_by=request.user,
            file=file,
            filename=file.name,
            size=file.size,
            file_type=file_type,
            mime_type=mime_type or '',
        )
        serializer = SharedFileSerializer(shared_file, context={'request': request})
        return Response(serializer.data, status=status.HTTP_201_CREATED)


class FileListView(generics.ListAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = SharedFileSerializer

    def get_queryset(self):
        qs = SharedFile.objects.select_related('uploaded_by').order_by('-created_at')
        file_type = self.request.query_params.get('type')
        if file_type:
            qs = qs.filter(file_type=file_type)
        return qs

    def get_serializer_context(self):
        ctx = super().get_serializer_context()
        ctx['request'] = self.request
        return ctx


class FileDeleteView(generics.DestroyAPIView):
    permission_classes = [IsAuthenticated]
    queryset = SharedFile.objects.all()
    lookup_field = 'id'
