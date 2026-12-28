from django.contrib import messages
from django.contrib.auth import get_user_model, authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.db import IntegrityError
from django.shortcuts import redirect, render
from django.urls import NoReverseMatch, reverse
from django.utils.http import url_has_allowed_host_and_scheme

User = get_user_model()

DEFAULT_INCOMPLETE_SECTIONS =[
    "Profile details",
    "Program Selection",
    "Visa Application",
    "Budgect Review",
    "Scholarship Application",
    "Housing Planner",
    "Flight Booking",
    "Health Insurance Form",
    "Packing Checklist",
]

def home_view(request):
    if request.user.is_authenticated:
        return redirect("dashboard")
    return render(request, "account/home.html")

def login_view(request):
    if request.user.is_authenticated:
        return redirect("dashboard")

    email = ""
    if request.method == "POST":
        email = request.POST.get("email", "").strip().lower()
        password = request.POST.get("password", "")

        # Works for custom User models with USERNAME_FIELD = "email"
        # and standard backends expecting username=.
        user = authenticate(request, email=email, password=password)
        if user is None:
            user = authenticate(request, username=email, password=password)

        if user is not None:
            login(request, user)
            next_url = request.POST.get("next") or request.GET.get("next")
            if next_url and url_has_allowed_host_and_scheme(
                url=next_url,
                allowed_hosts={request.get_host()},
                require_https=request.is_secure(),
            ):
                return redirect(next_url)
            return redirect("dashboard")

        messages.error(request, "Invalid email or password.")

    return render(request, "account/login.html", {"email": email})


def register_view(request):
    if request.user.is_authenticated:
        return redirect("dashboard")

    email = ""
    if request.method == "POST":
        email = request.POST.get("email", "").strip().lower()
        password = request.POST.get("password", "")

        if len(password) < 8:
            messages.error(request, "Password must be at least 8 characters.")
            return render(request, "account/register.html", {"email": email})

        username_field = getattr(User, "USERNAME_FIELD", "username")
        create_kwargs = {"password": password}

        if username_field == "email":
            create_kwargs["email"] = email
        else:
            create_kwargs[username_field] = email
            if any(f.name == "email" for f in User._meta.fields):
                create_kwargs["email"] = email

        try:
            user = User.objects.create_user(**create_kwargs)
        except IntegrityError:
            messages.error(request, "An account with that email already exists.")
            return render(request, "account/register.html", {"email": email})

        authenticated_user = authenticate(request, email=email, password=password) or authenticate(
            request, username=email, password=password
        )
        login(request, authenticated_user or user)

        try:
            return redirect("create_profile")
        except NoReverseMatch:
            return redirect("dashboard")

    return render(request, "account/register.html", {"email": email})


@login_required(login_url="login")
def logout_view(request):
    if request.method == "POST":
        logout(request)
        return redirect("home")
    return redirect("dashboard")


@login_required(login_url="login")
def dashboard_view(request):
    profile = getattr(request.user, "studentprofile", None)
    favorite_program = getattr(profile, "favorite_program", None) if profile else None

    first_name = (
        getattr(profile, "first_name", None)
        or getattr(request.user, "first_name", None)
        or "User"
    )

    context = {
        "first_name": first_name,
        "favorite_program": favorite_program,
        "days_until_study_abroad": 0,
        "upcoming_meetings": "None scheduled",
        "incomplete_sections": DEFAULT_INCOMPLETE_SECTIONS,
    }
    return render(request, "account/dashboard.html", context)