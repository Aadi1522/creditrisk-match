import unittest

from src.credit_risk_engine import assess_credit_risk, assess_repayment_capacity


class CreditRiskTests(unittest.TestCase):
    def setUp(self):
        self.applicant = {
            "Monthly_Net_Income": 100000,
            "Total_Existing_EMI": 15000,
            "Proposed_EMI": 20000,
            "CIBIL_Score": 780,
            "DPD_30_Count": 0,
            "DPD_60_Count": 0,
            "DPD_90_Count": 0,
            "Credit_Card_Utilization": 40,
        }

    def test_strong_profile(self):
        result = assess_credit_risk(self.applicant)
        self.assertEqual(result["Current_FOIR"], 15)
        self.assertEqual(result["Post_Loan_FOIR"], 35)
        self.assertEqual(result["Remaining_Income"], 65000)
        self.assertEqual(result["Overall_Credit_Screening"], "Low Risk Indicators")
        self.assertTrue(result["Positive_Factors"])
        self.assertEqual(result["Risk_Concerns"], [])
        self.assertEqual(result["Information_Gaps"], [])

    def test_missing_utilization(self):
        self.applicant["Credit_Card_Utilization"] = None
        result = assess_credit_risk(self.applicant)
        self.assertEqual(result["Credit_Behaviour_Assessment"], "Review Required")
        self.assertTrue(result["Information_Gaps"])

    def test_missing_dpd(self):
        self.applicant["DPD_60_Count"] = None
        result = assess_credit_risk(self.applicant)
        self.assertEqual(
            result["Credit_Behaviour_Assessment"],
            "Insufficient Credit Information",
        )
        self.assertIn(
            "DPD 60 count is missing or invalid.",
            result["Information_Gaps"],
        )
        self.assertNotIn(
            "No reported 30-, 60- or 90-day DPD events.",
            result["Positive_Factors"],
        )

    def test_high_concern_overrides_missing_data(self):
        self.applicant["DPD_90_Count"] = 1
        self.applicant["CIBIL_Score"] = None
        result = assess_credit_risk(self.applicant)
        self.assertEqual(
            result["Overall_Credit_Screening"],
            "High Risk - Credit Review",
        )
        self.assertIn("DPD 90 count: 1.", result["Risk_Concerns"])

    def test_zero_income(self):
        self.applicant["Monthly_Net_Income"] = 0
        result = assess_credit_risk(self.applicant)
        self.assertIsNone(result["Post_Loan_FOIR"])
        self.assertEqual(
            result["Repayment_Capacity_Assessment"],
            "Insufficient Information",
        )

    def test_utilization_above_100(self):
        self.applicant["Credit_Card_Utilization"] = 101
        result = assess_credit_risk(self.applicant)
        self.assertEqual(result["Credit_Behaviour_Assessment"], "Review Required")
        self.assertIn(
            "Card utilisation is missing or outside 0–100%.",
            result["Information_Gaps"],
        )

    def test_utilization_at_100(self):
        self.applicant["Credit_Card_Utilization"] = 100
        result = assess_credit_risk(self.applicant)
        self.assertEqual(
            result["Credit_Behaviour_Assessment"],
            "Moderate Indicators",
        )
        self.assertIn("Card utilisation is at least 70%.", result["Risk_Concerns"])

    def test_repayment_capacity_boundaries(self):
        cases = [
            # Post-loan FOIR, remaining income, expected assessment
            (35, 25000, "Strong Capacity"),
            (35.01, 25000, "Moderate Capacity"),
            (35, 24999, "Moderate Capacity"),
            (50, 15000, "Moderate Capacity"),
            (50.01, 15000, "Stretched Capacity"),
            (50, 14999, "Stretched Capacity"),
            (65, 1, "Stretched Capacity"),
            (65.01, 1, "Weak Capacity"),
            (65, 0, "Weak Capacity"),
        ]

        for foir, remaining, expected in cases:
            with self.subTest(foir=foir, remaining=remaining):
                applicant = {
                    **self.applicant,
                    "Post_Loan_FOIR": foir,
                    "Remaining_Income": remaining,
                }
                self.assertEqual(assess_repayment_capacity(applicant), expected)

    def test_overall_screening_conflicting_signals(self):
        cases = [
            (
                {"Proposed_EMI": 55000},
                "Strong Indicators",
                "Weak Capacity",
                "High Risk - Affordability Review",
            ),
            (
                {"DPD_90_Count": 1},
                "High Concern",
                "Strong Capacity",
                "High Risk - Credit Review",
            ),
            (
                {"DPD_90_Count": 1, "Proposed_EMI": 55000},
                "High Concern",
                "Weak Capacity",
                "High Risk - Credit Review",
            ),
            (
                {"DPD_60_Count": None},
                "Insufficient Credit Information",
                "Strong Capacity",
                "Insufficient Credit Information",
            ),
            (
                {"Proposed_EMI": None},
                "Strong Indicators",
                "Insufficient Information",
                "Further Review Required",
            ),
        ]

        for changes, credit, capacity, expected in cases:
            with self.subTest(changes=changes):
                applicant = {**self.applicant, **changes}
                result = assess_credit_risk(applicant)

                self.assertEqual(result["Credit_Behaviour_Assessment"], credit)
                self.assertEqual(result["Repayment_Capacity_Assessment"], capacity)
                self.assertEqual(result["Overall_Credit_Screening"], expected)


if __name__ == "__main__":
    unittest.main()