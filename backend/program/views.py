from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect, get_object_or_404
from .forms import ProgramComparisonForm
from decimal import Decimal
from django.db.models import Q
from django.contrib import messages
from django.urls import reverse

from account.models import StudentProfile
from .models import (
    BudgetItem, 
    PackingItem,
    Scholarship, 
    ScholarshipStatus,
    StudyAbroadProgram,
)

from .utili import fetch_weather

# Views for the Program Page
def _get_wishlist_qs(profile):
    if profile and hasattr(profile, "wishlist_programs"):
        return profile.wishlist_programs
    return None

@login_required(login_url="login")
def programs_list_view(request):
    profile, _ = StudentProfile.objects.get_or_create(user=request.user)
    wishlist_m2m = _get_wishlist_qs(profile)

    if request.method == "POST":
        action = request.POST.get("action")
        program_id = request.POST.get("program_id")
        program = get_object_or_404(StudyAbroadProgram, pk=program_id)

        if action == "toggle_wishlist" and wishlist_m2m is not None:
            if wishlist_m2m.filter(pk=program.pk).exists():
                wishlist_m2m.remove(program)
            else:
                wishlist_m2m.add(program)
            messages.success(request, f"Updated wishlist for {program.title}.")
        elif action == "select_program":
            profile.favorite_program = program
            profile.save(update_fields=["favorite_program"])
            messages.success(request, f"Selected {program.title} as your program.")

        return redirect(request.get_full_path())

    programs = list(StudyAbroadProgram.objects.all())
    wishlist_ids = set(wishlist_m2m.values_list("pk", flat=True)) if wishlist_m2m is not None else set()
    selected_id = profile.favorite_program_id

    selected_program = next((p for p in programs if p.pk == selected_id), None)
    wishlist_programs = [p for p in programs if p.pk in wishlist_ids and p.pk != selected_id]
    remaining_programs = [p for p in programs if p.pk not in wishlist_ids and p.pk != selected_id]

    country = request.GET.get("country", "").strip()
    university = request.GET.get("university", "").strip()
    semester = request.GET.get("semester", "").strip()
    max_cost_raw = request.GET.get("max_cost", "").strip()
    show_filters = request.GET.get("filters") == "1" or any([country, university, semester, max_cost_raw])
    is_selecting = request.GET.get("selecting") == "1"

    max_cost = None
    if max_cost_raw:
        try:
            max_cost = float(max_cost_raw)
        except ValueError:
            max_cost = None

    filtered_programs = []
    for p in remaining_programs:
        cost = float(p.tuition_cost or 0)
        if country and country.lower() not in (p.host_country or "").lower():
            continue
        if university and university.lower() not in (p.title or "").lower():
            continue
        if semester and semester.lower() not in (p.term or "").lower():
            continue
        if max_cost is not None and cost > max_cost:
            continue
        filtered_programs.append(p)

    unique_countries = sorted({
        (p.host_country or "").strip()
        for p in programs
        if (p.host_country or "").strip()
    })

    context = {
        "selected_program": selected_program,
        "wishlist_programs": wishlist_programs,
        "wishlist_ids": wishlist_ids,
        "remaining_programs": remaining_programs,
        "filtered_programs": filtered_programs,
        "unique_countries": unique_countries,
        "country": country,
        "university": university,
        "semester": semester,
        "max_cost": max_cost_raw,
        "show_filters": show_filters,
        "is_selecting": is_selecting,
        "clear_url": reverse("programList"),
    }
    return render(request, "program/programs_list.html", context)

