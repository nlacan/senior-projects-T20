from django.db import models
from django.conf import settings


# Create your models here.
class StudyAbroadProgram(models.Model):

    #storing name
    title = models.CharField(max_length=200)

    #storing location of the program
    host_country = models.CharField(max_length=100)
    host_city = models.CharField(max_length=100, blank=True, default="")

    #name of university hosting the program and term its in
    university_name = models.CharField(max_length=200, blank=True, default="")
    term = models.CharField(max_length=50)

    # Stat date of the program
    start_date = models.DateField(null=True, blank=True)

    #cost of the program
    tuition_cost = models.DecimalField(
        max_digits=10, decimal_places=2, null=True, blank=True
    )

    # country cost
    country_cost = models.ForeignKey(
        'CountryCost',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='budget_cost',
    )

    medical_info = models.ForeignKey(
        "medical.CountryMedicalInfo",  
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="countryMedical",
    )

    #any extra information would be add here and be put here so descirption basically
    description = models.TextField()

    #stores the majors associated with the program
    majors = models.JSONField(default=list, blank=True)

    #stores the website link for the program
    source_url = models.URLField(max_length=1000, blank=True, default="")

    #return program name when displaying the object
    def __str__(self):
        return self.title

class Scholarship(models.Model):
    #basic scholarship info
    name = models.CharField(max_length=200)
    description = models.TextField(blank=True, default="")
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    deadline = models.DateField(null=True, blank=True)

    #not every scholarship has an apply link (some are just "ask your department"),
    #so this stays an empty string instead of null when there isn't one
    #keeps the frontend check simple (if (s.link) ...) without juggling null vs empty string
    link = models.URLField(max_length=500, blank=True, default="")

    #null+blank program = a standalone scholarship open to any student,
    #not tied to one specific program
    program = models.ForeignKey(
        StudyAbroadProgram,
        on_delete=models.CASCADE,
        related_name="scholarships",
        null=True,
        blank=True,
    )

    def __str__(self):
        return self.name


class ScholarshipStatus(models.Model):
    #tracks one student's status on one scholarship 
    #this can't live on the Scholarship model itself, since different students applying to the same
    #scholarship can each be in a different state
    class Status(models.TextChoices):
        SAVED = "SAVED", "Saved"
        APPLIED = "APPLIED", "Applied"
        REJECTED = "REJECTED", "Rejected"
        RECEIVED = "RECEIVED", "Received"

    student = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="scholarship_statuses",
    )
    scholarship = models.ForeignKey(
        Scholarship,
        on_delete=models.CASCADE,
        related_name="student_statuses",
    )
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.SAVED)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        #one status row per student per scholarship
        #saving again just updates it
        unique_together = ("student", "scholarship")
        verbose_name_plural = "Scholarship Statuses"

    def __str__(self):
        return f"{self.student.email} - {self.scholarship.name} ({self.status})"


class BudgetItem(models.Model):
    #a single cost-breakdown line (Tuition, Housing, Flights, Daily Expenses, etc.)
    #for one program - matches the pie chart slices the frontend already expects
    program = models.ForeignKey(
        StudyAbroadProgram,
        on_delete=models.CASCADE,
        related_name="budget_items",
    )
    label = models.CharField(max_length=100)
    amount = models.DecimalField(max_digits=10, decimal_places=2)

    def __str__(self):
        return f"{self.program.title} - {self.label}"

class CountryCost(models.Model):
    country = models.CharField(max_length=100, unique=True)
    monthly_estimate_usd = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    grocery_usd = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    rent_usd = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    utilities_usd = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    transport_usd = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    misc_usd = models.DecimalField(max_digits=10, decimal_places=2, default=0)

    def __str__(self):
        return f"{self.country} (${self.monthly_estimate_usd}/mo)"

class PackingItem(models.Model):
    CATEGORY_CHOICES = [
        ("Documents", "Documents"),
        ("Clothing", "Clothing"),
        ("Toiletries", "Toiletries"),
        ("Electronics", "Electronics"),
        ("Miscellaneous", "Miscellaneous"),
        ("Personal Items", "Personal Items"),
    ]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="packing_items",
    )
    program = models.ForeignKey(
        "StudyAbroadProgram",
        on_delete=models.CASCADE,
        related_name="packing_items",
    )
    category = models.CharField(max_length=50, choices=CATEGORY_CHOICES)
    name = models.CharField(max_length=150)
    checked = models.BooleanField(default=False)

    class Meta:
        ordering = ["id"]

    def __str__(self):
        return f"{self.name} ({self.category})"