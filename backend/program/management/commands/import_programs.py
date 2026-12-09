import json
from pathlib import Path
from django.core.management.base import BaseCommand
from django.db import transaction
from program.models import StudyAbroadProgram, CountryCost 

class Command(BaseCommand):
    help = "Imports scraped study abroad programs and cost-of-living data"

    @transaction.atomic
    def handle(self, *args, **options):
        self.import_programs()
        self.import_cost_data()

    def import_programs(self):
        with open("engineering_programs.json", "r", encoding="utf-8") as file:
            programs = json.load(file)

        for data in programs:
            program, created = StudyAbroadProgram.objects.update_or_create(
                title=data["name"],
                host_country=data["country"],
                term=data["term"],
                defaults={
                    "host_city": data.get("city") or "",
                    "university_name": data.get("university") or "",
                    "tuition_cost": data.get("cost"),
                    "description": data.get("overview") or "",
                    "majors": data.get("majors", []),
                    "source_url": data.get("url") or "",
                },
            )
            self.stdout.write(f"{'Created' if created else 'Updated'}: {program.title}")

        self.stdout.write(self.style.SUCCESS(f"Total programs processed: {len(programs)}"))

    def import_cost_data(self):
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

            budget, created = CountryCost.objects.update_or_create(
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

            updated_count = StudyAbroadProgram.objects.filter(
                host_country__iexact=country
            ).update(country_cost=budget)   

            self.stdout.write(f"{'Created' if created else 'Updated'}: {budget.country}")


        self.stdout.write(self.style.SUCCESS(f"Total cost rows processed: {len(costs)}"))