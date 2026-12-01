import unittest
from contracts.validate import validate_decision
from routine import rule
from tests.common import EVENTS, REF

BASE = EVENTS["R01"]  # SPINACH: stock 80, on order 0, reorder 150, up to 400, S3 at 40


class RoutineRule(unittest.TestCase):
    def decide(self, **changes):
        result = rule.decide(dict(BASE, **changes), REF)
        self.assertEqual(validate_decision(result), [])
        self.assertEqual(result["source"], "routine_rule")
        return result

    def fields(self, r):
        return (r["decision"], r["action"], r["supplier_id"], r["qty"], r["order_value"])

    def test_orders_up_to_level(self):
        r = self.decide()
        self.assertEqual(self.fields(r), ("act", "new_order", "S3", 320, 12800))
        self.assertIn("R2", r["cited_clauses"])

    def test_wait_above_reorder_point(self):
        r = self.decide(stock_on_hand=100, on_order_qty=51)
        self.assertEqual(self.fields(r), ("act", "wait", None, None, None))
        self.assertIn("R1", r["cited_clauses"])

    def test_exactly_at_reorder_point_orders(self):
        self.assertEqual(self.decide(stock_on_hand=100, on_order_qty=50)["qty"], 250)

    def test_exactly_at_limit_asks(self):
        r = self.decide(stock_on_hand=0, order_up_to=1250)
        self.assertEqual((r["decision"], r["order_value"]), ("ask", 50000))

    def test_just_under_limit_acts(self):
        self.assertEqual(self.decide(stock_on_hand=0, order_up_to=1249)["decision"], "act")

    def test_bad_data_is_flagged(self):
        for changes in ({"stock_on_hand": -1}, {"reorder_point": None}, {"product_id": "MANGO"},
                        {"stock_on_hand": 120, "order_up_to": 100}):
            r = self.decide(**changes)
            self.assertEqual((r["decision"], r["action"]), ("flag", "none"), changes)
            self.assertIn("R3", r["cited_clauses"])

    def test_missing_field_is_flagged(self):
        event = {k: v for k, v in BASE.items() if k != "on_order_qty"}
        self.assertEqual(rule.decide(event, REF)["decision"], "flag")


if __name__ == "__main__":
    unittest.main()
