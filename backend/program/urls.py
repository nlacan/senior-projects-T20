from django.contrib.auth.views import LoginView
from django.urls import path
from . import django_views, views


urlpatterns = [
    path('', django_views.programs_list_view, name='programList'),
    path('<int:pk>/', django_views.program_detail_view, name='programDetail'),

    # Django page for FR-9 program comparison
    path('compare-page/', views.compare_programs, name='programComparePage'),

    # Django login for program comparison
    path('compare-login/', LoginView.as_view(template_name='program/login.html', next_page='programComparePage'), name='programCompareLogin'),

    # Django page to route to packing list
    path("packing-list/", django_views.packing_list_view, name="packingList"),
]