@login_required(login_url="login")
def program_detail_view(request, pk):
    program = get_object_or_404(StudyAbroadProgram, pk=pk)
    profile, _ = StudentProfile.objects.get_or_create(user=request.user)
    wishlist_m2m = _get_wishlist_qs(profile)

    if request.method == "POST":
        action = request.POST.get("action")
        if action == "toggle_wishlist" and wishlist_m2m is not None:
            if wishlist_m2m.filter(pk=program.pk).exists():
                wishlist_m2m.remove(program)
            else:
                wishlist_m2m.add(program)
            messages.success(request, "Wishlist updated.")
        elif action == "select_program":
            profile.favorite_program = program
            profile.save(update_fields=["favorite_program"])
            messages.success(request, f"Selected {program.title} as your program.")
        return redirect("programDetail", pk=program.pk)

    is_wishlisted = wishlist_m2m.filter(pk=program.pk).exists() if wishlist_m2m is not None else False
    is_selected = profile.favorite_program_id == program.pk

    return render(
        request,
        "program/program_detail.html",
        {
            "program": program,
            "is_wishlisted": is_wishlisted,
            "is_selected": is_selected,
        },
    )

# Views for the Compare Programs Page
@login_required(login_url="login")
def compare_programs(request):
    form = ProgramComparisonForm(request.GET or None)
    first = None
    second = None
    rows = []

    if form.is_valid():
        first = form.cleaned_data["first"]
        second = form.cleaned_data["second"]

        attributes = [
            ("Country", getattr(first, "host_country", None), getattr(second, "host_country", None)),
            ("City", getattr(first, "host_city", None), getattr(second, "host_city", None)),
            ("University", getattr(first, "university", None), getattr(second, "university", None)),
            ("Term", getattr(first, "term", None), getattr(second, "term", None)),
            ("Tuition Cost", getattr(first, "tuition_cost", None), getattr(second, "tuition_cost", None)),
            ("Description", getattr(first, "description", None), getattr(second, "description", None)),
        ]

        for label, val1, val2 in attributes:
            if val1 in (None, "") or val2 in (None, ""):
                comparison = "missing"
            elif val1 == val2:
                comparison = "matching"
            else:
                comparison = "different"

            rows.append({
                "label": label,
                "first": val1,
                "second": val2,
                "comparison": comparison,
            })

    return render(request, "program/compare_programs.html", {
        "form": form,
        "first": first,
        "second": second,
        "rows": rows,
    })

# Views for the Packing List Page
PACKING_CATEGORIES = [
    "Documents",
    "Clothing",
    "Toiletries",
    "Electronics",
    "Miscellaneous",
    "Personal Items",
]

INITIAL_SECTIONS = {
    "Documents": ["Passport/Visa", "Travel Insurance", "Flight Tickets", "Student ID", "Emergency Cash Funds"],
    "Toiletries": ["Toothbrush", "Toothpaste", "Shampoo"],
    "Electronics": ["Phone", "Laptop", "Charger"],
    "Miscellaneous": ["Medication", "Travel Bag"],
    "Personal Items": ["Camera", "Notebook"],
}

def _get_climate_and_clothing(weather, fallback_term=""):
    if weather and weather.get("temperature") is not None:
        temp = round(float(weather["temperature"]))
        unit = weather.get("unit") or "F"
        humidity = weather.get("humidity")

        if unit == "C":
            temp_in_f = (temp * 9) / 5 + 32
            alt_temp = f"{round(temp_in_f)}°F"
        else:
            temp_in_f = temp
            alt_temp = f"{round(((temp - 32) * 5) / 9)}°C"

        temp_text = f"{temp}°{unit} / {alt_temp}"

        if temp_in_f < 50:
            return temp_text, "winter", [
                "Heavy Winter Coat",
                "Thermal Sweaters",
                "Gloves & Scarf",
                "Warm Boots",
            ]

        if temp_in_f >= 77:
            return temp_text, "summer", [
                "Lightweight T-shirts",
                "Shorts",
                "Sunglasses & Sun Hat",
                "Breathable Sneakers / Sandals",
            ]

        if temp_in_f < 65:
            items = ["Light Jacket / Cardigan", "Long-Sleeve Shirts", "Jeans / Trousers"]
            if humidity is not None and float(humidity) > 70:
                items.append("Compact Umbrella")
            return temp_text, "fall", items

        items = ["Light Windbreaker", "T-shirts & Layering Tops", "Comfortable Walking Shoes"]
        if humidity is not None and float(humidity) > 70:
            items.append("Compact Umbrella")
        return temp_text, "spring", items

    term_lower = (fallback_term or "").lower()
    if "winter" in term_lower:
        return "45°F / 7°C", "winter", ["Heavy Winter Coat", "Thermal Sweaters", "Gloves & Scarf", "Warm Boots"]
    if "summer" in term_lower:
        return "84°F / 29°C", "summer", ["Lightweight T-shirts", "Shorts", "Sunglasses & Sun Hat", "Breathable Sneakers / Sandals"]
    if "fall" in term_lower:
        return "64°F / 18°C", "fall", ["Light Jacket / Cardigan", "Long-Sleeve Shirts", "Jeans / Trousers", "Compact Umbrella"]
    if "spring" in term_lower:
        return "63°F / 17°C", "spring", ["Light Windbreaker", "T-shirts & Layering Tops", "Comfortable Walking Shoes"]

    return "--", "default", ["T-shirts", "Pants", "Shoes"]

