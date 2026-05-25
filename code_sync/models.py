"""Code session and execution models."""
import uuid
from django.db import models
from django.conf import settings


class CodeSession(models.Model):
    LANGUAGE_CHOICES = [
        ('python', 'Python'),
        ('javascript', 'JavaScript'),
        ('cpp', 'C++'),
        ('typescript', 'TypeScript'),
        ('html', 'HTML'),
        ('css', 'CSS'),
        ('json', 'JSON'),
        ('markdown', 'Markdown'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    title = models.CharField(max_length=255, default='Untitled Session')
    language = models.CharField(max_length=20, choices=LANGUAGE_CHOICES, default='python')
    content_snapshot = models.TextField(blank=True, default='')
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='code_sessions')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'code_sessions'
        ordering = ['-updated_at']

    def __str__(self):
        return f'{self.title} ({self.language})'


class CodeExecution(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    session = models.ForeignKey(CodeSession, null=True, blank=True, on_delete=models.SET_NULL)
    language = models.CharField(max_length=20)
    code = models.TextField()
    stdout = models.TextField(blank=True, default='')
    stderr = models.TextField(blank=True, default='')
    exit_code = models.IntegerField(default=0)
    executed_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    executed_at = models.DateTimeField(auto_now_add=True)
    execution_time_ms = models.PositiveIntegerField(default=0)

    class Meta:
        db_table = 'code_executions'
        ordering = ['-executed_at']
