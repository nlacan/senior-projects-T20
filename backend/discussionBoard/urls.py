# program/urls.py
from django.urls import path
from . import views


urlpatterns = [
    # --- Discussion Board ---
    path("", views.discussion_board_view, name="discussionBoard"),
]
