import os
import tempfile
import unittest
from desk import flow
from screen import logic
from tests.common import EVENTS, REF, FakeClient, proposal


class ScreenReadsRealLog(unittest.TestCase):
    def test_flow_output_reaches_screen(self):
        with tempfile.TemporaryDirectory() as folder:
            log = os.path.join(folder, "decisions.jsonl")
            flow.handle(EVENTS["X03"], REF, FakeClient(proposal("ask", "new_order", "S3", 2000)), log)
            waiting = logic.pending(logic.load_decisions(log), [])
            self.assertEqual([d["case_id"] for d in waiting], ["X03"])


if __name__ == "__main__":
    unittest.main()
