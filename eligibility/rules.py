from .formatting import inr
from .loan_types import LOAN_TYPES

CREDIT_TIP = ("Pay every EMI and card bill on time, keep credit card usage low, "
              "and avoid applying for several loans at once. Scores take a few months to improve.")


def emi(principal, annual_rate_pct, years):
    r = annual_rate_pct / 12 / 100
    n = int(years * 12)
    if r == 0:
        return principal / n
    return principal * r * (1 + r) ** n / ((1 + r) ** n - 1)


def max_principal(emi_cap, annual_rate_pct, years):
    """Largest loan whose EMI stays within emi_cap."""
    r = annual_rate_pct / 12 / 100
    n = int(years * 12)
    if emi_cap <= 0 or n <= 0:
        return 0
    if r == 0:
        return emi_cap * n
    return emi_cap * ((1 + r) ** n - 1) / (r * (1 + r) ** n)


def _check(name, passed, detail, tip_text):
    return {"name": name, "passed": passed, "detail": detail,
            "tip": None if passed else tip_text}


def _result(checks, headline_value, headline_label, notes=None):
    return {"checks": checks, "emi": round(headline_value),
            "headline_value": round(headline_value), "headline_label": headline_label,
            "notes": notes or [], "all_passed": all(c["passed"] for c in checks)}


