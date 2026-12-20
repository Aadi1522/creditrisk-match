import unittest

from src.matching_engine import (
    assess_applicant,
    load_lender_criteria,
)


class TestMatchingIntegration(unittest.TestCase):

    def test_workbook_professions(self):
        criteria = load_lender_criteria()
        counts = criteria["Profession"].value_counts()

        self.assertEqual(len(criteria), 16)
        self.assertEqual(counts.get("Doctor", 0), 8)
        self.assertEqual(counts.get("CA", 0), 8)

    def test_applicant_matching(self):
        expected_counts = {
            "Potential Match - Verification Required": 6,
            "Excluded - Product Not Applicable": 1,
            "Excluded - Product Not Verified": 1,
        }

        for profession in ("Doctor", "CA"):
            with self.subTest(profession=profession):
                applicant = {
                    "Profession": profession,
                    "Age": 35,
                    "Requested_Tenure_Months": 36,
                    "CIBIL_Score": 780,
                    "Experience_Years": 8,
                    "Requested_Loan_Amount": 500000,
                }

                results = assess_applicant(applicant)

                self.assertEqual(len(results), 8)
                self.assertTrue(
                    results["Profession"].eq(profession).all()
                )

                actual_counts = (
                    results["Overall_Lender_Matching"]
                    .value_counts()
                    .to_dict()
                )

                self.assertEqual(actual_counts, expected_counts)


if __name__ == "__main__":
    unittest.main()