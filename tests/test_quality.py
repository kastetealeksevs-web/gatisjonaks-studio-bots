import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from studio_bots.quality import evaluate_asset_quality, evaluate_quality_evidence


class QualityBotTests(unittest.TestCase):
    def base_record(self):
        return {
            "channel": "Gatisjonaks Fun", "asset_path": "assets/episode.mp4",
            "duration_seconds": 200, "width": 1080, "height": 1920, "fps": 30,
            "has_audio": True, "visual_qa": "passed", "audio_qa": "passed",
            "visual_evidence_ref": "review-visual-1", "audio_evidence_ref": "review-audio-1",
        }

    def test_passes_technical_and_human_evidence_but_never_authorizes_publication(self):
        result = evaluate_quality_evidence(self.base_record())
        self.assertTrue(result["passed"])
        self.assertFalse(result["publication_authorized"])

    def test_requires_channel_specific_safety_or_rights_review(self):
        kid = {**self.base_record(), "channel": "Gatisjonaks Kid"}
        result = evaluate_quality_evidence(kid)
        self.assertFalse(result["passed"])
        self.assertTrue(any("Kid age-suitability" in error for error in result["errors"]))

    def test_requires_evidence_references_for_visual_and_audio_reviews(self):
        record = {**self.base_record(), "visual_evidence_ref": "", "audio_evidence_ref": ""}
        result = evaluate_quality_evidence(record)
        self.assertFalse(result["passed"])
        self.assertEqual(len(result["errors"]), 2)

    def test_requires_channel_specific_evidence_references(self):
        music = {
            **self.base_record(), "channel": "Gatisjonak Music",
            "rights_cleared": True, "rights_evidence_ref": "",
        }
        result = evaluate_quality_evidence(music)
        self.assertFalse(result["passed"])
        self.assertTrue(any("Music rights" in error for error in result["errors"]))

    def test_rejects_malformed_technical_values_without_crashing(self):
        record = {**self.base_record(), "width": "bad", "height": None, "fps": "NaN", "duration_seconds": "Infinity"}
        result = evaluate_quality_evidence(record)
        self.assertFalse(result["passed"])
        self.assertGreaterEqual(len(result["errors"]), 3)

    def test_validates_real_asset_path_and_uses_ffprobe_report(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            asset = root / "assets" / "episode.mp4"
            asset.parent.mkdir()
            asset.write_bytes(b"video")
            technical = {
                "passed": True, "width": 1080, "height": 1920, "fps": 30,
                "duration_seconds": 200, "audio_codec": "aac", "errors": [],
            }
            with patch("studio_bots.quality.validate_file", return_value=technical):
                result = evaluate_asset_quality(self.base_record(), root)
        self.assertTrue(result["passed"])
        self.assertTrue(result["technical"]["passed"])


    @unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "FFmpeg/ffprobe unavailable")
    def test_real_ffprobe_asset_quality_round_trip(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            asset = root / "assets" / "episode.mp4"
            asset.parent.mkdir()
            command = [
                shutil.which("ffmpeg"), "-hide_banner", "-loglevel", "error", "-y",
                "-f", "lavfi", "-i", "testsrc=size=540x960:rate=30:duration=1",
                "-f", "lavfi", "-i", "sine=frequency=1000:sample_rate=44100:duration=1",
                "-shortest", "-c:v", "libx264", "-pix_fmt", "yuv420p",
                "-c:a", "aac", str(asset),
            ]
            subprocess.run(command, check=True, capture_output=True, timeout=90)
            record = {
                **self.base_record(),
                "asset_path": "assets/episode.mp4",
            }
            result = evaluate_asset_quality(record, root)
        self.assertTrue(result["passed"], result["quality"]["errors"])
        self.assertTrue(result["technical"]["passed"])
        self.assertEqual(result["technical"]["width"], 540)
        self.assertEqual(result["technical"]["height"], 960)

    def test_blocks_path_traversal(self):
        record = {**self.base_record(), "asset_path": "../outside.mp4"}
        with tempfile.TemporaryDirectory() as folder:
            result = evaluate_asset_quality(record, Path(folder))
        self.assertFalse(result["passed"])
        self.assertIn("repository-relative", result["technical"]["errors"][0])


if __name__ == "__main__":
    unittest.main()