# ---------------- home, personal, vehicle ----------------
def check_emi_loan(loan_type, a):
    cfg = LOAN_TYPES[loan_type]
    emp = a["employment"]
    rate = cfg["indicative_rate"]
    monthly_income = a["income_annum"] / 12
    new_emi = emi(a["loan_amount"], rate, a["tenure_years"])
    foir = (new_emi + a["existing_emi"]) / monthly_income
    age_at_end = a["age"] + a["tenure_years"]

    longest = int(min(cfg["max_tenure_years"][emp],
                      cfg["max_age_at_maturity"][emp] - a["age"]))
    emi_room = cfg["max_foir"] * monthly_income - a["existing_emi"]
    affordable = int(max_principal(emi_room, rate, a["tenure_years"]) // 1000 * 1000)

    p_cibil = a["cibil"] >= cfg["min_cibil"]
    p_income = monthly_income >= cfg["min_monthly_income"]
    p_age = a["age"] >= cfg["min_age"][emp]
    p_end = age_at_end <= cfg["max_age_at_maturity"][emp]
    p_tenure = a["tenure_years"] <= cfg["max_tenure_years"][emp]
    p_foir = foir <= cfg["max_foir"]

    if longest >= 1:
        tenure_tip = f"Choose a tenure of {longest} years or less."
        end_tip = f"Choose a tenure of {longest} years or less, or add a younger co-applicant."
    else:
        tenure_tip = end_tip = ("At your age lenders are unlikely to offer this loan. "
                                "A younger co-applicant may help.")

    if emi_room <= 0:
        foir_tip = ("Your existing EMIs already use up the share of income lenders allow. "
                    "Close or reduce existing loans first, or add a co-applicant's income.")
    else:
        foir_tip = (f"Reduce the loan amount to about {inr(affordable)} or less at this tenure, "
                    "clear some existing EMIs, or add a co-applicant's income.")

    checks = [
        _check("CIBIL score", p_cibil,
               f"{a['cibil']} (minimum {cfg['min_cibil']}, strong {cfg['strong_cibil']}+)",
               CREDIT_TIP),
        _check("Minimum income", p_income,
               f"{inr(monthly_income)}/month (minimum {inr(cfg['min_monthly_income'])})",
               "Add a co-applicant with a steady income, or apply once your income reaches the minimum."),
        _check("Age at application", p_age,
               f"{a['age']} (minimum {cfg['min_age'][emp]})",
               "Apply with an eligible co-applicant, or wait until you reach the minimum age."),
        _check("Age at loan end", p_end,
               f"{age_at_end} (maximum {cfg['max_age_at_maturity'][emp]})",
               end_tip),
        _check("Tenure", p_tenure,
               f"{a['tenure_years']} years (maximum {cfg['max_tenure_years'][emp]})",
               tenure_tip),
        _check("EMI burden (FOIR)", p_foir,
               f"{foir:.0%} of income (limit {cfg['max_foir']:.0%})",
               foir_tip),
    ]

    if cfg["max_ltv"] is not None:
        phrase = cfg["asset_phrase"]
        ltv = a["loan_amount"] / a["property_value"]
        max_loan = int(cfg["max_ltv"] * a["property_value"] // 1000 * 1000)
        p_ltv = ltv <= cfg["max_ltv"]
        checks.append(_check(
            "Loan-to-value", p_ltv,
            f"{ltv:.0%} of {phrase} (limit {cfg['max_ltv']:.0%})",
            f"Lenders fund up to {cfg['max_ltv']:.0%} of the {phrase}. "
            f"Reduce the loan to about {inr(max_loan)} or pay a larger down payment."))

    return _result(checks, new_emi, f"Estimated EMI at an indicative {rate:g}% rate")


# ---------------- gold ----------------
def check_gold(loan_type, a):
    cfg = LOAN_TYPES[loan_type]
    rate = cfg["indicative_rate"]
    tiers = cfg["ltv_tiers"]
    loan = a["loan_amount"]
    value = a["gold_value"]
    months = a["tenure_months"]

    cap = next(c for limit, c in tiers if limit is None or loan <= limit)
    ltv = loan / value

    # largest loan this much gold can support, across the tiers
    best = 0
    lower = 0
    for limit, c in tiers:
        top = value * c
        if limit is not None:
            top = min(top, limit)
        if top > lower:
            best = max(best, top)
        if limit is not None:
            lower = limit
    best = int(best // 1000 * 1000)

    p_age = a["age"] >= cfg["min_age"]
    p_ltv = ltv <= cap
    p_months = months <= cfg["max_bullet_months"]

    checks = [
        _check("Age at application", p_age,
               f"{a['age']} (minimum {cfg['min_age']})",
               "You must be an adult to pledge gold. An eligible family member can apply instead."),
        _check("Loan-to-value", p_ltv,
               f"{ltv:.0%} of gold value (limit {cap:.0%} for a loan this size)",
               f"With this much gold you could borrow about {inr(best)}. "
               "Reduce the loan or pledge more gold."),
        _check("Repayment period", p_months,
               f"{months} months (maximum {cfg['max_bullet_months']} for lump-sum repayment)",
               f"RBI caps lump-sum gold loans at {cfg['max_bullet_months']} months. "
               "Choose a shorter period, or ask the lender about EMI-style repayment."),
    ]

    notes = ["For smaller gold loans, income proof and CIBIL score are generally not the main requirement."]
    if loan > tiers[0][0]:
        notes.append(f"Lenders must assess your credit history for gold loans above {inr(tiers[0][0])}, "
                     "so your credit record can matter here.")
    notes.append("Lenders value gold at 22-karat purity using a benchmark rate, "
                 "so your loan is based on their valuation, not the jeweller's price.")

    monthly_interest = loan * rate / 100 / 12
    return _result(checks, monthly_interest,
                   f"Estimated interest per month at an indicative {rate:g}% rate", notes)


# ---------------- education ----------------
def check_education(loan_type, a):
    cfg = LOAN_TYPES[loan_type]
    rate = cfg["indicative_rate"]
    loan = a["loan_amount"]
    years = a["repayment_years"]

    moratorium = a["course_years"] + cfg["moratorium_extra_years"]
    # interest builds up during course + moratorium (simple interest, full loan paid out at the start)
    growth = 1 + rate / 100 * moratorium
    new_emi = emi(loan * growth, rate, years)

    coapp_monthly = a["coapp_income_annum"] / 12
    foir = (new_emi + a["coapp_existing_emi"]) / coapp_monthly
    room = cfg["max_foir"] * coapp_monthly - a["coapp_existing_emi"]
    affordable = int(max_principal(room, rate, years) / growth // 1000 * 1000)

    limit = cfg["collateral_free_limit"]
    needs_collateral = loan > limit
    collateral_ok = (not needs_collateral) or a["collateral_value"] >= loan

    p_cibil = a["coapp_cibil"] >= cfg["min_coapp_cibil"]
    p_foir = foir <= cfg["max_foir"]
    p_years = years <= cfg["max_repayment_years"]

    if room <= 0:
        foir_tip = ("The co-applicant's existing EMIs already use up the share of income lenders allow. "
                    "Add another earning co-applicant or reduce their existing loans first.")
    else:
        foir_tip = (f"Reduce the loan to about {inr(affordable)}, extend repayment "
                    f"(up to {cfg['max_repayment_years']} years), or add another earning co-applicant.")

    if needs_collateral:
        collateral_detail = (f"Loans above {inr(limit)} usually need collateral. "
                             f"You offered {inr(a['collateral_value'])}.")
    else:
        collateral_detail = f"Usually not required up to {inr(limit)}."

    checks = [
        _check("Co-applicant's CIBIL score", p_cibil,
               f"{a['coapp_cibil']} (minimum {cfg['min_coapp_cibil']})",
               CREDIT_TIP),
        _check("Co-applicant's EMI burden (FOIR)", p_foir,
               f"{foir:.0%} of the co-applicant's income (limit {cfg['max_foir']:.0%})",
               foir_tip),
        _check("Repayment period", p_years,
               f"{years} years after the moratorium (maximum {cfg['max_repayment_years']})",
               f"Choose a repayment period of {cfg['max_repayment_years']} years or less."),
        _check("Collateral", collateral_ok,
               collateral_detail,
               "Offer collateral of suitable value (this tool looks for at least the loan amount), "
               f"or reduce the loan to {inr(limit)} for a collateral-free loan. "
               "Some public sector banks lend collateral-free beyond that, case by case."),
    ]

    notes = [
        f"EMI starts after a moratorium of about {moratorium:g} years (course plus "
        f"{cfg['moratorium_extra_years']} year). The figure includes interest that builds up meanwhile "
        "and assumes the full loan is paid out at the start, so the real EMI may be lower.",
        "Lenders mainly assess the co-applicant, usually a parent or guardian, "
        "so their income and credit record matter most.",
        "Government schemes such as the Credit Guarantee Fund (CGFSEL) and PM-Vidyalaxmi "
        "offer collateral-free loans to eligible students. Ask your bank.",
    ]
    return _result(checks, new_emi,
                   f"Estimated EMI after the moratorium at an indicative {rate:g}% rate", notes)


# ---------------- business / MSME ----------------
def _mudra_note(amount, tiers):
    for limit, label in tiers:
        if amount <= limit:
            return f"A loan this size falls in the Mudra {label} category, which is collateral-free."
    return (f"This is above the Mudra limit of {inr(tiers[-1][0])}. Look at unsecured bank or NBFC "
            "business loans, or a collateral-free loan backed by the CGTMSE guarantee scheme.")


def check_business(loan_type, a):
    cfg = LOAN_TYPES[loan_type]
    rate = cfg["indicative_rate"]
    loan = a["loan_amount"]
    shishu_limit = cfg["mudra_tiers"][0][0]

    new_emi = emi(loan, rate, a["tenure_years"])
    monthly_profit = a["annual_profit"] / 12
    foir = (new_emi + a["existing_emi"]) / monthly_profit
    age_at_end = a["age"] + a["tenure_years"]

    room = cfg["max_foir"] * monthly_profit - a["existing_emi"]
    affordable = int(max_principal(room, rate, a["tenure_years"]) // 1000 * 1000)
    longest = int(min(cfg["max_tenure_years"], cfg["max_age_at_maturity"] - a["age"]))

    max_age_end = cfg["max_age_at_maturity"]
    max_tenure = cfg["max_tenure_years"]

    p_age = a["age"] >= cfg["min_age"]
    p_end = age_at_end <= max_age_end
    p_cibil = a["cibil"] >= cfg["min_cibil"]
    p_vintage = (a["business_vintage"] >= cfg["min_vintage_years"]) or (loan <= shishu_limit)
    p_turnover = a["annual_turnover"] >= cfg["min_turnover"]
    p_profit = a["annual_profit"] >= cfg["min_profit"]
    p_tenure = a["tenure_years"] <= max_tenure
    p_foir = foir <= cfg["max_foir"]

    if room <= 0:
        foir_tip = ("Existing EMIs already use up the share of business income lenders allow. "
                    "Reduce existing loans first or grow your profit.")
    else:
        foir_tip = (f"Reduce the loan to about {inr(affordable)} at this tenure, extend the tenure "
                    "(within the limit), or wait until your profit grows.")

    if longest >= 1:
        tenure_tip = f"Choose a tenure of {longest} years or less."
    else:
        tenure_tip = "At your age lenders are unlikely to offer this loan. A younger co-applicant may help."

    checks = [
        _check("Age at application", p_age,
               f"{a['age']} (minimum {cfg['min_age']})",
               "Apply with an eligible co-applicant, or wait until you reach the minimum age."),
        _check("Age at loan end", p_end,
               f"{age_at_end} (maximum {max_age_end})",
               tenure_tip),
        _check("CIBIL score", p_cibil,
               f"{a['cibil']} (minimum {cfg['min_cibil']}, strong {cfg['strong_cibil']}+)",
               CREDIT_TIP),
        _check("Business track record", p_vintage,
               f"{a['business_vintage']:g} years (usually {cfg['min_vintage_years']}+ years; "
               f"new units can borrow up to {inr(shishu_limit)} under Mudra Shishu)",
               f"Wait until the business is {cfg['min_vintage_years']} years old, or borrow within "
               f"the Mudra Shishu limit of {inr(shishu_limit)}."),
        _check("Annual turnover", p_turnover,
               f"{inr(a['annual_turnover'])} (minimum {inr(cfg['min_turnover'])})",
               "Lenders want a minimum turnover. Build up sales, or consider a smaller Mudra loan."),
        _check("Annual business profit", p_profit,
               f"{inr(a['annual_profit'])} (minimum {inr(cfg['min_profit'])})",
               "Lenders want a minimum business income. Improve margins or apply once profit grows."),
        _check("Tenure", p_tenure,
               f"{a['tenure_years']} years (maximum {max_tenure})",
               tenure_tip),
        _check("EMI burden (on business profit)", p_foir,
               f"{foir:.0%} of monthly business profit (limit {cfg['max_foir']:.0%})",
               foir_tip),
    ]

    notes = [
        _mudra_note(loan, cfg["mudra_tiers"]),
        "Eligible micro and small enterprises may also get collateral-free credit "
        "under the CGTMSE guarantee scheme, subject to the lender.",
    ]
    return _result(checks, new_emi, f"Estimated EMI at an indicative {rate:g}% rate", notes)


CHECKERS = {
    "emi": check_emi_loan,
    "gold": check_gold,
    "education": check_education,
    "business": check_business,
}


def check(loan_type, a):
    return CHECKERS[LOAN_TYPES[loan_type]["kind"]](loan_type, a)