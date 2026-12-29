import sys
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
            "publish_approved": True,
        }

    def test_requires_all_gates_and_never_publishes(self):
        result = evaluate_publish_readiness(
            self.item, asset_exists=True, qa_passed=True, account_verified=True
        )
        self.assertTrue(result["ready_for_manual_publish"])
        self.assertFalse(result["auto_publish"])
        self.assertFalse(result["publication_performed"])

    def test_blocks_missing_owner_approval_and_unverified_account(self):
        item = {**self.item, "publish_approved": False}
        result = evaluate_publish_readiness(
            item, asset_exists=True, qa_passed=True, account_verified=False
        )
        self.assertFalse(result["ready_for_manual_publish"])
        self.assertGreaterEqual(len(result["blockers"]), 2)


if __name__ == "__main__":
    unittest.main()
