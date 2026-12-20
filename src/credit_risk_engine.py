import math


def valid_number(value, minimum=None, maximum=None):
    """Return a finite number, or None if missing or invalid."""
    if isinstance(value, bool):
        return None

    try:
        number = float(value)
    except (TypeError, ValueError, OverflowError):
        return None

    if not math.isfinite(number):
        return None
    if minimum is not None and number < minimum:
        return None
    if maximum is not None and number > maximum:
        return None

    return number


def calculate_affordability(applicant):
    """Calculate FOIR as a percentage, not a decimal."""
    income = valid_number(applicant.get("Monthly_Net_Income"), minimum=0)
    existing = valid_number(applicant.get("Total_Existing_EMI"), minimum=0)
    proposed = valid_number(applicant.get("Proposed_EMI"), minimum=0)

    current_foir = None
    post_loan_foir = None
    remaining_income = None

    if income is not None and income > 0 and existing is not None:
        current_foir = existing / income * 100

        if proposed is not None:
            post_loan_foir = (existing + proposed) / income * 100
            remaining_income = income - existing - proposed

    return {
        "Current_FOIR": current_foir,
        "Post_Loan_FOIR": post_loan_foir,
        "Remaining_Income": remaining_income,
    }


def credit_inputs(applicant):
    """Validate credit inputs without treating missing values as zero."""
    inputs = {
        "CIBIL_Score": valid_number(applicant.get("CIBIL_Score"), 300, 900),
        "Credit_Card_Utilization": valid_number(
            applicant.get("Credit_Card_Utilization"), 0, 100
        ),
    }

    for field in ("DPD_30_Count", "DPD_60_Count", "DPD_90_Count"):
        value = valid_number(applicant.get(field), minimum=0)
        inputs[field] = (
            value if value is not None and value.is_integer() else None
        )

    return inputs


def assess_credit_behaviour(applicant):
    inputs = credit_inputs(applicant)
    cibil = inputs["CIBIL_Score"]
    dpd_30 = inputs["DPD_30_Count"]
    dpd_60 = inputs["DPD_60_Count"]
    dpd_90 = inputs["DPD_90_Count"]
    utilization = inputs["Credit_Card_Utilization"]

    # A known high-concern signal takes priority over missing data.
    if (
        (dpd_90 is not None and dpd_90 > 0)
        or (dpd_60 is not None and dpd_60 >= 2)
        or (cibil is not None and cibil < 550)
    ):
        return "High Concern"

    if cibil is None or any(
        value is None for value in (dpd_30, dpd_60, dpd_90)
    ):
        return "Insufficient Credit Information"

    if dpd_60 == 1 or 550 <= cibil < 650:
        return "Moderate Concern"

    if dpd_30 > 0 or utilization is None:
        return "Review Required"

    if cibil >= 750 and dpd_60 == 0 and dpd_90 == 0 and utilization < 70:
        return "Strong Indicators"

    if cibil >= 650 and dpd_60 == 0 and dpd_90 == 0:
        return "Moderate Indicators"

    return "Review Required"


def assess_repayment_capacity(applicant):
    income = valid_number(applicant.get("Monthly_Net_Income"), minimum=0)
    proposed = valid_number(applicant.get("Proposed_EMI"), minimum=0)
    foir = valid_number(applicant.get("Post_Loan_FOIR"), minimum=0)
    remaining = valid_number(applicant.get("Remaining_Income"))

    if (
        income is None
        or income <= 0
        or proposed is None
        or foir is None
        or remaining is None
    ):
        return "Insufficient Information"

    if foir <= 35 and remaining >= 25000:
        return "Strong Capacity"

    if foir <= 50 and remaining >= 15000:
        return "Moderate Capacity"

    if foir <= 65 and remaining > 0:
        return "Stretched Capacity"

    return "Weak Capacity"


def overall_credit_screening(credit, repayment):
    if credit == "High Concern":
        return "High Risk - Credit Review"

    if repayment == "Weak Capacity":
        return "High Risk - Affordability Review"

    if credit == "Insufficient Credit Information":
        return "Insufficient Credit Information"

    if credit == "Strong Indicators" and repayment == "Strong Capacity":
        return "Low Risk Indicators"

    return "Further Review Required"


def explain_risk_factors(applicant):
    """Explain screening signals and flag information needing review."""
    inputs = credit_inputs(applicant)
    positive = []
    concerns = []
    missing = []

    cibil = inputs["CIBIL_Score"]
    if cibil is None:
        missing.append("CIBIL score is missing or invalid.")
    elif cibil >= 750:
        positive.append("CIBIL score is at least 750.")
    elif cibil < 550:
        concerns.append("CIBIL score is below 550.")
    elif cibil < 650:
        concerns.append("CIBIL score is between 550 and 649.")

    for days in (30, 60, 90):
        count = inputs[f"DPD_{days}_Count"]
        if count is None:
            missing.append(f"DPD {days} count is missing or invalid.")
        elif count > 0:
            concerns.append(f"DPD {days} count: {int(count)}.")

    if all(inputs[f"DPD_{days}_Count"] == 0 for days in (30, 60, 90)):
        positive.append("No reported 30-, 60- or 90-day DPD events.")

    utilization = inputs["Credit_Card_Utilization"]
    if utilization is None:
        missing.append("Card utilisation is missing or outside 0–100%.")
    elif utilization < 70:
        positive.append("Card utilisation is below 70%.")
    else:
        concerns.append("Card utilisation is at least 70%.")

    capacity = applicant["Repayment_Capacity_Assessment"]
    if capacity == "Strong Capacity":
        positive.append("Post-loan FOIR and remaining income meet strong-capacity thresholds.")
    elif capacity == "Moderate Capacity":
        positive.append("Post-loan FOIR and remaining income meet moderate-capacity thresholds.")
    elif capacity == "Stretched Capacity":
        concerns.append("Repayment capacity is stretched under the screening rules.")
    elif capacity == "Weak Capacity":
        concerns.append("Repayment capacity falls below the stretched-capacity thresholds.")
    else:
        missing.append("Repayment capacity could not be calculated from valid inputs.")

    return {
        "Positive_Factors": positive,
        "Risk_Concerns": concerns,
        "Information_Gaps": missing,
    }


def assess_credit_risk(applicant):
    """Return the applicant record with calculated screening results."""
    result = dict(applicant)
    result.update(calculate_affordability(result))

    result["Credit_Behaviour_Assessment"] = assess_credit_behaviour(result)
    result["Repayment_Capacity_Assessment"] = assess_repayment_capacity(result)
    result["Overall_Credit_Screening"] = overall_credit_screening(
        result["Credit_Behaviour_Assessment"],
        result["Repayment_Capacity_Assessment"],
    )
    result.update(explain_risk_factors(result))

    return result