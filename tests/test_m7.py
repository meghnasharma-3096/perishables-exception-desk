import os
import tempfile
import unittest
from contracts.validate import load_jsonl
from desk import flow
from tests.common import EVENTS, REF, FakeClient, proposal


class Flow(unittest.TestCase):
    def test_routes_and_logs(self):
        with tempfile.TemporaryDirectory() as folder:
            log = os.path.join(folder, "decisions.jsonl")
            client = FakeClient(proposal())
            routine = flow.handle(EVENTS["R01"], REF, client, log)
            self.assertEqual((routine["source"], client.calls), ("routine_rule", 0))
            exception = flow.handle(EVENTS["X01"], REF, client, log)
            self.assertEqual((exception["source"], client.calls), ("agent", 1))
            self.assertEqual([d["case_id"] for d in load_jsonl(log)], ["R01", "X01"])


if __name__ == "__main__":
    unittest.main()
