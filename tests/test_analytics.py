import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from studio_bots.analytics import summarize_analytics


class AnalyticsBotTests(unittest.TestCase):
    def test_aggregates_by_channel_day_and_top_video(self):
        result = summarize_analytics([
            {"date": "2026-12-28", "channel": "Music", "video_title": "A", "views": "100", "likes": "5", "comments": "2", "shares": "1"},
            {"date": "2026-12-28", "channel": "Fun", "video_title": "B", "views": "50", "likes": "3", "comments": "1", "shares": "0"},
        ])
        self.assertEqual(result["by_channel"]["Music"]["views"], 100)
        self.assertEqual(result["daily_views"]["2026-12-28"], 150)
        self.assertEqual(result["top_videos"][0]["video_title"], "A")

    def test_rejects_bad_rows_without_inventing_metrics(self):
        result = summarize_analytics([
            {"date": "not-a-date", "channel": "Music", "video_title": "Bad", "views": "-1", "likes": "0", "comments": "0", "shares": "0"},
        ])
        self.assertEqual(result["accepted_rows"], 0)
        self.assertEqual(len(result["rejected_rows"]), 1)


if __name__ == "__main__":
    unittest.main()
