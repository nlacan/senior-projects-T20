import json
from django.core.management.base import BaseCommand
from django.db import transaction
from program.models import StudyAbroadProgram
from pathlib import Path

from medical.models import CountryMedicalInfo  


class Command(BaseCommand):
    help = "Imports scraped study abroad programs and links country medical info"

    def add_arguments(self, parser):
        parser.add_argument(
            "--programs-file",
            default="engineering_programs.json",
            help="Path to the scraped programs JSON file",
        )
        parser.add_argument(
            "--medical-file",
            default="country_medical_info.json",
            help="Path to the country medical info JSON file",
        )

    @transaction.atomic
    def handle(self, *args, **options):
        programs_path = Path(options["programs_file"])
        medical_path = Path(options["medical_file"])

        with programs_path.open("r", encoding="utf-8") as file:
            programs = json.load(file)

        medical_by_country: dict[str, CountryMedicalInfo] = {}
        if medical_path.exists():
            with medical_path.open("r", encoding="utf-8") as file:
                medical_entries = json.load(file)

            for entry in medical_entries:
                country_name = entry.get("country")
                if not country_name:
                    continue

                medical_obj, _ = CountryMedicalInfo.objects.update_or_create(
                    country=country_name,
                    defaults={
                        "required_vaccines": entry.get("required_vaccines", []),
                        "recommended_vaccines": entry.get("recommended_vaccines", []),
                        "restricted_or_banned_medications": entry.get(
                            "restricted_or_banned_medications", []
                        ),
                        "ada_and_accessibility": entry.get(
                            "ada_and_accessibility", {}
                        ),
                    },
                )
                medical_by_country[country_name] = medical_obj
        else:
            self.stdout.write(
                self.style.WARNING(
                    f"Medical file not found at '{medical_path}'; programs will be imported without medical_info."
                )
            )

        for data in programs:
            country_name = data["country"]
            medical_info = medical_by_country.get(country_name)

            program, created = StudyAbroadProgram.objects.update_or_create(
                title=data["name"],
                host_country=country_name,
                term=data["term"],
                defaults={
                    "host_city": data.get("city") or "",
                    "university_name": data.get("university") or "",
                    "tuition_cost": data.get("cost"),
                    "description": data.get("overview") or "",
                    "majors": data.get("majors", []),
                    "source_url": data.get("url") or "",
                    "medical_info": medical_info,
                },
            )

            action = "Created" if created else "Updated"
            self.stdout.write(f"{action}: {program.title} -> {country_name}")

        self.stdout.write(f"Total programs processed: {len(programs)}")