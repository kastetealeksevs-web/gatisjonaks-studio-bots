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
        expected_briefs = sum(
            bool(item.get("production_brief")) and item.get("status") != "published"
            for item in queue["items"]
        )
        self.assertEqual(result["briefs_complete"], expected_briefs)
        self.assertEqual(result["blocked_count"], 0)
        self.assertEqual(result["assets_verified"], 0)

    def test_published_item_needs_publication_evidence_not_a_brief(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            result = inspect_item({
                "id": "published",
                "status": "published",
                "production_brief": "",
                "asset_path": "",
                "published_platforms": ["youtube"],
                "verification_note": "public URL checked by owner",
            }, root)
            self.assertEqual(result["issues"], [])
            self.assertFalse(result["brief_ok"])

    def test_missing_brief_is_a_blocker(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            result = inspect_item({
                "id": "test", "status": "script_ready",
                "production_brief": "missing.md", "asset_path": "",
            }, root)
            self.assertTrue(any("not found" in issue for issue in result["issues"]))

    def test_landscape_long_form_brief_is_valid(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            brief = root / "landscape.md"
            brief.write_text(
                "## Scene plan\n## Visual direction\n## Caption draft\n"
                "## Publication gate\n16:9 landscape master\n",
                encoding="utf-8",
            )
            result = inspect_item({
                "id": "landscape", "status": "script_ready",
                "production_brief": "landscape.md", "asset_path": "",
            }, root)
            self.assertTrue(result["brief_ok"], result["issues"])

    def test_brief_without_aspect_ratio_is_blocked(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            brief = root / "missing-ratio.md"
            brief.write_text(
                "## Scene plan\n## Visual direction\n## Caption draft\n"
                "## Publication gate\n",
                encoding="utf-8",
            )
            result = inspect_item({
                "id": "missing-ratio", "status": "script_ready",
                "production_brief": "missing-ratio.md", "asset_path": "",
            }, root)
            self.assertFalse(result["brief_ok"])
            self.assertTrue(any("aspect ratio" in issue for issue in result["issues"]))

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
