from django.urls import path
from .views import FavoriteProgramMedicalView

urlpatterns = [
    path("planner", FavoriteProgramMedicalView.as_view(), name="primaryMedical")


]