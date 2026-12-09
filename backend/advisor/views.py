import calendar
from datetime import date
from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from .models import AdvisorAppointment

STAFF_LIST = ["Any", "Sarah Jenkins", "Marcus Vance", "Elena Rostova"]
SPECIFIC_STAFF = ["Sarah Jenkins", "Marcus Vance", "Elena Rostova"]
TIME_SLOTS = [
    "09:00 AM",
    "10:00 AM",
    "11:00 AM",
    "01:00 PM",
    "02:00 PM",
    "03:00 PM",
]


@login_required
def book_appointment_view(request):
    try:
        year = int(request.GET.get("year", 2027))
        month = int(request.GET.get("month", 1))
        day = int(request.GET.get("day", 1))
        selected_date = date(year, month, day)
    except ValueError:
        selected_date = date(2027, 1, 1)
        year, month = selected_date.year, selected_date.month

    selected_staff = request.GET.get("staff", "Any")
    if selected_staff not in STAFF_LIST:
        selected_staff = "Any"

    if request.method == "POST":
        chosen_date_str = request.POST.get("selected_date")
        chosen_time = request.POST.get("selected_time")
        chosen_staff = request.POST.get("selected_staff", "Any")

        if chosen_date_str and chosen_time:
            chosen_date = date.fromisoformat(chosen_date_str)

            # If "Any" was chosen, assign the first staff member not already booked at that time
            assigned_staff = chosen_staff
            if chosen_staff == "Any":
                taken_staff = set(
                    AdvisorAppointment.objects.filter(
                        date=chosen_date, time_slot=chosen_time
                    ).values_list("staff_name", flat=True)
                )
                available_staff = [s for s in SPECIFIC_STAFF if s not in taken_staff]
                if not available_staff:
                    messages.error(request, "That time slot is no longer available.")
                    return redirect(
                        f"{request.path}?year={year}&month={month}&day={selected_date.day}&staff={chosen_staff}"
                    )
                assigned_staff = available_staff[0]

            _, created = AdvisorAppointment.objects.get_or_create(
                staff_name=assigned_staff,
                date=chosen_date,
                time_slot=chosen_time,
                defaults={"student": request.user},
            )

            if created:
                messages.success(
                    request,
                    f"Appointment booked for {chosen_date} at {chosen_time} with {assigned_staff}.",
                )
            else:
                messages.error(
                    request,
                    f"{assigned_staff} is already booked at {chosen_time} on {chosen_date}.",
                )

            return redirect(
                f"{request.path}?year={year}&month={month}&day={selected_date.day}&staff={chosen_staff}"
            )
        else:
            messages.error(request, "Please select a time slot before booking.")

    # Filter out time slots that are already booked for the selected date & staff
    booked_qs = AdvisorAppointment.objects.filter(date=selected_date)
    if selected_staff != "Any":
        taken_slots = set(
            booked_qs.filter(staff_name=selected_staff).values_list("time_slot", flat=True)
        )
    else:
        # Under "Any", a slot is only unavailable if all 3 advisors are booked at that time
        taken_slots = {
            slot
            for slot in TIME_SLOTS
            if booked_qs.filter(time_slot=slot).count() >= len(SPECIFIC_STAFF)
        }

    available_slots = [slot for slot in TIME_SLOTS if slot not in taken_slots]

    cal = calendar.Calendar(firstweekday=6)
    month_days = cal.monthdatescalendar(year, month)

    prev_year, prev_month = (year - 1, 12) if month == 1 else (year, month - 1)
    next_year, next_month = (year + 1, 1) if month == 12 else (year, month + 1)

    first_name = getattr(getattr(request.user, "studentprofile", None), "first_name", "") or "User"

    context = {
        "first_name": first_name,
        "month_label": date(year, month, 1).strftime("%B %Y"),
        "year": year,
        "month": month,
        "selected_date": selected_date,
        "selected_date_iso": selected_date.isoformat(),
        "month_days": month_days,
        "prev_year": prev_year,
        "prev_month": prev_month,
        "next_year": next_year,
        "next_month": next_month,
        "staff_list": STAFF_LIST,
        "selected_staff": selected_staff,
        "time_slots": available_slots,
    }
    return render(request, "advisor/book_appointment.html", context)
