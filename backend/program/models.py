from django.db import models

# Create your models here.
class StudyAbroadProgram(models.Model):
    #storing name
    title = models.CharField(max_length=200)

    #storing location of the program
    host_country = models.CharField(max_length=100)
    host_city = models.CharField(max_length=100)

    #name of universty that would be hosting the the program and term its in
    university_name = models.CharField(max_length =200)
    term = models.CharField(max_length=50)

    #cost of the program 
    tuition_cost = models.DecimalField(max_digits=10,decimal_places=2)
    application_deadline =models.DateField()

    #any extra information would be add here and be put here so descirption basically
    descripition = models.TextField()

    #return program wname when displaying the object
    def __str__(self):
        return self.title
    