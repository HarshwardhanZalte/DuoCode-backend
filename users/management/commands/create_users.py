"""Management command to create the two predefined DuoCode users."""
import os
from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model

User = get_user_model()


class Command(BaseCommand):
    help = 'Create the two predefined DuoCode users'

    def handle(self, *args, **options):
        user1_username = os.environ.get('USER1_USERNAME', 'devuser1')
        user1_password = os.environ.get('USER1_PASSWORD', 'duocode@2024')
        user1_email = os.environ.get('USER1_EMAIL', 'user1@duocode.dev')

        user2_username = os.environ.get('USER2_USERNAME', 'devuser2')
        user2_password = os.environ.get('USER2_PASSWORD', 'duocode@2024')
        user2_email = os.environ.get('USER2_EMAIL', 'user2@duocode.dev')

        users_data = [
            {'username': user1_username, 'password': user1_password, 'email': user1_email, 'avatar_color': '#6366f1'},
            {'username': user2_username, 'password': user2_password, 'email': user2_email, 'avatar_color': '#8b5cf6'},
        ]

        for data in users_data:
            if not User.objects.filter(username=data['username']).exists():
                user = User.objects.create_user(
                    username=data['username'],
                    password=data['password'],
                    email=data['email'],
                    avatar_color=data['avatar_color'],
                )
                self.stdout.write(self.style.SUCCESS(f'Created user: {user.username}'))
            else:
                self.stdout.write(self.style.WARNING(f'User already exists: {data["username"]}'))
