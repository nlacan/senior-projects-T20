from django.contrib import admin
from django.urls import path, include
from account import views as account_views

urlpatterns = [
    path('admin/', admin.site.urls),
    path("", account_views.home_view, name="home"),
    path("programs/", include("program.urls")),
    path("account/", include("account.urls")),
    path("discussion/", include("discussionBoard.urls")),
    # path("appointment/", include("appointment.urls")),
    path("advisor/", include("advisor.urls")),
    path("medical/", include("medical.urls")),
]
