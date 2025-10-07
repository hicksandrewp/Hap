from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from main.models import UserProfile

class Command(BaseCommand):
    help = 'Set up initial users'

    def handle(self, *args, **options):
        # Create Andrew (admin)
        andrew, created = User.objects.get_or_create(
            username='Andrew',
            defaults={
                'email': 'andrew@example.com',
                'is_staff': True,
                'is_superuser': True
            }
        )
        andrew.set_password('b82R595d9')
        andrew.save()
        
        andrew_profile, created = UserProfile.objects.get_or_create(
            user=andrew,
            defaults={
                'is_admin': True,
                'needs_password_change': False
            }
        )
        
        # Create Eduardo
        eduardo, created = User.objects.get_or_create(
            username='Eduardo',
            defaults={'email': 'eduardo@example.com'}
        )
        eduardo.set_password('password123')
        eduardo.save()
        
        eduardo_profile, created = UserProfile.objects.get_or_create(
            user=eduardo,
            defaults={
                'is_admin': False,
                'needs_password_change': True
            }
        )
        
        self.stdout.write(
            self.style.SUCCESS('Successfully set up users Andrew and Eduardo')
        )

