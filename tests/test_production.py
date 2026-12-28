import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from studio_bots.production import audit_items, inspect_item


class ProductionAuditTests(unittest.TestCase):
    def test_existing_queue_briefs_are_complete_but_assets_are_not_claimed(self):
        root = Path(__file__).resolve().parents[1]
        import json
        queue = json.loads((root / "data" / "content_queue.json").read_text(encoding="utf-8"))
        result = audit_items(queue["items"], root)
        self.assertEqual(result["briefs_complete"], 3)
        self.assertEqual(result["blocked_count"], 0)
        self.assertEqual(result["assets_verified"], 0)

    def test_missing_brief_is_a_blocker(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            result = inspect_item({
                "id": "test", "status": "script_ready",
                "production_brief": "missing.md", "asset_path": "",
            }, root)
            self.assertTrue(any("not found" in issue for issue in result["issues"]))

    def test_asset_ready_requires_a_real_asset(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            result = inspect_item({
                "id": "test", "status": "asset_ready",
                "production_brief": "", "asset_path": "",
            }, root)
            self.assertTrue(any("requires a real asset_path" in issue for issue in result["issues"]))

    def test_paths_cannot_escape_repository(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            result = inspect_item({
                "id": "test", "status": "script_ready",
                "production_brief": "../outside.md", "asset_path": "",
            }, root)
            self.assertTrue(any("outside the repository" in issue for issue in result["issues"]))


if __name__ == "__main__":
    unittest.main()
