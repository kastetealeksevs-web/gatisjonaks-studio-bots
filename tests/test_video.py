import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from studio_bots.video import validate_probe


class VideoBotTests(unittest.TestCase):
    def test_accepts_vertical_video_with_audio_and_valid_frame_rate(self):
        result = validate_probe({
            "streams": [
                {"codec_type": "video", "width": 1080, "height": 1920, "avg_frame_rate": "30/1", "codec_name": "h264"},
                {"codec_type": "audio", "codec_name": "aac"},
            ],
            "format": {"duration": "205.5"},
        })
        self.assertTrue(result["passed"])
        self.assertEqual(result["fps"], 30.0)
        self.assertEqual(result["duration_seconds"], 205.5)

    def test_rejects_landscape_silent_and_low_frame_rate(self):
        result = validate_probe({
            "streams": [
                {"codec_type": "video", "width": 1920, "height": 1080, "avg_frame_rate": "18/1"},
            ],
            "format": {"duration": "9"},
        })
        self.assertFalse(result["passed"])
        self.assertGreaterEqual(len(result["errors"]), 3)


if __name__ == "__main__":
    unittest.main()
