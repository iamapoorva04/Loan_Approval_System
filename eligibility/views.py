from django.http import Http404
from django.shortcuts import render

from .assessment import assess
from .forms import EligibilityForm
from .loan_types import LOAN_TYPES


def picker(request):
    return render(request, "eligibility/picker.html", {"loan_types": LOAN_TYPES})


def check(request, loan_type):
    if loan_type not in LOAN_TYPES:
        raise Http404
    result = None
    if request.method == "POST":
        form = EligibilityForm(request.POST, loan_type=loan_type)
        if form.is_valid():
            # drop empty optional fields; keep real zeros
            data = {k: v for k, v in form.cleaned_data.items() if v not in (None, "")}
            result = assess(loan_type, data)
    else:
        form = EligibilityForm(loan_type=loan_type)
    return render(request, "eligibility/check.html", {
        "cfg": LOAN_TYPES[loan_type], "form": form, "result": result})