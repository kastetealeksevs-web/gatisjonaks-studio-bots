import sys
import unittest
from datetime import date
from io import BytesIO
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from studio_bots.competitor import audit_competitor_observations, fetch_youtube_uploads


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

    def test_fetches_public_youtube_uploads_from_atom_feed(self):
        channel_id = "UC" + "a" * 22
        payload = (
            '<feed xmlns="http://www.w3.org/2005/Atom" xmlns:yt="http://www.youtube.com/xml/schemas/2015">'
            '<entry><title>New episode</title><yt:videoId>video123</yt:videoId>'
            '<published>2026-12-29T04:00:00+00:00</published></entry></feed>'
        ).encode()
        with patch("studio_bots.competitor.urlopen", return_value=BytesIO(payload)) as mocked:
            rows, errors = fetch_youtube_uploads([{"name": "Example", "channel_id": channel_id}])
        self.assertEqual(errors, [])
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["observation"], "New public video: New episode")
        self.assertEqual(rows[0]["source_url"], "https://www.youtube.com/watch?v=video123")
        self.assertIn(channel_id, mocked.call_args.args[0].full_url)

    def test_rejects_invalid_channel_id_without_network_request(self):
        with patch("studio_bots.competitor.urlopen") as mocked:
            rows, errors = fetch_youtube_uploads([{"name": "Example", "channel_id": "not-an-id"}])
        self.assertEqual(rows, [])
        self.assertEqual(len(errors), 1)
        mocked.assert_not_called()


if __name__ == "__main__":
    unittest.main()
