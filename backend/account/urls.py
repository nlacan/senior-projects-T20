from django.urls import path
from . import views

urlpatterns = [
    path("login/", views.login_view, name="login"),
    path("register/", views.register_view, name="register"),
    path("logout/", views.logout_view, name="logout"),
    path("dashboard/", views.dashboard_view, name="dashboard"),
    path("create-profile/", views.create_profile_view, name="create_profile"),
    path("export-pdf/", views.export_summary_view, name="export_pdf"),
]
