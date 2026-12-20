"""
Data Preprocessing and Feature Engineering Module

Project:
Credit Risk Analysis and Lender Matching System
for Doctors and Chartered Accountants in India

Purpose:
1. Validate applicant data.
2. Handle missing values appropriately.
3. Standardise numerical and categorical fields.
4. Create credit-risk indicators.
5. Calculate financial verification metrics.
6. Preserve original applicant information and labels.

Important:
Missing CIBIL scores and credit-card utilisation values
are preserved. They are not automatically replaced with zero.
"""

import numpy as np
import pandas as pd


# ---------------------------------------------------------
# 1. REQUIRED COLUMNS
# ---------------------------------------------------------

REQUIRED_COLUMNS = [
    "Applicant_ID",
    "Profession",
    "Age",
    "Experience_Years",
    "Annual_Income",
    "Monthly_Net_Income",
    "CIBIL_Score",
    "Active_Loan_Count",
    "Total_Loan_Outstanding",
    "Total_Existing_EMI",
    "Credit_Card_Utilization",
    "Recent_Credit_Enquiries",
    "DPD_30_Count",
    "DPD_60_Count",
    "DPD_90_Count",
    "Requested_Loan_Amount",
    "Requested_Tenure_Months",
    "Proposed_EMI",
    "Current_FOIR",
    "Post_Loan_FOIR",
    "Remaining_Income",
]


# ---------------------------------------------------------
# 2. NUMERICAL COLUMNS
# ---------------------------------------------------------

NUMERIC_COLUMNS = [
    "Age",
    "Experience_Years",
    "Business_Vintage_Years",
    "Annual_Income",
    "Monthly_Net_Income",
    "CIBIL_Score",
    "Active_Loan_Count",
    "Total_Loan_Outstanding",
    "Total_Existing_EMI",
    "Credit_Card_Utilization",
    "Recent_Credit_Enquiries",
    "DPD_30_Count",
    "DPD_60_Count",
    "DPD_90_Count",
    "Requested_Loan_Amount",
    "Requested_Tenure_Months",
    "Proposed_EMI",
    "Current_FOIR",
    "Post_Loan_FOIR",
    "Remaining_Income",
]


# ---------------------------------------------------------
# 3. DATA VALIDATION
# ---------------------------------------------------------

def validate_applicant_data(df):
    """
    Validate the structure and basic data quality.

    Returns:
        validation_report: Dictionary containing validation results.
    """

    if not isinstance(df, pd.DataFrame):
        raise TypeError("Input must be a pandas DataFrame.")

    missing_columns = [
        column
        for column in REQUIRED_COLUMNS
        if column not in df.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Required columns are missing: {missing_columns}"
        )

    report = {}

    report["Total_Records"] = len(df)

    report["Total_Columns"] = len(df.columns)

    report["Duplicate_Applicant_IDs"] = int(
        df["Applicant_ID"].duplicated().sum()
    )

    report["Missing_Values"] = (
        df.isnull()
        .sum()
        .to_dict()
    )

    report["Missing_Applicant_IDs"] = int(
        df["Applicant_ID"].isnull().sum()
    )

    return report


# ---------------------------------------------------------
# 4. NUMERICAL DATA STANDARDISATION
# ---------------------------------------------------------

def standardise_numerical_columns(df):
    """
    Convert numerical columns to numeric data types.

    Invalid text values are converted to NaN.
    Existing missing values are preserved.
    """

    df = df.copy()

    conversion_errors = {}

    for column in NUMERIC_COLUMNS:

        if column not in df.columns:
            continue

        original = df[column]

        converted = pd.to_numeric(
            original,
            errors="coerce"
        )

        invalid_count = int(
            (original.notna() & converted.isna()).sum()
        )

        conversion_errors[column] = invalid_count

        df[column] = converted

    return df, conversion_errors


# ---------------------------------------------------------
# 5. CATEGORICAL DATA STANDARDISATION
# ---------------------------------------------------------

def standardise_categorical_columns(df):
    """
    Remove unnecessary whitespace from categorical values.

    Missing categorical values are preserved.
    """

    df = df.copy()

    categorical_columns = df.select_dtypes(
        include=["object", "string"]
    ).columns

    for column in categorical_columns:

        df[column] = (
            df[column]
            .astype("string")
            .str.strip()
        )

        df[column] = df[column].replace(
            "",
            pd.NA
        )

    return df


