import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from studio_bots.studio_manager import build_manager_snapshot, run


class StudioManagerTests(unittest.TestCase):
    def test_counts_queue_by_channel_and_does_not_enable_autopublish(self):
        queue = {"items": [
            {"id": "a", "channel": "Music", "status": "script_ready", "title": "A", "asset_path": ""},
            {"id": "b", "channel": "Fun", "status": "published", "title": "B", "asset_path": ""},
        ]}
        channels = {"channels": ["Music", "Fun"], "auto_publish": False}
        result = build_manager_snapshot(queue, channels)
        self.assertEqual(result["queue_total"], 2)
        self.assertEqual(result["by_channel"]["Music"]["actionable"], 1)
        self.assertEqual(result["by_channel"]["Fun"]["published"], 1)
        self.assertFalse(result["auto_publish"])
        self.assertEqual(result["health"], "ok")

    def test_detects_duplicate_ids_unknown_channels_and_missing_assets(self):
        queue = {"items": [
            {"id": "x", "channel": "Ghost", "status": "ready_to_publish", "title": "X", "asset_path": ""},
            {"id": "x", "channel": "Music", "status": "asset_ready", "title": "Y", "asset_path": ""},
        ]}
        channels = {"channels": ["Music"], "auto_publish": False}
        result = build_manager_snapshot(queue, channels)
        self.assertEqual(result["duplicate_ids"], ["x"])
        self.assertEqual(result["unknown_channels"], ["Ghost"])
        self.assertEqual(result["by_channel"]["Music"]["missing_asset"], ["x"])
        self.assertEqual(result["health"], "blocked")

    def test_blocks_missing_required_fields_and_auto_publish(self):
        queue = {"items": [{"channel": "Music", "status": "idea"}]}
        channels = {"channels": ["Music"], "auto_publish": True}
        result = build_manager_snapshot(queue, channels)
        self.assertEqual(result["health"], "blocked")
        self.assertTrue(result["missing_required_fields"])
        self.assertTrue(result["auto_publish"])

    def test_rejects_malformed_configuration(self):
        with self.assertRaises(ValueError):
            build_manager_snapshot({"items": "not-a-list"}, {"channels": ["Music"]})

    def test_run_writes_json_report(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            queue = root / "queue.json"
            channels = root / "channels.json"
            output = root / "reports" / "manager.json"
            queue.write_text(json.dumps({"items": []}), encoding="utf-8")
            channels.write_text(json.dumps({"channels": ["Music"], "auto_publish": False}), encoding="utf-8")
            self.assertEqual(run(queue, channels, output), 0)
            self.assertEqual(json.loads(output.read_text(encoding="utf-8"))["health"], "ok")


    def test_blocks_invalid_queue_status_and_duplicate_channel_configuration(self):
        queue = {"items": [
            {"id": "bad", "channel": "Music", "status": "uploaded_maybe", "title": "Bad"},
        ]}
        channels = {"channels": ["Music", "Music"], "auto_publish": False}
        result = build_manager_snapshot(queue, channels)
        self.assertEqual(result["health"], "blocked")
        self.assertEqual(result["invalid_statuses"], [
            {"row": 1, "id": "bad", "status": "uploaded_maybe"},
        ])
        self.assertEqual(result["duplicate_channels"], ["Music"])


if __name__ == "__main__":
    unittest.main()
