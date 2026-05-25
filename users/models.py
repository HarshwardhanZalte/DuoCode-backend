"""Custom User model for DuoCode."""
from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    """Extended user model with online status tracking."""
    avatar = models.ImageField(upload_to='avatars/', null=True, blank=True)
    avatar_color = models.CharField(max_length=7, default='#6366f1')  # hex color for avatar fallback
    is_online = models.BooleanField(default=False)
    last_seen = models.DateTimeField(null=True, blank=True)
    bio = models.TextField(blank=True, default='')

    class Meta:
        db_table = 'users'

    def __str__(self):
        return self.username

    @property
    def display_name(self):
        return self.get_full_name() or self.username
