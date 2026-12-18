from django.db import models

class CountryMedicalInfo(models.Model):
    country = models.CharField(max_length=100, unique=True)
    required_vaccines = models.JSONField(default=list, blank=True)
    recommended_vaccines = models.JSONField(default=list, blank=True)
    restricted_or_banned_medications = models.JSONField(default=list, blank=True)
    ada_and_accessibility = models.JSONField(default=dict, blank=True)

    class Meta:
        ordering = ["country"]

    def __str__(self):
        return self.country