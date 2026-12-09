from django.db import models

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

    #cost of the program
    tuition_cost = models.DecimalField(
        max_digits=10, decimal_places=2, null=True, blank=True
    )

    #any extra information would be add here and be put here so descirption basically
    description = models.TextField()

    #stores the majors associated with the program
    majors = models.JSONField(default=list, blank=True)

    #stores the website link for the program
    source_url = models.URLField(max_length=1000, blank=True, default="")

    # Budget fk
    country_cost = models.ForeignKey(       
         'CountryCost',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='budget_cost')
    
    #return program name when displaying the object
    def __str__(self):
        return self.title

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