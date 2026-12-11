from django.urls import path
from . import views


urlpatterns = [
    ## Returns list of programs
    path('get', views.programGetCatalogView.as_view(), name='programList'),

    ## Get weather from city and country
    path('<int:pk>/weather', views.ProgramWeatherView.as_view(), name='programWeather'),

    ## Get scholarships for a program (includes standalone ones open to anyone)
    path('<int:pk>/scholarships', views.ProgramScholarshipsView.as_view(), name='programScholarships'),

    ## Get budget line items for a program
    path('<int:pk>/budget', views.ProgramBudgetView.as_view(), name='programBudget'),

    ## Set/update/remove the logged-in student's status on one scholarship
    path('scholarships/<int:pk>/status', views.ScholarshipStatusView.as_view(), name='scholarshipStatus'),
    
    ## Compare two selected study abroad programs
    path('compare', views.ProgramCompareView.as_view(), name='programCompare'),
]
