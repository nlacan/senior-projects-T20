# Django views for the study abroad program comparison feature.
from django.contrib import messages
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.urls import reverse

from account.models import StudentProfile
from .models import StudyAbroadProgram, PackingItem
from .utili import fetch_weather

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

@login_required(login_url="login")
def compare_programs_page(request):
    programs = StudyAbroadProgram.objects.order_by("title")
    first_raw = request.GET.get("first", "").strip()
    second_raw = request.GET.get("second", "").strip()

    first_program = None
    second_program = None
    error_message = ""

    if first_raw or second_raw:
        try:
            first_id = int(first_raw)
            second_id = int(second_raw)
        except ValueError:
            error_message = "Please select two valid programs."
        else:
            if first_id == second_id:
                error_message = "Please select two different programs."
            else:
                first_program = programs.filter(pk=first_id).first()
                second_program = programs.filter(pk=second_id).first()
                if not first_program or not second_program:
                    error_message = "One or both selected programs could not be found."

    return render(
        request,
        "program/compare_programs.html",
        {
            "programs": programs,
            "first_program": first_program,
            "second_program": second_program,
            "error_message": error_message,
        },
    )

# Packing List Views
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
