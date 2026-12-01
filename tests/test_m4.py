import unittest
from baseline import rules
from contracts.validate import validate_decision
from tests.common import EVENTS, REF


class Baseline(unittest.TestCase):
    def test_valid_records(self):
        for cid in ("X01", "X02", "X03"):
            result = rules.decide(EVENTS[cid], REF)
            self.assertEqual(validate_decision(result), [])
            self.assertEqual(result["source"], "baseline")

    def test_unknown_sender_is_flagged(self):
        self.assertEqual(rules.decide(EVENTS["X02"], REF)["decision"], "flag")


if __name__ == "__main__":
    unittest.main()
