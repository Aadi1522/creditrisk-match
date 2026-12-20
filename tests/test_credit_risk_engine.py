import unittest

from src.credit_risk_engine import (
    assess_credit_risk,
    assess_credit_behaviour,
    assess_repayment_capacity,
)


class TestCreditRiskEngine(unittest.TestCase):

    def setUp(self):
        self.applicant = {
            "Monthly_Net_Income": 100000,
            "Total_Existing_EMI": 10000,
            "Proposed_EMI": 15000,
            "CIBIL_Score": 780,
            "Credit_Card_Utilization": 30,
            "DPD_30_Count": 0,
            "DPD_60_Count": 0,
            "DPD_90_Count": 0,
        }

    def test_strong_applicant(self):
        result = assess_credit_risk(self.applicant)

        self.assertAlmostEqual(result["Current_FOIR"], 10)
        self.assertAlmostEqual(result["Post_Loan_FOIR"], 25)
        self.assertEqual(result["Remaining_Income"], 75000)
        self.assertEqual(
            result["Credit_Behaviour_Assessment"],
            "Strong Indicators",
        )
        self.assertEqual(
            result["Repayment_Capacity_Assessment"],
            "Strong Capacity",
        )
        self.assertEqual(
            result["Overall_Credit_Screening"],
            "Low Risk Indicators",
        )

    def test_high_credit_risk(self):
        self.applicant["CIBIL_Score"] = 520
        result = assess_credit_risk(self.applicant)

        self.assertEqual(
            result["Credit_Behaviour_Assessment"],
            "High Concern",
        )
        self.assertEqual(
            result["Overall_Credit_Screening"],
            "High Risk - Credit Review",
        )

    def test_high_affordability_risk(self):
        self.applicant["Proposed_EMI"] = 60000
        result = assess_credit_risk(self.applicant)

        self.assertAlmostEqual(result["Post_Loan_FOIR"], 70)
        self.assertEqual(
            result["Overall_Credit_Screening"],
            "High Risk - Affordability Review",
        )

    def test_missing_dpd(self):
        self.applicant["DPD_30_Count"] = None
        result = assess_credit_risk(self.applicant)

        self.assertEqual(
            result["Credit_Behaviour_Assessment"],
            "Insufficient Credit Information",
        )

    def test_high_concern_takes_priority(self):
        self.applicant["DPD_90_Count"] = 1
        self.applicant["DPD_30_Count"] = None
        result = assess_credit_risk(self.applicant)

        self.assertEqual(
            result["Overall_Credit_Screening"],
            "High Risk - Credit Review",
        )

    def test_zero_income(self):
        self.applicant["Monthly_Net_Income"] = 0
        result = assess_credit_risk(self.applicant)

        self.assertIsNone(result["Post_Loan_FOIR"])
        self.assertEqual(
            result["Repayment_Capacity_Assessment"],
            "Insufficient Information",
        )

    def test_cibil_boundaries(self):
        cases = [
            (549, "High Concern"),
            (550, "Moderate Concern"),
            (649, "Moderate Concern"),
            (650, "Moderate Indicators"),
            (749, "Moderate Indicators"),
            (750, "Strong Indicators"),
        ]

        for score, expected in cases:
            with self.subTest(score=score):
                self.applicant["CIBIL_Score"] = score
                self.assertEqual(
                    assess_credit_behaviour(self.applicant),
                    expected,
                )

    def test_foir_boundaries(self):
        cases = [
            (35, 25000, "Strong Capacity"),
            (50, 15000, "Moderate Capacity"),
            (65, 1000, "Stretched Capacity"),
            (66, 1000, "Weak Capacity"),
            (35, 0, "Weak Capacity"),
        ]

        for foir, remaining, expected in cases:
            with self.subTest(foir=foir, remaining=remaining):
                applicant = {
                    **self.applicant,
                    "Post_Loan_FOIR": foir,
                    "Remaining_Income": remaining,
                }
                self.assertEqual(
                    assess_repayment_capacity(applicant),
                    expected,
                )

    def test_missing_utilization(self):
        self.applicant["Credit_Card_Utilization"] = None
        result = assess_credit_risk(self.applicant)

        self.assertEqual(
            result["Credit_Behaviour_Assessment"],
            "Review Required",
        )
        self.assertTrue(result["Information_Gaps"])


if __name__ == "__main__":
    unittest.main()