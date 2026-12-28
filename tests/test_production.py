import json
import os
import subprocess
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
        self.assertEqual(result["briefs_complete"], sum(bool(item.get("production_brief")) for item in queue["items"]))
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


    def test_production_audit_cli_writes_report(self):
        root = Path(__file__).resolve().parents[1]
        report = root / "reports" / "production_readiness.md"
        if report.exists():
            report.unlink()
        env = os.environ.copy()
        env["PYTHONPATH"] = str(root / "src")
        result = subprocess.run(
            [sys.executable, "-m", "studio_bots.cli", "production-audit"],
            cwd=root, env=env, capture_output=True, text=True, check=False,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertTrue(report.is_file())
        content = report.read_text(encoding="utf-8")
        queue = json.loads((root / "data" / "content_queue.json").read_text(encoding="utf-8"))
        self.assertIn("# Production readiness audit", content)
        self.assertIn("Queue items: " + str(len(queue["items"])), content)
        self.assertIn("Verified assets: 0", content)


if __name__ == "__main__":
    unittest.main()
