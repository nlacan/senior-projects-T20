from django.db import models
from django.conf import settings


class AdvisorAppointment(models.Model):
    student = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="advisor_appointments",
    )
    staff_name = models.CharField(max_length=100)
    date = models.DateField()
    time_slot = models.CharField(max_length=20)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["date", "time_slot"]
        unique_together = ("staff_name", "date", "time_slot")

    def __str__(self):
        return f"{self.student.email} - {self.staff_name} on {self.date} at {self.time_slot}"
