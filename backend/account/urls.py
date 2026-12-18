from django.urls import path
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from django.contrib.auth.views import LoginView
from .views import (
    StudentProfileCreateView,
    StudentProfileRetrieveUpdateView,
    UserRegisterView,
    WishlistItemView,
    WishlistListView,
    UserDetailView,
    TokenAndSessionLoginView
)

urlpatterns = [
    path("register/", UserRegisterView.as_view(), name="register"),
    path("token/", TokenAndSessionLoginView.as_view(), name="get_token"),
    path("token/refresh/", TokenRefreshView.as_view(), name="refresh"),

    
    path("user/", UserDetailView.as_view(), name="user-details"),

    path("profile/", StudentProfileRetrieveUpdateView.as_view(), name="profile"),
    path("profile/create/", StudentProfileCreateView.as_view(), name="create_student_profile"),

    ## Attach a wishlist item to a student profile
    path("profile/wishlist/<int:program_id>/", WishlistItemView.as_view(), name="wishlist-item"),
    path("wishlist/", WishlistListView.as_view(), name="wishlist-list"),


    ## TEMP FOR DJANGO AUTH
    path("login/", LoginView.as_view(template_name="program/login.html"), name="login"),
]
