import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from studio_bots.views import summarize_rows, read_csv


class ViewsBotTests(unittest.TestCase):
    def test_aggregates_engagement_from_valid_rows(self):
        result = summarize_rows([
            {"video_title": "A", "views": "100", "likes": "8", "comments": "2", "shares": "1"},
            {"video_title": "B", "views": "50", "likes": "4", "comments": "1", "shares": "0"},
        ])
        self.assertEqual(result["accepted_rows"], 2)
        self.assertEqual(result["views"], 150)
        self.assertEqual(result["interactions"], 16)
        self.assertEqual(result["engagement_rate"], 0.1067)

    def test_rejects_negative_or_invalid_metrics_without_corrupting_totals(self):
        result = summarize_rows([
            {"video_title": "Good", "views": "10", "likes": "1", "comments": "0", "shares": "0"},
            {"video_title": "Bad", "views": "-2", "likes": "x", "comments": "0", "shares": "0"},
            {"video_title": "Fraction", "views": "1.5", "likes": "0", "comments": "0", "shares": "0"},
        ])
        self.assertEqual(result["accepted_rows"], 1)
        self.assertEqual(result["views"], 10)
        self.assertEqual(len(result["rejected_rows"]), 1)

    def test_csv_requires_expected_columns(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "bad.csv"
            path.write_text("title,views\nA,10\n", encoding="utf-8")
            with self.assertRaises(ValueError):
                read_csv(path)


if __name__ == "__main__":
    unittest.main()
