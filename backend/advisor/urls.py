from django.urls import path
from . import views

urlpatterns = [
    path("book/", views.book_appointment_view, name="book_appointment"),
]
