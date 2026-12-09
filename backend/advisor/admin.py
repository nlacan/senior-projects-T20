from django.contrib import admin
from .models import AdvisorAppointment


@admin.register(AdvisorAppointment)
class AdvisorAppointmentAdmin(admin.ModelAdmin):
    list_display = ("student", "staff_name", "date", "time_slot", "created_at")
    list_filter = ("staff_name", "date")
    search_fields = ("student__email", "staff_name")
