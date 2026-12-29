import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from studio_bots.publishing import evaluate_publish_readiness


class PublishingBotTests(unittest.TestCase):
    def setUp(self):
        self.item = {
            "id": "test-1", "channel": "Gatisjonaks Fun", "title": "Test",
            "caption": "Test caption", "status": "ready_to_publish",
            "asset_path": "assets/test.mp4", "qa_evidence": ["visual", "audio"],
            "publish_approved": True, "approval_ref": "owner-approval-2026-12-29",
            "account_verification_ref": "youtube-account-check-001",
        }

    def test_requires_all_gates_and_never_publishes(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            asset = root / "assets" / "test.mp4"
            asset.parent.mkdir()
            asset.write_bytes(b"verified test asset")
            result = evaluate_publish_readiness(
                self.item, asset_exists=True, qa_passed=True,
                account_verified=True, asset_root=root,
            )
        self.assertTrue(result["ready_for_manual_publish"])
        self.assertFalse(result["auto_publish"])
        self.assertFalse(result["publication_performed"])

    def test_blocks_missing_owner_approval_and_unverified_account(self):
        item = {**self.item, "publish_approved": False, "approval_ref": ""}
        result = evaluate_publish_readiness(
            item, asset_exists=True, qa_passed=True, account_verified=False
        )
        self.assertFalse(result["ready_for_manual_publish"])
        self.assertGreaterEqual(len(result["blockers"]), 2)

    def test_blocks_missing_visual_or_audio_evidence(self):
        item = {**self.item, "qa_evidence": ["visual"]}
        result = evaluate_publish_readiness(
            item, asset_exists=True, qa_passed=True, account_verified=True
        )
        self.assertFalse(result["ready_for_manual_publish"])
        self.assertTrue(any("visual and audio" in blocker for blocker in result["blockers"]))

    def test_blocks_path_traversal_and_missing_asset(self):
        item = {**self.item, "asset_path": "../outside.mp4"}
        result = evaluate_publish_readiness(
            item, asset_exists=True, qa_passed=True, account_verified=True
        )
        self.assertFalse(result["ready_for_manual_publish"])
        self.assertTrue(any("repository-relative" in blocker for blocker in result["blockers"]))

    def test_requires_account_and_approval_evidence_references(self):
        item = {**self.item, "account_verification_ref": "", "approval_ref": ""}
        result = evaluate_publish_readiness(
            item, asset_exists=True, qa_passed=True, account_verified=True
        )
        self.assertFalse(result["ready_for_manual_publish"])
        self.assertEqual(len(result["blockers"]), 2)


if __name__ == "__main__":
    unittest.main()