# ---------------------------------------------------------
# 6. RANGE VALIDATION
# ---------------------------------------------------------

def create_validation_flags(df):
    """
    Create indicators for potentially invalid values.

    Original values are not silently replaced.
    """

    df = df.copy()

    # CIBIL score validation

    if "CIBIL_Score" in df.columns:

        df["Invalid_CIBIL_Score"] = (
            df["CIBIL_Score"].notna()
            & ~df["CIBIL_Score"].between(300, 900)
        )

    # Credit card utilisation validation

    if "Credit_Card_Utilization" in df.columns:

        df["Invalid_Card_Utilization"] = (
            df["Credit_Card_Utilization"].notna()
            & ~df["Credit_Card_Utilization"].between(0, 100)
        )

    # Age validation

    if "Age" in df.columns:

        df["Invalid_Age"] = (
            df["Age"].notna()
            & ~df["Age"].between(18, 100)
        )

    # Financial values should not be negative

    non_negative_columns = [
        "Annual_Income",
        "Monthly_Net_Income",
        "Experience_Years",
        "Active_Loan_Count",
        "Total_Loan_Outstanding",
        "Total_Existing_EMI",
        "Recent_Credit_Enquiries",
        "DPD_30_Count",
        "DPD_60_Count",
        "DPD_90_Count",
        "Requested_Loan_Amount",
        "Requested_Tenure_Months",
        "Proposed_EMI",
    ]

    for column in non_negative_columns:

        if column in df.columns:

            flag_name = f"Invalid_{column}"

            df[flag_name] = (
                df[column].notna()
                & (df[column] < 0)
            )

    return df


# ---------------------------------------------------------
# 7. CREDIT PROFILE FEATURE ENGINEERING
# ---------------------------------------------------------


def create_credit_features(df):
    """
    Create additional credit behaviour indicators.

    Missing DPD information is treated as unknown,
    not as evidence of a clean repayment history.

    In the existing synthetic dataset, missing card
    utilisation represents no credit card.
    """

    df = df.copy()

    # -------------------------------------------------
    # CIBIL INFORMATION AVAILABILITY
    # -------------------------------------------------

    df["CIBIL_Available"] = (
        df["CIBIL_Score"].notna()
    )

    # -------------------------------------------------
    # CREDIT CARD INFORMATION
    # -------------------------------------------------

    # Dataset assumption:
    # Missing utilisation means no credit card.

    df["Credit_Card_Available"] = (
        df["Credit_Card_Utilization"].notna()
    )

    # -------------------------------------------------
    # EXISTING LOAN INDICATOR
    # -------------------------------------------------

    df["Has_Existing_Loans"] = (
        df["Active_Loan_Count"] > 0
    ).where(
        df["Active_Loan_Count"].notna(),
        pd.NA
    ).astype("boolean")

    # -------------------------------------------------
    # DPD INFORMATION AVAILABILITY
    # -------------------------------------------------

    dpd_columns = [
        "DPD_30_Count",
        "DPD_60_Count",
        "DPD_90_Count",
    ]

    df["DPD_Information_Available"] = (
        df[dpd_columns].notna().all(axis=1)
    )

    # -------------------------------------------------
    # ANY REPAYMENT DELAY
    # -------------------------------------------------

    has_dpd = (
        df[dpd_columns].gt(0).any(axis=1)
    )

    df["Has_DPD_History"] = (
        has_dpd.where(
            df["DPD_Information_Available"],
            pd.NA
        )
        .astype("boolean")
    )

    # -------------------------------------------------
    # SEVERE REPAYMENT DELAY
    # -------------------------------------------------

    severe_dpd = (
        df[
            [
                "DPD_60_Count",
                "DPD_90_Count",
            ]
        ]
        .gt(0)
        .any(axis=1)
    )

    df["Has_Severe_DPD"] = (
        severe_dpd.where(
            df["DPD_Information_Available"],
            pd.NA
        )
        .astype("boolean")
    )

    # -------------------------------------------------
    # HIGH CREDIT CARD UTILISATION
    # -------------------------------------------------

    df["High_Card_Utilization"] = (
        df["Credit_Card_Utilization"] > 70
    ).astype("boolean")

    # -------------------------------------------------
    # HIGH RECENT CREDIT ENQUIRIES
    # -------------------------------------------------

    df["High_Credit_Enquiries"] = (
        df["Recent_Credit_Enquiries"] >= 5
    ).astype("boolean")

    return df



