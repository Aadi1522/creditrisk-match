import unittest

from src.matching_engine import (
    assess_age_eligibility,
    assess_cibil_eligibility,
    assess_loan_amount,
    assess_loan_tenure,
)


class TestMissingCriteria(unittest.TestCase):

    def test_loan_amount_limits(self):
        row = {
            "Requested_Loan_Amount": 500000,
            "Min_Loan_Amount_INR": None,
            "Max_Loan_Amount_INR": None,
        }

        self.assertEqual(
            assess_loan_amount(row),
            "Insufficient Information",
        )

        row["Max_Loan_Amount_INR"] = 1000000
        self.assertEqual(
            assess_loan_amount(row),
            "Within Known Maximum - Minimum Unknown",
        )

        row["Min_Loan_Amount_INR"] = 100000
        row["Max_Loan_Amount_INR"] = None
        self.assertEqual(
            assess_loan_amount(row),
            "Within Known Minimum - Maximum Unknown",
        )

    def test_cibil_thresholds(self):
        row = {
            "CIBIL_Score": 720,
            "Min_CIBIL": None,
            "Preferred_CIBIL": None,
        }

        self.assertEqual(
            assess_cibil_eligibility(row),
            "Insufficient Information",
        )

        row["Preferred_CIBIL"] = 750
        self.assertEqual(
            assess_cibil_eligibility(row),
            "Preferred Benchmark Not Met",
        )

        row["CIBIL_Score"] = 760
        self.assertEqual(
            assess_cibil_eligibility(row),
            "Preferred Benchmark Met",
        )

    def test_age_conditions(self):
        row = {
            "Age": 35,
            "Min_Age": 25,
            "Max_Age": 60,
            "Age_Condition": None,
            "Requested_Tenure_Months": 36,
        }

        self.assertEqual(
            assess_age_eligibility(row),
            "Needs Confirmation",
        )

        row["Age_Condition"] = "Maximum age at loan maturity"
        row["Requested_Tenure_Months"] = None
        self.assertEqual(
            assess_age_eligibility(row),
            "Insufficient Information",
        )

        row["Min_Age"] = None
        row["Max_Age"] = None
        self.assertEqual(
            assess_age_eligibility(row),
            "Insufficient Information",
        )

    def test_tenure_limits(self):
        row = {
            "Requested_Tenure_Months": 36,
            "Min_Tenure_Months": None,
            "Max_Tenure_Months": None,
        }

        self.assertEqual(
            assess_loan_tenure(row),
            "Insufficient Information",
        )

        row["Max_Tenure_Months"] = 60
        self.assertEqual(
            assess_loan_tenure(row),
            "Within Known Maximum - Minimum Unknown",
        )

        row["Min_Tenure_Months"] = 12
        row["Max_Tenure_Months"] = None
        self.assertEqual(
            assess_loan_tenure(row),
            "Within Known Minimum - Maximum Unknown",
        )


if __name__ == "__main__":
    unittest.main()