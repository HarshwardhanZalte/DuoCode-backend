"""Shared file model."""
import uuid
import os
from django.db import models
from django.conf import settings


def upload_to(instance, filename):
    ext = os.path.splitext(filename)[1]
    return f'shared_files/{uuid.uuid4()}{ext}'


class SharedFile(models.Model):
    FILE_TYPES = [
        ('image', 'Image'),
        ('video', 'Video'),
        ('document', 'Document'),
        ('archive', 'Archive'),
        ('code', 'Code'),
        ('other', 'Other'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    uploaded_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='shared_files')
    file = models.FileField(upload_to=upload_to)
    filename = models.CharField(max_length=255)
    size = models.PositiveBigIntegerField()
    file_type = models.CharField(max_length=20, choices=FILE_TYPES, default='other')
    mime_type = models.CharField(max_length=100, blank=True, default='')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'shared_files'
        ordering = ['-created_at']

    def __str__(self):
        return self.filename