def _seed_defaults(user, program, clothing_items):
    rows = []
    for category in PACKING_CATEGORIES:
        names = clothing_items if category == "Clothing" else INITIAL_SECTIONS.get(category, [])
        for name in names:
            rows.append(
                PackingItem(user=user, program=program, category=category, name=name, checked=False)
            )
    PackingItem.objects.bulk_create(rows)

@login_required(login_url="login")
def packing_list_view(request):
    profile, _ = StudentProfile.objects.get_or_create(user=request.user)
    program = profile.favorite_program

    if not program:
        messages.info(request, "Please select a program first to view your packing list.")
        return redirect("programList")

    lookup_location = f"{program.host_city}, {program.host_country}"
    weather = fetch_weather(lookup_location) or {}
    temp_text, season, clothing_items = _get_climate_and_clothing(weather, program.term)

    if not PackingItem.objects.filter(user=request.user, program=program).exists():
        _seed_defaults(request.user, program, clothing_items)

    if request.method == "POST":
        action = request.POST.get("action")

        if action == "add":
            trimmed = request.POST.get("item_name", "").strip()
            category = request.POST.get("category", "Documents")
            if trimmed and category in PACKING_CATEGORIES:
                PackingItem.objects.create(
                    user=request.user,
                    program=program,
                    category=category,
                    name=trimmed,
                )

        elif action == "toggle":
            item = get_object_or_404(
                PackingItem, pk=request.POST.get("item_id"), user=request.user, program=program
            )
            item.checked = not item.checked
            item.save(update_fields=["checked"])

        elif action == "remove":
            PackingItem.objects.filter(
                pk=request.POST.get("item_id"), user=request.user, program=program
            ).delete()

        elif action == "reset":
            PackingItem.objects.filter(user=request.user, program=program).delete()
            _seed_defaults(request.user, program, clothing_items)

        return redirect("packingList")

    all_items = PackingItem.objects.filter(user=request.user, program=program)
    sections = [
        {
            "title": cat,
            "items": [item for item in all_items if item.category == cat],
        }
        for cat in PACKING_CATEGORIES
    ]

    return render(
        request,
        "program/packing_list.html",
        {
            "program": program,
            "temp_text": temp_text,
            "season": season,
            "sections": sections,
            "categories": PACKING_CATEGORIES,
        },
    )

# Views for the Budget Calculator page
CATEGORY_COLORS = {
    "Tuition": "#3d6d87",
    "Housing": "#f5d976",
    "Flights": "#7fb8d9",
    "Daily Expenses": "#1f3b4d",
}
FALLBACK_COLORS = ["#3d6d87", "#f5d976", "#7fb8d9", "#1f3b4d", "#a9d6f5"]

