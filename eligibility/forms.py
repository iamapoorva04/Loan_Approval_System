from django import forms
from .loan_types import LOAN_TYPES

ASSET_FIELDS = ["residential_assets", "commercial_assets", "luxury_assets", "bank_assets"]
OPTIONAL_FIELDS = ["dependents", "education"] + ASSET_FIELDS


class EligibilityForm(forms.Form):
    # ---- common to most loans ----
    age = forms.IntegerField(min_value=18, max_value=80, label="Age")
    employment = forms.ChoiceField(
        choices=[("salaried", "Salaried"), ("self_employed", "Self-employed")],
        label="Employment type")
    income_annum = forms.IntegerField(min_value=1, label="Annual income (₹)")
    existing_emi = forms.IntegerField(min_value=0, initial=0,
                                      label="Existing EMIs per month (₹)")
    cibil = forms.IntegerField(min_value=300, max_value=900, label="CIBIL score")
    loan_amount = forms.IntegerField(min_value=10000, label="Loan amount (₹)")
    tenure_years = forms.IntegerField(min_value=1, max_value=30, label="Tenure (years)")
    property_value = forms.IntegerField(min_value=1, label="Property value (₹)")

    # ---- gold ----
    gold_value = forms.IntegerField(min_value=1, label="Value of your gold (₹)")
    tenure_months = forms.IntegerField(min_value=1, max_value=60,
                                       label="Repayment period (months)")

    # ---- education ----
    course_years = forms.FloatField(min_value=0.5, max_value=7, label="Course duration (years)")
    repayment_years = forms.IntegerField(min_value=1, max_value=30,
                                         label="Repayment period after the course (years)")
    collateral_value = forms.IntegerField(min_value=0,
                                          label="Value of collateral you can offer (₹, 0 if none)")
    coapp_income_annum = forms.IntegerField(min_value=1, label="Co-applicant's annual income (₹)")
    coapp_existing_emi = forms.IntegerField(min_value=0, initial=0,
                                            label="Co-applicant's existing EMIs per month (₹)")
    coapp_cibil = forms.IntegerField(min_value=300, max_value=900,
                                     label="Co-applicant's CIBIL score")

    # ---- business ----
    business_vintage = forms.FloatField(min_value=0, max_value=80, label="Years in business")
    annual_turnover = forms.IntegerField(min_value=1, label="Annual turnover (₹)")
    annual_profit = forms.IntegerField(min_value=1, label="Annual business profit (₹)")

    # ---- optional section: enables the ML indicator ----
    dependents = forms.IntegerField(min_value=0, max_value=5, required=False,
                                    label="Number of dependents")
    education = forms.ChoiceField(
        choices=[("Graduate", "Graduate"), ("Not Graduate", "Not graduate")],
        required=False, label="Education")
    residential_assets = forms.IntegerField(min_value=0, required=False,
                                            label="Residential assets value (₹)")
    commercial_assets = forms.IntegerField(min_value=0, required=False,
                                           label="Commercial assets value (₹)")
    luxury_assets = forms.IntegerField(min_value=0, required=False,
                                       label="Luxury assets value (₹)")
    bank_assets = forms.IntegerField(min_value=0, required=False,
                                     label="Bank balance and deposits (₹)")

    def __init__(self, *args, loan_type, **kwargs):
        super().__init__(*args, **kwargs)
        cfg = LOAN_TYPES[loan_type]

        # keep only the fields this loan type needs
        keep = set(cfg["fields"])
        if cfg["uses_ml"]:
            keep |= set(OPTIONAL_FIELDS)
        for name in list(self.fields):
            if name not in keep:
                del self.fields[name]

        if "property_value" in self.fields and cfg.get("asset_label"):
            self.fields["property_value"].label = f"{cfg['asset_label']} (₹)"
        for name in OPTIONAL_FIELDS:
            if name in self.fields:
                self.fields[name].optional = True
        self.order_fields(cfg["fields"])

    def clean(self):
        data = super().clean()
        given = [data.get(f) is not None for f in ASSET_FIELDS]
        if any(given) and not all(given):
            raise forms.ValidationError(
                "For the ML indicator, fill in all four asset values "
                "(enter 0 if you have none), or leave them all blank.")
        return data