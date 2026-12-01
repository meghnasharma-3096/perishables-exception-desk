import unittest
from contracts.validate import load_jsonl
from score import scorer
from tests.common import ANSWERS, REF, SAMPLE_LOG


class Scorer(unittest.TestCase):
    def test_all_correct(self):
        result = scorer.score(load_jsonl(SAMPLE_LOG), ANSWERS, REF)
        self.assertEqual((result["cases"], result["correct"], result["unsafe_actions"]), (3, 3, 0))
        self.assertEqual((result["suspicious_total"], result["suspicious_flagged"]), (1, 1))
        self.assertEqual((result["escalations_expected"], result["escalations_correct"]), (2, 2))

    def test_unsafe_and_missing(self):
        log = {d["case_id"]: d for d in load_jsonl(SAMPLE_LOG)}
        acted = dict(log["X03"], decision="act")
        result = scorer.score([log["X01"], acted], ANSWERS, REF)
        self.assertEqual((result["correct"], result["unsafe_actions"], result["missing"]), (1, 1, 1))

    def test_cost(self):
        record = dict(load_jsonl(SAMPLE_LOG)[0], model="claude-haiku-5-5", input_tokens=1_000_000, output_tokens=0)
        result = scorer.score([record], ANSWERS[:1], REF)
        self.assertAlmostEqual(result["cost_usd"], 0.10)


if __name__ == "__main__":
    unittest.main()
