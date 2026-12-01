import os
import tempfile
import unittest
from contracts.validate import ROOT
from screen import logic
from tests.common import SAMPLE_LOG


class ApprovalScreen(unittest.TestCase):
    def test_load_and_pending(self):
        decisions = logic.load_decisions(SAMPLE_LOG)
        self.assertEqual([d["case_id"] for d in decisions], ["X01", "X02", "X03", "R01"])
        self.assertEqual([d["case_id"] for d in logic.pending(decisions, [])], ["X02", "X03"])

    def test_last_line_wins(self):
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, "log.jsonl")
            with open(path, "w", encoding="utf-8") as f:
                f.write('{"case_id": "A", "decision": "act"}\n{"case_id": "A", "decision": "ask"}\n')
            self.assertEqual([d["decision"] for d in logic.load_decisions(path)], ["ask"])

    def test_record_approval(self):
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, "logs", "approvals.jsonl")
            self.assertEqual(logic.load_approvals(path), [])
            logic.record_approval(path, "X03", "approve", "Tester", "ok")
            saved = logic.load_approvals(path)
            self.assertEqual((saved[0]["case_id"], saved[0]["human_action"], saved[0]["approver"]),
                             ("X03", "approve", "Tester"))
            self.assertIn("timestamp", saved[0])
            left = logic.pending(logic.load_decisions(SAMPLE_LOG), saved)
            self.assertEqual([d["case_id"] for d in left], ["X02"])

    def test_rejects_bad_input(self):
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, "approvals.jsonl")
            with self.assertRaises(ValueError):
                logic.record_approval(path, "X03", "maybe", "Tester")
            with self.assertRaises(ValueError):
                logic.record_approval(path, "X03", "approve", " ")

    def test_app_exists_and_compiles(self):
        source = (ROOT / "screen/app.py").read_text(encoding="utf-8")
        compile(source, "screen/app.py", "exec")
        for word in ("streamlit", "record_approval", "pending"):
            self.assertIn(word, source)


if __name__ == "__main__":
    unittest.main()
