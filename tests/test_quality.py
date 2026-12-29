import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from studio_bots.quality import evaluate_quality_evidence


class QualityBotTests(unittest.TestCase):
    def base_record(self):
        return {
            "channel": "Gatisjonaks Fun", "asset_path": "assets/episode.mp4",
            "duration_seconds": 200, "width": 1080, "height": 1920, "fps": 30,
            "has_audio": True, "visual_qa": "passed", "audio_qa": "passed",
        }

    def test_passes_technical_and_human_evidence_but_never_authorizes_publication(self):
        result = evaluate_quality_evidence(self.base_record())
        self.assertTrue(result["passed"])
        self.assertFalse(result["publication_authorized"])

    def test_requires_channel_specific_safety_or_rights_review(self):
        kid = {**self.base_record(), "channel": "Gatisjonaks Kid"}
        result = evaluate_quality_evidence(kid)
        self.assertFalse(result["passed"])
        self.assertIn("Kid age-suitability/safety review is missing", result["errors"])


if __name__ == "__main__":
    unittest.main()