# ---------------------------------------------------------
# 8. FINANCIAL FEATURE ENGINEERING
# ---------------------------------------------------------

def create_financial_features(df):
    """
    Calculate independent financial verification metrics.

    Existing financial columns are preserved.
    Newly calculated metrics use separate column names.
    """

    df = df.copy()

    income = df["Monthly_Net_Income"]

    existing_emi = df["Total_Existing_EMI"]

    proposed_emi = df["Proposed_EMI"]

    # Current FOIR

    df["Calculated_Current_FOIR"] = np.where(
        income > 0,
        (existing_emi / income) * 100,
        np.nan
    )

    # Post-loan FOIR

    df["Calculated_Post_Loan_FOIR"] = np.where(
        income > 0,
        (
            (existing_emi + proposed_emi)
            / income
        ) * 100,
        np.nan
    )

    # Remaining monthly income

    df["Calculated_Remaining_Income"] = (
        income
        - existing_emi
        - proposed_emi
    )

    # Financial warning indicators

    df["Negative_Remaining_Income"] = (
        df["Calculated_Remaining_Income"] < 0
    )

    df["Post_Loan_FOIR_Above_100"] = (
        df["Calculated_Post_Loan_FOIR"] > 100
    )

    df["Post_Loan_FOIR_Above_50"] = (
        df["Calculated_Post_Loan_FOIR"] > 50
    )

    # Check for zero or negative income

    df["Income_Unavailable_Or_Invalid"] = (
        income.isna() | (income <= 0)
    )

    return df


# ---------------------------------------------------------
# 9. FINANCIAL CALCULATION VERIFICATION
# ---------------------------------------------------------

def verify_financial_calculations(df, tolerance=0.1):
    """
    Compare existing financial calculations against
    independently calculated values.
    """

    df = df.copy()

    comparisons = {
        "Current_FOIR": "Calculated_Current_FOIR",
        "Post_Loan_FOIR": "Calculated_Post_Loan_FOIR",
        "Remaining_Income": "Calculated_Remaining_Income",
    }

    for original, calculated in comparisons.items():

        if original not in df.columns:
            continue

        difference = (
            df[original] - df[calculated]
        ).abs()

        df[f"{original}_Mismatch"] = (
            difference > tolerance
        ).fillna(False)

    return df


# ---------------------------------------------------------
# 10. COMPLETE PREPROCESSING PIPELINE
# ---------------------------------------------------------

def preprocess_applicant_data(df):
    """
    Execute the complete applicant preprocessing pipeline.

    Returns:
        processed_df:
            Cleaned and feature-engineered DataFrame.

        preprocessing_report:
            Summary of validation and preprocessing results.
    """

    # Step 1: Validate input structure

    validation_report = validate_applicant_data(df)

    # Step 2: Work on a copy

    processed_df = df.copy()

    # Step 3: Standardise numerical columns

    processed_df, conversion_errors = (
        standardise_numerical_columns(
            processed_df
        )
    )

    # Step 4: Standardise categorical columns

    processed_df = standardise_categorical_columns(
        processed_df
    )

    # Step 5: Create validation flags

    processed_df = create_validation_flags(
        processed_df
    )

    # Step 6: Create credit features

    processed_df = create_credit_features(
        processed_df
    )

    # Step 7: Create financial features

    processed_df = create_financial_features(
        processed_df
    )

    # Step 8: Verify financial calculations

    processed_df = verify_financial_calculations(
        processed_df
    )

    # Step 9: Prepare final report

    preprocessing_report = {
        "Validation": validation_report,

        "Numerical_Conversion_Errors": conversion_errors,

        "Original_Record_Count": len(df),

        "Processed_Record_Count": len(processed_df),

        "Original_Column_Count": len(df.columns),

        "Processed_Column_Count": len(processed_df.columns),

        "Records_Removed": (
            len(df) - len(processed_df)
        ),

        "Missing_CIBIL_Scores": int(
            processed_df["CIBIL_Score"].isna().sum()
        ),

        "Missing_Card_Utilization": int(
            processed_df[
                "Credit_Card_Utilization"
            ].isna().sum()
        ),

        "Negative_Remaining_Income_Count": int(
            processed_df[
                "Negative_Remaining_Income"
            ].sum()
        ),

        "Post_Loan_FOIR_Above_100_Count": int(
            processed_df[
                "Post_Loan_FOIR_Above_100"
            ].sum()
        ),
    }

    return processed_df, preprocessing_report