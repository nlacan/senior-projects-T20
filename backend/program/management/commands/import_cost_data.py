import json
from pathlib import Path
from django.core.management.base import BaseCommand
from django.db import transaction
from program.models import StudyAbroadProgram, CountryCost


class Command(BaseCommand):
    help = "Imports cost-of-living data and links it to matching programs by country"

    @transaction.atomic
    def handle(self, *args, **options):
        cost_path = Path("cost_of_living.json")
        if not cost_path.exists():
            self.stdout.write(self.style.WARNING("cost_of_living.json not found; skipping."))
            return

        with cost_path.open("r", encoding="utf-8") as file:
            costs = json.load(file)

        for row in costs:
            country = (row.get("country") or "").strip()
            if not country:
                continue

            cost, created = CountryCost.objects.update_or_create(
                country=country,
                defaults={
                    "monthly_estimate_usd": row.get("monthly_estimate_usd", 0),
                    "grocery_usd": row.get("grocery_usd", 0),
                    "rent_usd": row.get("rent_usd", 0),
                    "utilities_usd": row.get("utilities_usd", 0),
                    "transport_usd": row.get("transport_usd", 0),
                    "misc_usd": row.get("misc_usd", 0),
                },
            )

            StudyAbroadProgram.objects.filter(host_country__iexact=country).update(country_cost=cost)
            self.stdout.write(f"{'Created' if created else 'Updated'}: {cost.country}")

        self.stdout.write(self.style.SUCCESS(f"Total cost rows processed: {len(costs)}"))