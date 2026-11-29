import tempfile
import unittest
from pathlib import Path
from om_tracker.parser import parse_file
from om_tracker.store import connect, insert_hand
from test_parser import SAMPLE

class StoreTests(unittest.TestCase):
    def test_idempotent_import(self):
        with tempfile.TemporaryDirectory() as tmp:
            db = connect(Path(tmp) / "test.sqlite3")
            hand = parse_file(SAMPLE)[0]
            self.assertTrue(insert_hand(db, hand, "fixture.txt"))
            self.assertFalse(insert_hand(db, hand, "fixture.txt"))
            self.assertEqual(db.execute("SELECT COUNT(*) FROM hands").fetchone()[0], 1)
            db.close()

if __name__ == "__main__":
    unittest.main()
