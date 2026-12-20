import unittest
from unittest.mock import patch

import pandas as pd

from src.matching_engine import (
    assess_product_fit,
    assess_age_eligibility,
    assess_cibil_eligibility,
    assess_experience,
    assess_loan_amount,
    assess_loan_tenure,
    overall_lender_matching,
    assess_applicant,
)


class TestMatchingEngine(unittest.TestCase):

    def setUp(self):
        self.row = {
            "Profession": "CA",
            "Lender_Name": "Sample Lender",
            "Product_Fit_Status": "Confirmed",
            "Verification_Status": "Verified",
            "Age": 35,
            "Min_Age": 25,
            "Max_Age": 60,
            "Age_Condition": "Maximum age at application",
            "Requested_Tenure_Months": 36,
            "Min_Tenure_Months": 12,
            "Max_Tenure_Months": 60,
            "CIBIL_Score": 780,
            "Min_CIBIL": 700,
            "Preferred_CIBIL": 750,
            "Experience_Years": 8,
            "Min_Experience_Years": 3,
            "Requested_Loan_Amount": 500000,
            "Min_Loan_Amount_INR": 100000,
            "Max_Loan_Amount_INR": 1000000,
        }

    def test_product_fit(self):
        cases = [
            (" Confirmed ", "Applicable"),
            ("Not Applicable", "Not Applicable"),
            ("Not Verified", "Not Verified"),
            (None, "Insufficient Information"),
            ("Unknown", "Needs Review"),
        ]
        for status, expected in cases:
            with self.subTest(status=status):
                self.row["Product_Fit_Status"] = status
                self.assertEqual(assess_product_fit(self.row), expected)

    def test_age_at_application(self):
        cases = [
            (24, "Not Eligible"),
            (25, "Eligible"),
            (60, "Eligible"),
            (61, "Not Eligible"),
            (None, "Insufficient Information"),
        ]
        for age, expected in cases:
            with self.subTest(age=age):
                self.row["Age"] = age
                self.assertEqual(assess_age_eligibility(self.row), expected)

    def test_age_at_maturity(self):
        self.row["Age"] = 57
        for condition in (
            "Maximum age at loan maturity",
            "Maximum age at last EMI",
        ):
            with self.subTest(condition=condition):
                self.row["Age_Condition"] = condition
                self.row["Requested_Tenure_Months"] = 36
                self.assertEqual(assess_age_eligibility(self.row), "Eligible")

                self.row["Requested_Tenure_Months"] = 37
                self.assertEqual(assess_age_eligibility(self.row), "Not Eligible")

                self.row["Requested_Tenure_Months"] = None
                self.assertEqual(
                    assess_age_eligibility(self.row),
                    "Insufficient Information",
                )

    def test_cibil_boundaries(self):
        cases = [
            (699, "Below Minimum"),
            (700, "Meets Minimum"),
            (749, "Meets Minimum"),
            (750, "Preferred Benchmark Met"),
            (None, "Insufficient Information"),
        ]
        for score, expected in cases:
            with self.subTest(score=score):
                self.row["CIBIL_Score"] = score
                self.assertEqual(assess_cibil_eligibility(self.row), expected)

    def test_experience(self):
        self.row["Experience_Years"] = 2
        self.assertEqual(assess_experience(self.row), "Below Minimum")

        self.row["Experience_Years"] = 3
        self.assertEqual(assess_experience(self.row), "Meets Minimum")

        self.row["Lender_Name"] = "Aditya Birla Finance"
        self.assertEqual(assess_experience(self.row), "Needs Confirmation")

    def test_loan_amount(self):
        cases = [
            (99999, "Below Minimum"),
            (100000, "Within Range"),
            (1000000, "Within Range"),
            (1000001, "Above Maximum"),
            (None, "Insufficient Information"),
        ]
        for amount, expected in cases:
            with self.subTest(amount=amount):
                self.row["Requested_Loan_Amount"] = amount
                self.assertEqual(assess_loan_amount(self.row), expected)

    def test_loan_tenure(self):
        cases = [
            (11, "Below Minimum"),
            (12, "Within Range"),
            (60, "Within Range"),
            (61, "Above Maximum"),
            (None, "Insufficient Information"),
        ]
        for tenure, expected in cases:
            with self.subTest(tenure=tenure):
                self.row["Requested_Tenure_Months"] = tenure
                self.assertEqual(assess_loan_tenure(self.row), expected)

    def test_overall_matching(self):
        criteria = pd.DataFrame([self.row])
        applicant = {"Profession": "CA"}

        with patch(
            "src.matching_engine.load_lender_criteria",
            return_value=criteria,
        ):
            results = assess_applicant(applicant)

        self.assertEqual(len(results), 1)
        self.assertEqual(
            results.iloc[0]["Overall_Lender_Matching"],
            "Potential Match",
        )

    def test_matching_failure_and_verification(self):
        assessments = {
            "Product_Fit_Assessment": "Applicable",
            "Verification_Status": "Verified",
            "Age_Eligibility_Assessment": "Eligible",
            "CIBIL_Eligibility_Assessment": "Meets Minimum",
            "Experience_Assessment": "Meets Minimum",
            "Loan_Amount_Assessment": "Within Range",
            "Loan_Tenure_Assessment": "Within Range",
        }

        assessments["Age_Eligibility_Assessment"] = "Not Eligible"
        self.assertEqual(
            overall_lender_matching(assessments),
            "Not a Match - Criteria Not Met",
        )

        assessments["Age_Eligibility_Assessment"] = "Eligible"
        assessments["Verification_Status"] = "Not Verified"
        self.assertEqual(
            overall_lender_matching(assessments),
            "Potential Match - Verification Required",
        )

        assessments["Product_Fit_Assessment"] = "Not Verified"
        self.assertEqual(
            overall_lender_matching(assessments),
            "Excluded - Product Not Verified",
        )


if __name__ == "__main__":
    unittest.main()