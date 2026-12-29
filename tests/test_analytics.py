import csv
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from studio_bots.analytics import read_csv, summarize_analytics


class AnalyticsBotTests(unittest.TestCase):
    def test_aggregates_by_channel_day_and_top_video(self):
        result = summarize_analytics([
            {"date": "2026-12-28", "channel": "Music", "video_title": "A", "views": "100", "likes": "5", "comments": "2", "shares": "1"},
            {"date": "2026-12-28", "channel": "Fun", "video_title": "B", "views": "50", "likes": "3", "comments": "1", "shares": "0"},
        ])
        self.assertEqual(result["by_channel"]["Music"]["views"], 100)
        self.assertEqual(result["daily_views"]["2026-12-28"], 150)
        self.assertEqual(result["totals"]["views"], 150)
        self.assertEqual(result["top_videos"][0]["video_title"], "A")

    def test_rejects_bad_rows_without_inventing_metrics(self):
        result = summarize_analytics([
            {"date": "not-a-date", "channel": "Music", "video_title": "Bad", "views": "-1", "likes": "0", "comments": "0", "shares": "0"},
        ])
        self.assertEqual(result["accepted_rows"], 0)
        self.assertEqual(len(result["rejected_rows"]), 1)

    def test_rejects_duplicate_rows_and_missing_values(self):
        row = {"date": "2026-12-28", "channel": "Music", "video_title": "A", "views": "100", "likes": "5", "comments": "2", "shares": "1"}
        result = summarize_analytics([row, row, {**row, "video_title": "", "views": None}])
        self.assertEqual(result["accepted_rows"], 1)
        self.assertEqual(len(result["rejected_rows"]), 2)
        self.assertIn("duplicate", result["rejected_rows"][0]["reason"])

    def test_reads_csv_and_rejects_missing_columns(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "analytics.csv"
            with path.open("w", newline="", encoding="utf-8") as handle:
                writer = csv.writer(handle)
                writer.writerow(["date", "channel", "video_title", "views", "likes", "comments", "shares"])
                writer.writerow(["2026-12-28", "Music", "A", "5", "1", "0", "0"])
            self.assertEqual(read_csv(path)["totals"]["views"], 5)
            with path.open("w", newline="", encoding="utf-8") as handle:
                writer = csv.writer(handle)
                writer.writerow(["date", "views"])
                writer.writerow(["2026-12-28", "5"])
            with self.assertRaises(ValueError):
                read_csv(path)


if __name__ == "__main__":
    unittest.main()
