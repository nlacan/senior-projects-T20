import datetime
from decimal import Decimal

from django.db import migrations


PROGRAMS = [
    {
        "title": "Anadolu University Study Abroad Exchange",
        "host_country": "Turkey",
        "host_city": "Eskişehir",
        "university_name": "Anadolu University",
        "term": "Fall 2027",
        "tuition_cost": Decimal("11500.00"),
        "application_deadline": datetime.date(2027, 3, 15),
        "descripition": "Semester-long exchange program with courses taught in Spanish and English.",
    },
    {
        "title": "Kyoto Summer Immersion",
        "host_country": "Japan",
        "host_city": "Kyoto",
        "university_name": "Ritsumeikan University",
        "term": "Summer 2027",
        "tuition_cost": Decimal("6800.00"),
        "application_deadline": datetime.date(2027, 2, 1),
        "descripition": "Six-week summer program covering Japanese language, culture, and regional studies.",
    },
    {
        "title": "Dublin Tech & Policy Internship",
        "host_country": "Ireland",
        "host_city": "Dublin",
        "university_name": "University College Dublin",
        "term": "Spring 2027",
        "tuition_cost": Decimal("9400.00"),
        "application_deadline": datetime.date(2026, 11, 15),
        "descripition": "Internship placement paired with seminar coursework in Dublin.",
    },
]


def add_programs(apps, schema_editor):
    StudyAbroadProgram = apps.get_model("program", "StudyAbroadProgram")
    for item in PROGRAMS:
        StudyAbroadProgram.objects.update_or_create(
            title=item["title"],
            term=item["term"],
            defaults={
                "host_country": item["host_country"],
                "host_city": item["host_city"],
                "university_name": item["university_name"],
                "tuition_cost": item["tuition_cost"],
                "application_deadline": item["application_deadline"],
                "descripition": item["descripition"],
            },
        )


def remove_programs(apps, schema_editor):
    StudyAbroadProgram = apps.get_model("program", "StudyAbroadProgram")
    for item in PROGRAMS:
        StudyAbroadProgram.objects.filter(
            title=item["title"],
            term=item["term"],
        ).delete()


class Migration(migrations.Migration):

    dependencies = [
        ("program", "0001_initial"),
    ]

    operations = [
        migrations.RunPython(add_programs, reverse_code=remove_programs),
    ]