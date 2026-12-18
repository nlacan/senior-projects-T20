from django.contrib import admin
from django.urls import path, include
from account.views import *

urlpatterns = [
    path('admin/', admin.site.urls),
   
    path("programs/", include("program.urls")),
    path("account/", include("account.urls")),
    path("discussion/", include("discussionBoard.urls")),
    # path("appointment/", include("appointment.urls")),
    path("advisor/", include("advisor.urls")),
    path("medical/", include("medical.urls")),
]
