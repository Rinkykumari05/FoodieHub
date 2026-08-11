import os

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand


class Command(BaseCommand):
    help = "Create/update the deployment admin account."

    def handle(self, *args, **options):
        User = get_user_model()

        password = os.environ.get("ADMIN_PASSWORD")

        if not password:
            self.stdout.write(
                self.style.WARNING(
                    "ADMIN_PASSWORD is not set. Skipping deployment admin creation."
                )
            )
            return

        user, created = User.objects.get_or_create(
            username="admin",
            defaults={
                "email": "admin@foodiehub.com",
                "role": User.Role.CUSTOMER,
            },
        )

        user.is_staff = True
        user.is_superuser = True
        user.is_active = True
        user.set_password(password)
        user.save()

        if created:
            self.stdout.write(
                self.style.SUCCESS("Deployment admin created successfully.")
            )
        else:
            self.stdout.write(
                self.style.SUCCESS("Deployment admin already existed and was updated.")
            )