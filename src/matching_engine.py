import pandas as pd
import numpy as np

from pathlib import Path


# -----------------------------------------
# PROJECT PATHS
# -----------------------------------------

BASE_DIR = Path(__file__).resolve().parent.parent

LENDER_FILE = (
    BASE_DIR
    / "lender_research"
    / "Doctor_CA_Credit_Risk_Lender_Matching_System_V2.xlsx"
)


# -----------------------------------------
# LOAD LENDER CRITERIA
# -----------------------------------------

def load_lender_criteria():

    lender_criteria = pd.read_excel(
        LENDER_FILE,
        sheet_name="LENDER CRITERIA MASTER",
        header=2
    )

    # Correct the column headers
    lender_criteria.columns = lender_criteria.iloc[0]

    # Remove the old header row
    lender_criteria = (
        lender_criteria.iloc[1:]
        .reset_index(drop=True)
    )

    return lender_criteria


# -----------------------------------------
# ASSESS PRODUCT FIT
# -----------------------------------------

def assess_product_fit(row):

    status = row["Product_Fit_Status"]

    if pd.isna(status):
        return "Insufficient Information"

    status = str(status).strip().lower()

    if status == "confirmed":
        return "Applicable"

    elif status == "not applicable":
        return "Not Applicable"

    elif status == "not verified":
        return "Not Verified"

    else:
        return "Needs Review"
    

# -----------------------------------------
# ASSESS AGE ELIGIBILITY
# -----------------------------------------

def assess_age_eligibility(row):

    age = row["Age"]
    tenure = row["Requested_Tenure_Months"]

    min_age = row["Min_Age"]
    max_age = row["Max_Age"]
    condition = row["Age_Condition"]

    if pd.isna(age):
        return "Insufficient Information"

    if pd.isna(min_age) and pd.isna(max_age):
        return "Insufficient Information"

    if pd.notna(min_age) and age < min_age:
        return "Not Eligible"

    if pd.isna(max_age):
        return "Eligible"

    if condition == "Maximum age at application":
        if age > max_age:
            return "Not Eligible"
        return "Eligible"

    if condition in [
        "Maximum age at loan maturity",
        "Maximum age at last EMI"
    ]:
        if pd.isna(tenure):
            return "Insufficient Information"

        estimated_maturity_age = age + np.ceil(tenure / 12)

        if estimated_maturity_age > max_age:
            return "Not Eligible"

        return "Eligible"

    return "Needs Confirmation"


# -----------------------------------------
# ASSESS CIBIL ELIGIBILITY
# -----------------------------------------

def assess_cibil_eligibility(row):

    cibil = row["CIBIL_Score"]
    min_cibil = row["Min_CIBIL"]
    preferred_cibil = row["Preferred_CIBIL"]

    if pd.isna(cibil):
        return "Insufficient Information"

    # A mandatory minimum takes priority.
    if pd.notna(min_cibil) and cibil < min_cibil:
        return "Below Minimum"

    if pd.notna(preferred_cibil):
        if cibil >= preferred_cibil:
            return "Preferred Benchmark Met"

        if pd.isna(min_cibil):
            return "Preferred Benchmark Not Met"

    if pd.notna(min_cibil):
        return "Meets Minimum"

    return "Insufficient Information"


# -----------------------------------------
# ASSESS EXPERIENCE
# -----------------------------------------

def assess_experience(row):

    experience = row["Experience_Years"]
    min_experience = row["Min_Experience_Years"]

    if pd.isna(min_experience):
        return "Insufficient Information"

    # General experience does not establish full-time CA practice.
    if (
        row["Lender_Name"] == "Aditya Birla Finance"
        and row["Profession"] == "CA"
    ):
        return "Needs Confirmation"

    if pd.isna(experience):
        return "Insufficient Information"

    if experience < min_experience:
        return "Below Minimum"

    return "Meets Minimum"


# -----------------------------------------
# ASSESS LOAN AMOUNT
# -----------------------------------------

def assess_loan_amount(row):

    loan_amount = row["Requested_Loan_Amount"]

    min_amount = row["Min_Loan_Amount_INR"]
    max_amount = row["Max_Loan_Amount_INR"]

    # Missing applicant loan amount
    if pd.isna(loan_amount):
        return "Insufficient Information"

    # No published loan amount limits
    if pd.isna(min_amount) and pd.isna(max_amount):
        return "Insufficient Information"

    # Below minimum loan amount
    if pd.notna(min_amount) and loan_amount < min_amount:
        return "Below Minimum"

    # Above maximum loan amount
    if pd.notna(max_amount) and loan_amount > max_amount:
        return "Above Maximum"

    # Both limits are available
    if pd.notna(min_amount) and pd.notna(max_amount):
        return "Within Range"

    # Only maximum limit is available
    if pd.notna(max_amount):
        return "Within Known Maximum - Minimum Unknown"

    # Only minimum limit is available
    if pd.notna(min_amount):
        return "Within Known Minimum - Maximum Unknown"
    

