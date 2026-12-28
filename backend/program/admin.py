from django.contrib import admin
from .models import StudyAbroadProgram, Scholarship, ScholarshipStatus, BudgetItem

@admin.register(StudyAbroadProgram)
class StudyAbroadProgramAdmin(admin.ModelAdmin):
    list_display = ('title', 'host_country', 'host_city', 'university_name', 'term', 'tuition_cost', 'start_date')
    search_fields = ('title', 'host_country', 'host_city', 'university_name', 'start_date')
    list_filter = ('host_country', 'term')
    ordering = ('title',)

@admin.register(Scholarship)
class ScholarshipAdmin(admin.ModelAdmin):
    list_display = ('name', 'program', 'amount', 'deadline', 'has_link')
    search_fields = ('name', 'description')
    list_filter = ('program',)
    ordering = ('deadline',)

    @admin.display(boolean=True, description='Has link?')
    def has_link(self, obj):
        return bool(obj.link)

@admin.register(ScholarshipStatus)
class ScholarshipStatusAdmin(admin.ModelAdmin):
    list_display = ('student', 'scholarship', 'status', 'updated_at')
    list_filter = ('status',)
    search_fields = ('student__email', 'scholarship__name')

@admin.register(BudgetItem)
class BudgetItemAdmin(admin.ModelAdmin):
    list_display = ('program', 'label', 'amount')
    list_filter = ('program', 'label')
    ordering = ('program', 'label')