import re
import unittest
from contracts.validate import ROOT, load_jsonl, validate_answer, validate_decision, validate_event
from tests.common import ANSWERS, EVENTS, REF, SAMPLE_LOG


class StarterKit(unittest.TestCase):
    def test_policy_is_approved(self):
        text = (ROOT / "policy/POLICY.md").read_text(encoding="utf-8")
        self.assertTrue(re.search(r"^Status: APPROVED", text, re.M),
                        "Policy not approved yet: only Meghna changes the Status line.")

    def test_samples_follow_the_formats(self):
        for event in EVENTS.values():
            self.assertEqual(validate_event(event, REF), [])
        for decision in load_jsonl(SAMPLE_LOG):
            self.assertEqual(validate_decision(decision), [])
        for answer in ANSWERS:
            self.assertEqual(validate_answer(answer, EVENTS[answer["case_id"]], REF), [])


if __name__ == "__main__":
    unittest.main()
