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

    #published program fee if available
    program_fee = models.DecimalField(
        max_digits=10, decimal_places=2, null=True, blank=True
    )

    #application deadline
    application_deadline = models.DateField(null=True, blank=True)

    #description and overview of the program
    descripition = models.TextField()

    #stores the majors associated with the program
    majors = models.JSONField(default=list, blank=True)

    #stores the website link for the program
    source_url = models.URLField(max_length=1000, blank=True, default="")

    #return program name when displaying the object
    def __str__(self):
        return self.title