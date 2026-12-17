from django.core.management.base import BaseCommand
from django.db import transaction
from program.models import StudyAbroadProgram, Scholarship, BudgetItem

# base budget line items applied to every program (same fake baseline each time)
BASE_BUDGET = [
    ("Tuition", 8000),
    ("Housing", 2500),
    ("Flights", 900),
    ("Daily Expenses", 1600),
]

GLOBAL_SCHOLARSHIPS = [
    {
        "name": "General Study Abroad Scholarship",
        "description": "Open to any student studying abroad in any program, regardless of major or destination.",
        "amount": 1500,
        "deadline": "2027-05-01",
        "link": "https://example.com/apply/general-scholarship",
    },
    {
        "name": "First-Generation Student Travel Grant",
        "description": "Supports first-generation college students participating in any study abroad program.",
        "amount": 1000,
        "deadline": "2027-04-15",
        "link": "https://example.com/apply/first-gen-grant",
    },
]


class Command(BaseCommand):
    help = "Seeds fake scholarships and budget line items for every scraped program (not real data)"

    @transaction.atomic
    def handle(self, *args, **options):
        programs = StudyAbroadProgram.objects.all()
        if not programs.exists():
            self.stdout.write(self.style.WARNING("No programs found - run 'import_programs' first. Skipping."))
            return

        # global scholarships, open to everyone regardless of program
        for data in GLOBAL_SCHOLARSHIPS:
            obj, created = Scholarship.objects.update_or_create(
                name=data["name"],
                defaults={
                    "description": data["description"],
                    "amount": data["amount"],
                    "deadline": data["deadline"],
                    "link": data["link"],
                    "program": None,
                },
            )
            self.stdout.write(("Created: " if created else "Updated: ") + obj.name)

        # one fake scholarship + a full budget breakdown for every scraped program
        for program in programs:
            scholarship_name = f"{program.title} Program Scholarship"
            obj, created = Scholarship.objects.update_or_create(
                name=scholarship_name,
                defaults={
                    "description": f"Departmental scholarship supporting students in the {program.title} program.",
                    "amount": 2000,
                    "deadline": "2027-03-01",
                    "link": "https://example.com/apply/program-scholarship",
                    "program": program,
                },
            )
            self.stdout.write(("Created: " if created else "Updated: ") + obj.name)

            for label, amount in BASE_BUDGET:
                budget_obj, created = BudgetItem.objects.update_or_create(
                    program=program,
                    label=label,
                    defaults={"amount": amount},
                )
                self.stdout.write(("Created: " if created else "Updated: ") + f"{program.title} - {label}")

        self.stdout.write(self.style.SUCCESS("Done seeding scholarships and budget items for all programs."))