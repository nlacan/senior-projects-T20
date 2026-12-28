from django.contrib.auth.decorators import login_required
from django.shortcuts import render
from .forms import ProgramComparisonForm

@login_required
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
