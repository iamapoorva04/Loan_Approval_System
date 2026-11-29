from .loan_types import LOAN_TYPES
from .rules import check
from .services import predict_probability, out_of_range_fields

ASSET_KEYS = ("residential_assets", "commercial_assets", "luxury_assets", "bank_assets")

FRIENDLY = {
    "no_of_dependents": "number of dependents",
    "income_annum": "annual income",
    "loan_amount": "loan amount",
    "loan_term": "loan tenure",
    "cibil_score": "CIBIL score",
    "residential_assets_value": "residential assets",
    "commercial_assets_value": "commercial assets",
    "luxury_assets_value": "luxury assets",
    "bank_asset_value": "bank balance",
}


def ml_label(p):
    if p >= 0.8:
        return "Likely"
    if p <= 0.3:
        return "Unlikely"
    return "Uncertain"


def assess(loan_type, a):
    cfg = LOAN_TYPES[loan_type]
    rules = check(loan_type, a)
    failed = [c for c in rules["checks"] if not c["passed"]]
    verdict = "Not eligible as entered" if failed else "Meets the basic criteria"

    # the ML model only applies to loans that use it, and only when ALL four asset values were given
    ml = {"ml_probability": None, "ml_label": None,
          "out_of_range": [], "out_of_range_labels": []}
    if cfg["uses_ml"] and all(k in a for k in ASSET_KEYS):
        model_input = {
            "no_of_dependents": a.get("dependents", 0),
            "education": a.get("education", "Graduate"),
            "self_employed": "Yes" if a["employment"] == "self_employed" else "No",
            "income_annum": a["income_annum"],
            "loan_amount": a["loan_amount"],
            "loan_term": a["tenure_years"],
            "cibil_score": a["cibil"],
            "residential_assets_value": a["residential_assets"],
            "commercial_assets_value": a["commercial_assets"],
            # the training data has no value below this, so we treat lower as this
            "luxury_assets_value": max(a["luxury_assets"], 300000),
            "bank_asset_value": a["bank_assets"],
        }
        p = predict_probability(model_input)
        flagged = out_of_range_fields(model_input)
        ml = {"ml_probability": round(p, 3), "ml_label": ml_label(p),
              "out_of_range": flagged,
              "out_of_range_labels": [FRIENDLY.get(f, f) for f in flagged]}

    return {"verdict": verdict, "rules": rules, "failed_checks": failed, **ml}