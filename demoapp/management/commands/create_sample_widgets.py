from django.core.management.base import BaseCommand, CommandError
import time
from demoapp.models import Widget


class Command(BaseCommand):
    help = "Seed sample books into the database. First destroys the existing data"

    def handle(self, *args, **options):
        Widget.objects.bulk_create(
            (Widget(name=f"Widget #{i}") for i in range(1, 1_000_001)), batch_size=5000
        )
        self.stdout.write(self.style.SUCCESS("Sample books seeded"))
