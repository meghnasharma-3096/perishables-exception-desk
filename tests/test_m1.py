import os
import tempfile
import unittest
from core import events, policy
from tests.common import EVENTS


class EventsAndPolicy(unittest.TestCase):
    def test_round_trip(self):
        with tempfile.TemporaryDirectory() as folder:
            db = os.path.join(folder, "events.db")
            events.init_db(db)
            events.load_events(db, list(EVENTS.values()))
            self.assertEqual(events.get_event(db, "X01"), EVENTS["X01"])
            self.assertIsNone(events.get_event(db, "NOPE"))

    def test_policy_lookup(self):
        self.assertIn("50,000", policy.get_clause("P10"))
        self.assertIn("P2", policy.all_text())
        self.assertIn("P2", policy.search("bank"))


if __name__ == "__main__":
    unittest.main()
