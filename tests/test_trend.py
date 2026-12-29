import sys
import unittest
from datetime import date
from io import BytesIO
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from studio_bots.trend import audit_trend_observations, fetch_google_trends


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

    def test_fetches_and_parses_google_trends_rss(self):
        payload = b"<rss><channel><item><title>cartoon songs</title><link>https://trends.google.com/trends/explore?q=cartoon</link><pubDate>Tue, 29 Dec 2026 04:00:00 GMT</pubDate></item></channel></rss>"
        with patch("studio_bots.trend.urlopen", return_value=BytesIO(payload)) as mocked:
            rows = fetch_google_trends("ie")
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["topic"], "cartoon songs")
        self.assertEqual(rows[0]["platform"], "Google Trends")
        self.assertEqual(rows[0]["observed_at"], "2026-12-29")
        self.assertIn("geo=IE", mocked.call_args.args[0].full_url)

    def test_rejects_invalid_geo_before_network_request(self):
        with patch("studio_bots.trend.urlopen") as mocked:
            with self.assertRaises(ValueError):
                fetch_google_trends("Ireland")
        mocked.assert_not_called()


    def test_rejects_non_object_rows_and_non_iso_dates(self):
        result = audit_trend_observations([
            None,
            {
                "topic": "Compact date",
                "platform": "YouTube",
                "observation": "Date must use the exact ISO calendar format.",
                "source_url": "https://example.com/trend",
                "observed_at": "20261229",
            },
        ], today=date(2026, 12, 29))
        self.assertEqual(result["accepted_count"], 0)
        self.assertEqual(len(result["rejected"]), 2)
        self.assertIn("observation must be an object", result["rejected"][0]["reasons"])
        self.assertIn("observed_at must be YYYY-MM-DD", result["rejected"][1]["reasons"])

    def test_rejects_non_ascii_geo_and_non_positive_timeout(self):
        with patch("studio_bots.trend.urlopen") as mocked:
            with self.assertRaises(ValueError):
                fetch_google_trends("ĪE")
            with self.assertRaises(ValueError):
                fetch_google_trends("IE", timeout=0)
        mocked.assert_not_called()


if __name__ == "__main__":
    unittest.main()
