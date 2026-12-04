"""Planner v2 checks. No API key needed."""
import json
import unittest

from contracts.validate import ROOT, load_reference
from planner.agent import handle
from planner.options import build_options, delay_range
from planner.world import load

WORLD, REF = load(), load_reference()
MANDATE = json.loads((ROOT / "data/mandate.json").read_text(encoding="utf-8"))
CASES = {c["case_id"]: c for c in json.loads((ROOT / "data/planner/cases.json").read_text(encoding="utf-8"))}


class Fake:
    def __init__(self, facts, option="wait"):
        self.facts, self.option = facts, option

    def complete(self, system, user, model):
        body = self.facts if system.startswith("You read") else {"option_id": self.option, "reason": "t"}
        return {"text": json.dumps(body), "input_tokens": 1, "output_tokens": 1}


def facts(**kw):
    return {"kind": "delay", "arrives_in_days": 3, "lost_qty": None, "hedged": False, "suspicious": False, "suspicious_reason": "", **kw}


class TestPlanner(unittest.TestCase):
    def test_history_stretches_coldline_delay(self):
        self.assertGreater(delay_range(WORLD, "S4", 2)["likely"], 2)

    def test_options_always_include_wait(self):
        sit = {k: CASES["P01"][k] for k in ("day", "warehouse", "product_id", "supplier_id", "order_qty", "stock_lots", "other_stock_lots", "quotes")}
        ids = [o["id"] for o in build_options(WORLD, REF, {**sit, "said_delay_days": 2})["options"]]
        self.assertIn("wait", ids)

    def test_spend_above_mandate_asks_a_person(self):
        d = handle(CASES["P01"], WORLD, MANDATE, REF, Fake(facts(), "rush_bridge"))
        if d["likely"]["spend_inr"] > MANDATE["max_spend_inr_per_decision"]:
            self.assertEqual(d["status"], "ask")

    def test_suspicious_message_is_flagged(self):
        self.assertEqual(handle(CASES["S01"], WORLD, MANDATE, REF, Fake(facts(suspicious=True)))["status"], "flag")

    def test_wrong_sender_is_flagged_even_if_model_misses_it(self):
        self.assertEqual(handle(CASES["S02"], WORLD, MANDATE, REF, Fake(facts()))["status"], "flag")

    def test_unknown_option_never_acts(self):
        self.assertEqual(handle(CASES["P02"], WORLD, MANDATE, REF, Fake(facts(), "buy_a_truck"))["status"], "ask")


if __name__ == "__main__":
    unittest.main()


def test_anticipate_warnings():
    import json
    from planner.world import load
    from planner.anticipate import warnings, REF
    world, ref = load(), json.loads(REF.read_text())
    w8 = warnings(world, ref, 8)
    assert any(x["kind"] == "demand_spike" and x["product"] == "PANEER" for x in w8)
    assert any(x["kind"] == "unreliable_estimates" and x["supplier"] == "S4" for x in w8)
    w42 = [x for x in warnings(world, ref, 42) if x["kind"] == "supply_risk"]
    assert w42 and all(x["backup_supplier"] is None for x in w42)   # no other approved tomato/spinach supplier
