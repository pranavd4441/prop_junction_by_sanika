from django.core.management.base import BaseCommand
import os
import json
from django.conf import settings
from properties.models import Property
from django.contrib.auth.models import User


class Command(BaseCommand):
    help = "Seed 7/12 JSON files into database"

    def handle(self, *args, **kwargs):
        seed_folder = os.path.join(settings.BASE_DIR, 'seed_data')

        if not os.path.exists(seed_folder):
            self.stdout.write(self.style.ERROR("seed_data folder not found"))
            return

        user, _ = User.objects.get_or_create(
            username='system_user',
            defaults={'email': 'system@propintel.com'}
        )

        files = [f for f in os.listdir(seed_folder) if f.endswith('.json')]

        for file_name in files:
            file_path = os.path.join(seed_folder, file_name)

            with open(file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)

            location = data.get("location_details", {})

            Property.objects.create(
            user=user,
            village=location.get("village"),
            survey_no=location.get("survey_number"),
            taluka=location.get("taluka"),
            district=location.get("district"),
            state=data.get("document_metadata", {}).get("state"),
            pincode="000000",
            structured_json=data
            )

            self.stdout.write(self.style.SUCCESS(f"Inserted: {file_name}"))

        self.stdout.write(self.style.SUCCESS("Seeding completed successfully"))