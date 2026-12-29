from django.contrib import messages
from django.contrib.auth import get_user_model, authenticate, login, logout, update_session_auth_hash
from django.contrib.auth.decorators import login_required
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.db import IntegrityError
from django.shortcuts import redirect, render
from django.urls import NoReverseMatch, reverse
from django.utils.http import url_has_allowed_host_and_scheme
from decimal import Decimal, InvalidOperation
from django.utils.dateparse import parse_date
from django.db.models import Q
from django.utils import timezone

from advisor.models import AdvisorAppointment
from program.models import BudgetItem, PackingItem, ScholarshipStatus, StudyAbroadProgram
from .models import StudentProfile

User = get_user_model()

DEFAULT_INCOMPLETE_SECTIONS =[
    "Profile details",
    "Program Selection",
    "Visa Application",
    "Budget Review",
    "Scholarship Application",
    "Housing Planner",
    "Flight Booking",
    "Health Insurance Form",
    "Packing Checklist",
]

PACKING_CATEGORIES = [
    "Documents",
    "Clothing",
    "Toiletries",
    "Electronics",
    "Miscellaneous",
    "Personal Items",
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
def create_profile_view(request):
    profile, _ = StudentProfile.objects.get_or_create(user=request.user)
    field_names = {f.name for f in StudentProfile._meta.fields}

    values = {
        "first_name": request.user.first_name or "",
        "last_name": request.user.last_name or "",
        "dob": "",
        "major": getattr(profile, "major", "") or "",
        "gpa": "",
        "home_country": "",
    }

    prefs = getattr(profile, "preferences", None)
    if isinstance(prefs, dict):
        values["dob"] = prefs.get("dob") or ""
        if prefs.get("gpa") is not None:
            values["gpa"] = str(prefs.get("gpa"))
        values["home_country"] = prefs.get("home_country") or ""

    if "dob" in field_names and getattr(profile, "dob", None):
        values["dob"] = profile.dob.isoformat()
    if "gpa" in field_names and getattr(profile, "gpa", None) is not None:
        values["gpa"] = str(profile.gpa)
    if "home_country" in field_names and getattr(profile, "home_country", None):
        values["home_country"] = profile.home_country

    if request.method == "POST":
        first_name = request.POST.get("first_name", "").strip()
        last_name = request.POST.get("last_name", "").strip()
        dob_raw = request.POST.get("dob", "").strip()
        major = request.POST.get("major", "").strip()
        gpa_raw = request.POST.get("gpa", "").strip()
        home_country = request.POST.get("home_country", "").strip()

        values.update({
            "first_name": first_name,
            "last_name": last_name,
            "dob": dob_raw,
            "major": major,
            "gpa": gpa_raw,
            "home_country": home_country,
        })

        if not first_name or not last_name or not dob_raw or not major:
            messages.error(request, "Please fill out all required profile fields.")
            return render(request, "account/create_profile.html", values)

        parsed_dob = parse_date(dob_raw)
        gpa_val = None
        if gpa_raw:
            try:
                gpa_val = float(Decimal(gpa_raw))
            except InvalidOperation:
                messages.error(request, "Enter a valid GPA.")
                return render(request, "account/create_profile.html", values)

        request.user.first_name = first_name
        request.user.last_name = last_name
        request.user.save(update_fields=["first_name", "last_name"])

        update_fields = []
        if "major" in field_names:
            profile.major = major
            update_fields.append("major")
        if "dob" in field_names and parsed_dob:
            profile.dob = parsed_dob
            update_fields.append("dob")
        if "gpa" in field_names:
            profile.gpa = gpa_val
            update_fields.append("gpa")
        if "home_country" in field_names:
            profile.home_country = home_country
            update_fields.append("home_country")
        if "preferences" in field_names:
            next_prefs = dict(prefs) if isinstance(prefs, dict) else {}
            next_prefs.update({
                "dob": dob_raw,
                "gpa": gpa_val,
                "home_country": home_country,
            })
            profile.preferences = next_prefs
            update_fields.append("preferences")

        if update_fields:
            profile.save(update_fields=update_fields)

        messages.success(request, "Profile saved.")
        return redirect("dashboard")

    return render(request, "account/create_profile.html", values)

# Views for User to edit profile
@login_required(login_url="login")
def edit_profile_view(request):
    profile, _ = StudentProfile.objects.get_or_create(user=request.user)
    field_names = {f.name for f in StudentProfile._meta.fields}

    values = {
        "first_name": request.user.first_name or "",
        "last_name": request.user.last_name or "",
        "dob": "",
        "major": getattr(profile, "major", "") or "",
        "gpa": "",
        "home_country": "",
        "is_editing": True,
    }

    prefs = getattr(profile, "preferences", None)
    if isinstance(prefs, dict):
        values["dob"] = prefs.get("dob") or ""
        if prefs.get("gpa") is not None:
            values["gpa"] = str(prefs.get("gpa"))
        values["home_country"] = prefs.get("home_country") or ""

    if "dob" in field_names and getattr(profile, "dob", None):
        values["dob"] = profile.dob.isoformat()
    if "gpa" in field_names and getattr(profile, "gpa", None) is not None:
        values["gpa"] = str(profile.gpa)
    if "home_country" in field_names and getattr(profile, "home_country", None):
        values["home_country"] = profile.home_country

    if request.method == "POST":
        first_name = request.POST.get("first_name", "").strip()
        last_name = request.POST.get("last_name", "").strip()
        dob_raw = request.POST.get("dob", "").strip()
        major = request.POST.get("major", "").strip()
        gpa_raw = request.POST.get("gpa", "").strip()
        home_country = request.POST.get("home_country", "").strip()

        values.update({
            "first_name": first_name,
            "last_name": last_name,
            "dob": dob_raw,
            "major": major,
            "gpa": gpa_raw,
            "home_country": home_country,
        })

        if not first_name or not last_name or not dob_raw or not major:
            messages.error(request, "Please fill out all required profile fields.")
            return render(request, "account/edit_profile.html", values)

        parsed_dob = parse_date(dob_raw)
        gpa_val = None
        if gpa_raw:
            try:
                gpa_val = float(Decimal(gpa_raw))
            except InvalidOperation:
                messages.error(request, "Enter a valid GPA.")
                return render(request, "account/edit_profile.html", values)

        request.user.first_name = first_name
        request.user.last_name = last_name
        request.user.save(update_fields=["first_name", "last_name"])

        update_fields = []
        if "major" in field_names:
            profile.major = major
            update_fields.append("major")
        if "dob" in field_names and parsed_dob:
            profile.dob = parsed_dob
            update_fields.append("dob")
        if "gpa" in field_names:
            profile.gpa = gpa_val
            update_fields.append("gpa")
        if "home_country" in field_names:
            profile.home_country = home_country
            update_fields.append("home_country")
        if "preferences" in field_names:
            next_prefs = dict(prefs) if isinstance(prefs, dict) else {}
            next_prefs.update({
                "dob": dob_raw,
                "gpa": gpa_val,
                "home_country": home_country,
            })
            profile.preferences = next_prefs
            update_fields.append("preferences")

        if update_fields:
            profile.save(update_fields=update_fields)

        messages.success(request, "Profile updated successfully.")
        return redirect("dashboard")

    return render(request, "account/edit_profile.html", values)


@login_required(login_url="login")
def change_password_view(request):
    if request.method == "POST":
        current_password = request.POST.get("current_password", "")
        new_password = request.POST.get("new_password", "")
        confirm_password = request.POST.get("confirm_password", "")

        if not request.user.check_password(current_password):
            messages.error(request, "Your current password is incorrect.")
            return render(request, "account/change_password.html")

        if new_password != confirm_password:
            messages.error(request, "New passwords do not match.")
            return render(request, "account/change_password.html")

        try:
            validate_password(new_password, user=request.user)
        except ValidationError as exc:
            for err in exc.messages:
                messages.error(request, err)
            return render(request, "account/change_password.html")

        request.user.set_password(new_password)
        request.user.save(update_fields=["password"])
        # Keep the user logged in after changing their password
        update_session_auth_hash(request, request.user)

        messages.success(request, "Your password has been updated.")
        return redirect("edit_profile")

    return render(request, "account/change_password.html")

# View for the User's dashboard
@login_required(login_url="login")
def dashboard_view(request):
    profile, _ = StudentProfile.objects.get_or_create(user=request.user)
    favorite_program = profile.favorite_program

    first_name = request.user.first_name or "User"

    today = timezone.localdate()
    days_until_study_abroad = None
    if favorite_program and getattr(favorite_program, "start_date", None):
        delta = (favorite_program.start_date - today).days
        days_until_study_abroad = max(delta, 0)

    next_appt = (
        AdvisorAppointment.objects.filter(student=request.user, date__gte=today)
        .order_by("date", "time_slot")
        .first()
    )
    upcoming_meetings = (
        f"{next_appt.date.strftime('%b %d, %Y')} at {next_appt.time_slot} ({next_appt.staff_name})"
        if next_appt
        else "None scheduled"
    )

    context = {
        "first_name": first_name,
        "favorite_program": favorite_program,
        "days_until_study_abroad": days_until_study_abroad,
        "upcoming_meetings": upcoming_meetings,
        "incomplete_sections": DEFAULT_INCOMPLETE_SECTIONS,
    }
    return render(request, "account/dashboard.html", context)

@login_required(login_url="login")
def export_summary_view(request):
    profile, _ = StudentProfile.objects.get_or_create(user=request.user)
    selected_program = profile.favorite_program

    prefs = profile.preferences if isinstance(getattr(profile, "preferences", None), dict) else {}
    dob_val = getattr(profile, "dob", None) or prefs.get("dob") or "Not provided"
    major_val = getattr(profile, "major", None) or "Not provided"
    gpa_val = getattr(profile, "gpa", None)
    if gpa_val is None:
        gpa_val = prefs.get("gpa")
    home_country_val = getattr(profile, "home_country", None) or prefs.get("home_country") or "Not provided"

    wishlisted_programs = []
    if hasattr(profile, "wishlist_programs"):
        qs = profile.wishlist_programs.all()
        if selected_program:
            qs = qs.exclude(pk=selected_program.pk)
        wishlisted_programs = list(qs)

    budget_items = []
    budget_total = Decimal("0")
    tracked_scholarships = []
    received_total = Decimal("0")
    out_of_pocket = Decimal("0")

    if selected_program:
        budget_items = list(BudgetItem.objects.filter(program=selected_program))
        budget_total = sum((Decimal(item.amount) for item in budget_items), Decimal("0"))

        tracked_scholarships = list(
            ScholarshipStatus.objects.filter(student=request.user)
            .filter(Q(scholarship__program=selected_program) | Q(scholarship__program__isnull=True))
            .select_related("scholarship")
            .order_by("-scholarship__amount", "scholarship__name")
        )

        received_total = sum(
            (
                Decimal(entry.scholarship.amount)
                for entry in tracked_scholarships
                if entry.status == ScholarshipStatus.Status.RECEIVED
            ),
            Decimal("0"),
        )
        out_of_pocket = max(budget_total - received_total, Decimal("0"))

    packing_sections = []
    total_packing_items = 0
    packed_items_count = 0

    if selected_program:
        all_packing = list(PackingItem.objects.filter(user=request.user, program=selected_program))
        total_packing_items = len(all_packing)
        packed_items_count = sum(1 for item in all_packing if item.checked)

        for cat in PACKING_CATEGORIES:
            cat_items = [item for item in all_packing if item.category == cat]
            if cat_items:
                packing_sections.append({"title": cat, "items": cat_items})

    appointments = list(
        AdvisorAppointment.objects.filter(student=request.user).order_by("date", "time_slot")
    )

    context = {
        "profile": profile,
        "dob_val": dob_val,
        "major_val": major_val,
        "gpa_val": gpa_val if gpa_val is not None else "Not provided",
        "home_country_val": home_country_val,
        "selected_program": selected_program,
        "wishlisted_programs": wishlisted_programs,
        "budget_items": budget_items,
        "budget_total": budget_total,
        "tracked_scholarships": tracked_scholarships,
        "received_total": received_total,
        "out_of_pocket": out_of_pocket,
        "packing_sections": packing_sections,
        "total_packing_items": total_packing_items,
        "packed_items_count": packed_items_count,
        "appointments": appointments,
        "generated_date": timezone.localdate(),
    }
    return render(request, "account/export_pdf.html", context)