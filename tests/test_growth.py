import sys
import tempfile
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

    def test_rejects_invalid_and_non_finite_baselines(self):
        for value in ("-5", "NaN", "Infinity"):
            with self.subTest(value=value):
                result = plan_experiments([{
                    "channel": "Gatisjonaks Fun",
                    "video_count": "3",
                    "avg_views": value,
                    "avg_view_percentage": "42",
                }])
                self.assertEqual(result["plans"][1]["status"], "invalid_baseline")

    def test_rejects_duplicate_channel_baselines(self):
        row = {"channel": "Gatisjonak Music", "video_count": "3", "avg_views": "120", "avg_view_percentage": "42"}
        result = plan_experiments([row, row])
        self.assertEqual(result["plans"][0]["status"], "invalid_baseline")
        self.assertIn("duplicate", result["plans"][0]["reason"])

    def test_returns_all_four_channel_slots_without_inventing_metrics(self):
        result = plan_experiments([])
        self.assertEqual(result["experiment_count"], 4)
        self.assertEqual(result["ready_for_review"], 0)
        self.assertEqual(result["needs_baseline"], 4)
        self.assertEqual(result["invalid_baseline"], 0)


    def test_rejects_unknown_blank_and_malformed_channel_rows(self):
        result = plan_experiments([
            {"channel": "Gatisjonaks Mechanic", "video_count": "2", "avg_views": "50", "avg_view_percentage": "35"},
            {"channel": "Gatisjonak Mech", "video_count": "2", "avg_views": "50", "avg_view_percentage": "35"},
            {"channel": "", "video_count": "1", "avg_views": "10", "avg_view_percentage": "20"},
            None,
        ])
        self.assertEqual(result["ready_for_review"], 1)
        self.assertEqual(result["rejected_count"], 3)
        self.assertEqual(result["rejected_rows"][0]["reason"], "channel is missing or is not one of the four configured Studio channels")
        self.assertEqual(result["rejected_rows"][2]["reason"], "baseline row must be an object")


if __name__ == "__main__":
    unittest.main()
