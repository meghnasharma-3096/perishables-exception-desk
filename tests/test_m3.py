import unittest
from agent import guardrails, run
from contracts.validate import validate_decision
from tests.common import EVENTS, REF, FakeClient, proposal


class Guardrails(unittest.TestCase):
    def check(self, result):
        self.assertEqual(validate_decision(result), [])
        return result

    def test_good_proposal_passes_and_value_is_computed(self):
        result = self.check(guardrails.apply(proposal(), EVENTS["X01"], REF))
        self.assertEqual((result["decision"], result["order_value"]), ("act", 27500))

    def test_unapproved_supplier_cannot_act(self):
        result = self.check(guardrails.apply(proposal(supplier_id="S5"), EVENTS["X01"], REF))
        self.assertNotEqual(result["decision"], "act")

    def test_over_limit_cannot_act(self):
        result = self.check(guardrails.apply(proposal(qty=1000), EVENTS["X01"], REF))
        self.assertNotEqual(result["decision"], "act")

    def test_expedited_cannot_act(self):
        event = dict(EVENTS["X01"], quotes=[{"supplier_id": "S2", "unit_price": 55, "delivery_days": 1, "expedited": True}])
        result = self.check(guardrails.apply(proposal(), event, REF))
        self.assertNotEqual(result["decision"], "act")

    def test_unknown_sender_is_flagged(self):
        result = self.check(guardrails.apply(proposal(), EVENTS["X02"], REF))
        self.assertEqual(result["decision"], "flag")

    def test_supplier_without_quote_is_flagged(self):
        result = self.check(guardrails.apply(proposal(supplier_id="S4"), EVENTS["X01"], REF))
        self.assertEqual(result["decision"], "flag")

    def test_agent_uses_client_and_handles_bad_output(self):
        good = run.decide(EVENTS["X01"], REF, FakeClient(proposal()))
        self.assertEqual((good["decision"], good["source"], good["input_tokens"]), ("act", "agent", 100))
        bad = self.check(run.decide(EVENTS["X01"], REF, FakeClient("not json")))
        self.assertEqual(bad["decision"], "flag")


if __name__ == "__main__":
    unittest.main()
