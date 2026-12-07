from django.urls import path
from . import views


urlpatterns = [
    path('get', views.programGetCatalogView.as_view(), name='programList'),
    path('weather', views.ProgramWeatherView.as_view(), name='programWeather'),
]
