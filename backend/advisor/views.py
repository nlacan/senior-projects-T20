import calendar
from datetime import date
from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth.decorators import login_required

STAFF_LIST = ["Any", "Sarah Jenkins", "Marcus Vance", "Elena Rostova"]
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
        chosen_date = request.POST.get("selected_date")
        chosen_time = request.POST.get("selected_time")
        chosen_staff = request.POST.get("selected_staff", "Any")

        if chosen_date and chosen_time:
            messages.success(
                request,
                f"Appointment booked for {chosen_date} at {chosen_time} (Staff: {chosen_staff}).",
            )
            return redirect(
                f"{request.path}?year={year}&month={month}&day={selected_date.day}&staff={chosen_staff}"
            )
        else:
            messages.error(request, "Please select a time slot before booking.")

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
        "time_slots": TIME_SLOTS,
    }
    return render(request, "advisor/book_appointment.html", context)
