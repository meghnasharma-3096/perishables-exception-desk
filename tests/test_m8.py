import unittest
from contracts.validate import ROOT, validate_case_set

COUNTS = {"delay": 1, "rejected_batch": 1, "price_change": 2, "off_list_supplier": 2, "suspicious_message": 2}


class HeldBackCases(unittest.TestCase):
    def test_held_back_set(self):
        folder = ROOT / "heldback"
        errors = validate_case_set(folder / "heldback_events.json", folder / "heldback_answers.json", "H", COUNTS)
        self.assertEqual(errors, [])


if __name__ == "__main__":
    unittest.main()
