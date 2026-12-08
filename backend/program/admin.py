from django.contrib import admin
from .models import StudyAbroadProgram


@admin.register(StudyAbroadProgram)
class StudyAbroadProgramAdmin(admin.ModelAdmin):
  search_fields = ('name',)  # Change 'name' to whatever field holds the title
