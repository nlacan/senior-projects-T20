from django.contrib import admin
from .models import StudyAbroadProgram


@admin.register(StudyAbroadProgram)
class StudyAbroadProgramAdmin(admin.ModelAdmin):
    list_display = ('title', 'host_country', 'host_city', 'university_name', 'term', 'tuition_cost')
    search_fields = ('title', 'host_country', 'host_city', 'university_name')
    list_filter = ('host_country', 'term')
    ordering = ('title',)
