"""Call log model."""
import uuid
from django.db import models
from django.conf import settings


class CallLog(models.Model):
    CALL_TYPES = [
        ('voice', 'Voice'),
        ('video', 'Video'),
        ('screen', 'Screen Share'),
    ]
    STATUS_CHOICES = [
        ('initiated', 'Initiated'),
        ('answered', 'Answered'),
        ('ended', 'Ended'),
        ('missed', 'Missed'),
        ('rejected', 'Rejected'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    initiator = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='initiated_calls')
    call_type = models.CharField(max_length=10, choices=CALL_TYPES, default='voice')
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='initiated')
    started_at = models.DateTimeField(auto_now_add=True)
    ended_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = 'call_logs'
        ordering = ['-started_at']
