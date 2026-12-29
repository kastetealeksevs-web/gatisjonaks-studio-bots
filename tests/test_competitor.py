import sys
import unittest
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from studio_bots.competitor import audit_competitor_observations


class CompetitorBotTests(unittest.TestCase):
    def test_accepts_public_dated_observation(self):
        result = audit_competitor_observations([{
            "name": "Example Studio",
            "platform": "YouTube",
            "observation": "Public channel posted a new series trailer.",
            "source_url": "https://example.com/channel",
            "observed_at": "2026-12-10",
        }], today=date(2026, 12, 29))
        self.assertEqual(result["accepted_count"], 1)
        self.assertEqual(result["observations"][0]["freshness"], "recent")

    def test_rejects_unsourced_observation(self):
        result = audit_competitor_observations([{
            "name": "Example Studio",
            "platform": "TikTok",
            "observation": "Unverified follower claim",
            "source_url": "",
            "observed_at": "2026-12-29",
        }], today=date(2026, 12, 29))
        self.assertEqual(result["accepted_count"], 0)
        self.assertIn("source_url must be a public HTTPS URL", result["rejected"][0]["reasons"])


if __name__ == "__main__":
    unittest.main()
