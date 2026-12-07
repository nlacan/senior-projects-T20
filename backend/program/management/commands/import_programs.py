import json
from django.core.management.base import BaseCommand
from django.db import transaction
from program.models import StudyAbroadProgram


class Command(BaseCommand):

    help = "Imports scraped study abroad programs"

    @transaction.atomic
    def handle(self, *args, **options):

        #opens the json file created by the scraper
        with open("engineering_programs.json", "r", encoding="utf-8") as file:
            programs = json.load(file)

        #loops through each scraped program
        for data in programs:

            #creates a program or updates it if it already exists
            program, created = StudyAbroadProgram.objects.update_or_create(
                title=data["name"],
                host_country=data["country"],
                term=data["term"],

                defaults={
                    "host_city": data.get("city") or "",
                    "university_name": data.get("university") or "",
                    "program_fee": data.get("cost"),
                    "descripition": data.get("overview") or "",
                    "majors": data.get("majors", []),
                    "source_url": data.get("url") or ""
                }
            )

            if created:
                print("Created:", program.title)
            else:
                print("Updated:", program.title)

        print("Total programs processed:", len(programs))