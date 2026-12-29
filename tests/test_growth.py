import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from studio_bots.growth import plan_experiments


class GrowthBotTests(unittest.TestCase):
    def test_builds_experiment_only_from_supplied_baseline(self):
        result = plan_experiments([{
            "channel": "Gatisjonak Music",
            "video_count": "3",
            "avg_views": "120",
            "avg_view_percentage": "42.5",
        }])
        music = result["plans"][0]
        self.assertEqual(music["status"], "ready_for_owner_review")
        self.assertEqual(music["baseline_avg_views"], 120.0)
        self.assertEqual(result["needs_baseline"], 3)
        self.assertIn("hypothesis", music["decision_rule"])

    def test_rejects_invalid_baseline(self):
        result = plan_experiments([{
            "channel": "Gatisjonaks Fun",
            "video_count": "0",
            "avg_views": "-5",
            "avg_view_percentage": "140",
        }])
        self.assertEqual(result["plans"][1]["status"], "invalid_baseline")


if __name__ == "__main__":
    unittest.main()
