from django.urls import path
from . import views


urlpatterns = [
    ## Returns list of programs
    path('get', views.programGetCatalogView.as_view(), name='programList'),

    ## Get weather from city and country
    path('<int:pk>/weather', views.ProgramWeatherView.as_view(), name='programWeather'),

]
