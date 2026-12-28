# Django views for the study abroad program comparison feature.
from django.contrib import messages
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.urls import reverse

from account.models import StudentProfile
from .models import StudyAbroadProgram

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