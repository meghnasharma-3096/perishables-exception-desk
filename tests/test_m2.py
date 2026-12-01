import unittest
from contracts.validate import ROOT, validate_case_set

COUNTS = {"delay": 3, "rejected_batch": 3, "price_change": 2, "off_list_supplier": 2, "suspicious_message": 2}


class PracticeCases(unittest.TestCase):
    def test_practice_set(self):
        folder = ROOT / "data/cases"
        errors = validate_case_set(folder / "practice_events.json", folder / "practice_answers.json", "T", COUNTS)
        self.assertEqual(errors, [])


if __name__ == "__main__":
    unittest.main()
