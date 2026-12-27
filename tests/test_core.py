import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

class StudioConfigTests(unittest.TestCase):
    def test_four_channels_are_defined(self):
        data = json.loads((ROOT / "config" / "channels.json").read_text(encoding="utf-8"))
        self.assertEqual(len(data["channels"]), 4)
        self.assertFalse(data["auto_publish"])

    def test_queue_has_unique_ids(self):
        data = json.loads((ROOT / "data" / "content_queue.json").read_text(encoding="utf-8"))
        ids = [item["id"] for item in data["items"]]
        self.assertEqual(len(ids), len(set(ids)))

if __name__ == "__main__":
    unittest.main()