@login_required(login_url="login")
def budget_calculator_view(request):

    profile, _ = StudentProfile.objects.get_or_create(user=request.user)
    program = profile.favorite_program

    if not program:
        return render(
            request,
            "program/budget_calculator.html",
            {"program": None},
        )

    budget_items = list(BudgetItem.objects.filter(program=program))
    budget_total = sum((Decimal(item.amount) for item in budget_items), Decimal("0"))

    # Match standalone scholarships or program-specific scholarships marked RECEIVED by this student
    received_ids = set(
        ScholarshipStatus.objects.filter(
            student=request.user,
            status=ScholarshipStatus.Status.RECEIVED,
        ).values_list("scholarship_id", flat=True)
    )

    received_scholarships = list(
        Scholarship.objects.filter(
            Q(program=program) | Q(program__isnull=True),
            id__in=received_ids,
        )
    )
    received_total = sum((Decimal(s.amount) for s in received_scholarships), Decimal("0"))
    out_of_pocket = max(budget_total - received_total, Decimal("0"))

    cumulative = Decimal("0")
    slices = []
    gradient_stops = []

    for index, item in enumerate(budget_items):
        amount = Decimal(item.amount)
        color = CATEGORY_COLORS.get(item.label, FALLBACK_COLORS[index % len(FALLBACK_COLORS)])
        start = float((cumulative / budget_total) * 100) if budget_total > 0 else 0.0
        cumulative += amount
        end = float((cumulative / budget_total) * 100) if budget_total > 0 else 0.0

        slices.append({
            "label": item.label,
            "amount": amount,
            "color": color,
        })
        gradient_stops.append(f"{color} {start:.2f}% {end:.2f}%")

    gradient = ", ".join(gradient_stops)

    return render(
        request,
        "program/budget_calculator.html",
        {
            "program": program,
            "budget_items": budget_items,
            "slices": slices,
            "gradient": gradient,
            "budget_total": budget_total,
            "received_scholarships": received_scholarships,
            "received_total": received_total,
            "out_of_pocket": out_of_pocket,
        },
    )

# Views for the Scholarship Matcher Page
@login_required(login_url="login")
def scholarship_matcher_view(request):
    profile, _ = StudentProfile.objects.get_or_create(user=request.user)
    program = profile.favorite_program

    if not program:
        return render(
            request,
            "program/scholarship_matcher.html",
            {"program": None},
        )

    if request.method == "POST":
        action = request.POST.get("action")
        scholarship_id = request.POST.get("scholarship_id")
        scholarship = get_object_or_404(Scholarship, pk=scholarship_id)

        if action == "save":
            ScholarshipStatus.objects.update_or_create(
                student=request.user,
                scholarship=scholarship,
                defaults={"status": ScholarshipStatus.Status.SAVED},
            )
            messages.success(request, f"Saved '{scholarship.name}'.")

        elif action == "remove":
            ScholarshipStatus.objects.filter(
                student=request.user,
                scholarship=scholarship,
            ).delete()
            messages.info(request, f"Removed '{scholarship.name}' from saved scholarships.")

        elif action == "update_status":
            new_status = request.POST.get("status", "").strip()
            valid_statuses = {choice[0] for choice in ScholarshipStatus.Status.choices}
            if new_status in valid_statuses:
                ScholarshipStatus.objects.update_or_create(
                    student=request.user,
                    scholarship=scholarship,
                    defaults={"status": new_status},
                )
                messages.success(request, f"Updated '{scholarship.name}' status.")

        return redirect("scholarshipMatcher")

    scholarships = list(
        Scholarship.objects.filter(
            Q(program=program) | Q(program__isnull=True)
        ).order_by("-amount", "name")
    )

    user_statuses = dict(
        ScholarshipStatus.objects.filter(student=request.user).values_list(
            "scholarship_id", "status"
        )
    )

    saved_scholarships = []
    available_scholarships = []

    for sch in scholarships:
        current_status = user_statuses.get(sch.id)
        if current_status is not None:
            saved_scholarships.append({
                "scholarship": sch,
                "status": current_status,
            })
        else:
            available_scholarships.append(sch)

    return render(
        request,
        "program/scholarship_matcher.html",
        {
            "program": program,
            "saved_scholarships": saved_scholarships,
            "available_scholarships": available_scholarships,
            "status_choices": ScholarshipStatus.Status.choices,
        },
    )
