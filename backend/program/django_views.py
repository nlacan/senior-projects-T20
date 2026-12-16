# Django views for the study abroad program comparison feature.

from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from .forms import ProgramComparisonForm

# FR-9: Compare two study abroad programs using Django templates.

@login_required(login_url="programCompareLogin")
def compare_programs_page(request):

    form = ProgramComparisonForm(request.GET or None)

    first = None
    second = None
    rows = []

    if form.is_valid():

        # Get the two selected programs
        first = form.cleaned_data["first"]
        second = form.cleaned_data["second"]

        # Attributes used for comparison
        fields = [
            ("Country", "host_country"),
            ("City", "host_city"),
            ("University", "university_name"),
            ("Term", "term"),
            ("Tuition Cost", "tuition_cost"),
            ("Description", "description"),
        ]

        # Compare the attributes of both programs
        for label, field in fields:

            first_value = getattr(first, field)
            second_value = getattr(second, field)

            # Determine whether values are missing, matching, or different
            if first_value in (None, "") or second_value in (None, ""):
                comparison = "missing"

            elif first_value == second_value:
                comparison = "matching"

            else:
                comparison = "different"

            rows.append({
                "label": label,
                "first": first_value,
                "second": second_value,
                "comparison": comparison,
            })

    # Send the comparison data to the Django template
    context = {
        "form": form,
        "first": first,
        "second": second,
        "rows": rows,
    }

    return render(
        request,
        "program/compare_programs.html",
        context
    )