# -----------------------------------------
# ASSESS LOAN TENURE
# -----------------------------------------

def assess_loan_tenure(row):

    tenure = row["Requested_Tenure_Months"]

    min_tenure = row["Min_Tenure_Months"]
    max_tenure = row["Max_Tenure_Months"]

    # Missing applicant tenure
    if pd.isna(tenure):
        return "Insufficient Information"

    # No published tenure limits
    if pd.isna(min_tenure) and pd.isna(max_tenure):
        return "Insufficient Information"

    # Below minimum tenure
    if pd.notna(min_tenure) and tenure < min_tenure:
        return "Below Minimum"

    # Above maximum tenure
    if pd.notna(max_tenure) and tenure > max_tenure:
        return "Above Maximum"

    # Both limits are available
    if pd.notna(min_tenure) and pd.notna(max_tenure):
        return "Within Range"

    # Only maximum tenure is available
    if pd.notna(max_tenure):
        return "Within Known Maximum - Minimum Unknown"

    # Only minimum tenure is available
    if pd.notna(min_tenure):
        return "Within Known Minimum - Maximum Unknown"

# -----------------------------------------
# OVERALL LENDER MATCHING
# -----------------------------------------

def overall_lender_matching(row):
    product = row["Product_Fit_Assessment"]
    verification = row["Verification_Status"]
    age = row["Age_Eligibility_Assessment"]
    cibil = row["CIBIL_Eligibility_Assessment"]
    experience = row["Experience_Assessment"]
    loan_amount = row["Loan_Amount_Assessment"]
    tenure = row["Loan_Tenure_Assessment"]

    if product == "Not Applicable":
        return "Excluded - Product Not Applicable"

    if product == "Not Verified":
        return "Excluded - Product Not Verified"

    failures = [
        age == "Not Eligible",
        cibil == "Below Minimum",
        experience == "Below Minimum",
        loan_amount in ["Below Minimum", "Above Maximum"],
        tenure in ["Below Minimum", "Above Maximum"],
    ]

    if any(failures):
        return "Not a Match - Criteria Not Met"

    if product != "Applicable":
        return "Potential Match - Verification Required"

    all_passed = (
        age == "Eligible"
        and cibil in ["Meets Minimum", "Preferred Benchmark Met"]
        and experience == "Meets Minimum"
        and loan_amount == "Within Range"
        and tenure == "Within Range"
    )

    if all_passed:
        if verification != "Verified":
            return "Potential Match - Verification Required"
        return "Potential Match"

    return "Potential Match - Verification Required"


def assess_applicant(applicant):
    """
    Assess one applicant against all lender products
    available for their profession.
    """

    lender_criteria = load_lender_criteria()

    applicant_df = pd.DataFrame([applicant])

    profession = applicant["Profession"]

    lender_criteria = lender_criteria[
        lender_criteria["Profession"] == profession
    ].copy()

    # Keep the applicant's Profession column only
    lender_criteria = lender_criteria.drop(columns=["Profession"])

    # Compare the applicant with every relevant lender
    applicant_df["_key"] = 1
    lender_criteria["_key"] = 1

    results = applicant_df.merge(
        lender_criteria,
        on="_key"
    )

    results = results.drop(columns=["_key"])

    results["Product_Fit_Assessment"] = results.apply(
        assess_product_fit, axis=1
    )

    results["Age_Eligibility_Assessment"] = results.apply(
        assess_age_eligibility, axis=1
    )

    results["CIBIL_Eligibility_Assessment"] = results.apply(
        assess_cibil_eligibility, axis=1
    )

    results["Experience_Assessment"] = results.apply(
        assess_experience, axis=1
    )

    results["Loan_Amount_Assessment"] = results.apply(
        assess_loan_amount, axis=1
    )

    results["Loan_Tenure_Assessment"] = results.apply(
        assess_loan_tenure, axis=1
    )

    results["Overall_Lender_Matching"] = results.apply(
        overall_lender_matching, axis=1
    )

    return results


