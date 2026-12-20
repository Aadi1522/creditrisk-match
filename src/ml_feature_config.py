# src/ml_feature_config.py

# Both targets and Applicant_ID are excluded from both experiments.
# Only explicitly listed features may be used for training.

CREDIT_PROFILE_FEATURES = [
    "Profession",
    "Age",
    "State",
    "City",
    "Qualification",
    "Registration_Status",
    "Experience_Years",
    "Practice_Type",
    "Business_Vintage_Years",
    "Income_Source",
    "Income_Stability",
    "Active_Loan_Count",
    "Total_Loan_Outstanding",
    "Recent_Credit_Enquiries",
    "DPD_30_Count",
]

REPAYMENT_CAPACITY_FEATURES = [
    "Profession",
    "Age",
    "State",
    "City",
    "Qualification",
    "Registration_Status",
    "Experience_Years",
    "Practice_Type",
    "Business_Vintage_Years",
    "Income_Source",
    "Income_Stability",
    "Active_Loan_Count",
    "Total_Loan_Outstanding",
    "Recent_Credit_Enquiries",
    "CIBIL_Score",
    "DPD_30_Count",
    "DPD_60_Count",
    "DPD_90_Count",
    "Credit_Card_Utilization",
]

TARGET_FEATURES = {
    "Credit_Profile_Category": CREDIT_PROFILE_FEATURES,
    "Repayment_Capacity": REPAYMENT_CAPACITY_FEATURES,
}