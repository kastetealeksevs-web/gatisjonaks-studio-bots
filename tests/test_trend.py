import sys
import unittest
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from studio_bots.trend import audit_trend_observations


class TrendBotTests(unittest.TestCase):
    def test_accepts_dated_public_source_and_marks_freshness(self):
        result = audit_trend_observations([{
            "topic": "Short-form animation",
            "platform": "YouTube",
            "observation": "Several recent examples use a recurring character hook.",
            "source_url": "https://example.com/trend",
            "observed_at": "2026-12-20",
        }], today=date(2026, 12, 29))
        self.assertEqual(result["accepted_count"], 1)
        self.assertEqual(result["observations"][0]["freshness"], "recent")
        self.assertEqual(result["observations"][0]["age_days"], 9)

    def test_rejects_missing_source_and_future_dates(self):
        result = audit_trend_observations([{
            "topic": "Unverified",
            "platform": "TikTok",
            "observation": "Claim without source",
            "source_url": "http://example.com",
            "observed_at": "2027-01-01",
        }], today=date(2026, 12, 29))
        self.assertEqual(result["accepted_count"], 0)
        self.assertEqual(len(result["rejected"]), 1)
        self.assertGreaterEqual(len(result["rejected"][0]["reasons"]), 2)


if __name__ == "__main__":
    unittest.main()
