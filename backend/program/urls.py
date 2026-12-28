from django.contrib.auth.views import LoginView
from django.urls import path
from . import views


urlpatterns = [
    path('', views.programs_list_view, name='programList'),
    path('<int:pk>/', views.program_detail_view, name='programDetail'),

    # Django page for FR-9 program comparison
    path('compare-page/', views.compare_programs, name='programComparePage'),

    # Django login for program comparison
    path('compare-login/', LoginView.as_view(template_name='program/login.html', next_page='programComparePage'), name='programCompareLogin'),

    # Django path to route to packing list page
    path("packing-list/", views.packing_list_view, name="packingList"),

    # Django path to route to budget calculator page
    path("budget/", views.budget_calculator_view, name="budgetCalculator"),

    # Django path to route to scholarship matcher page
    path("scholarships/", views.scholarship_matcher_view, name="scholarshipMatcher"),
]