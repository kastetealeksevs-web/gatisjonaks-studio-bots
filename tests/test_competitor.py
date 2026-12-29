import json
import sys
import unittest
from datetime import date
from io import BytesIO
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from studio_bots.competitor import (
    audit_competitor_observations,
    fetch_scripthaul_uploads,
    fetch_youtube_uploads,
    fetch_ytdlp_uploads,
    resolve_youtube_channel_id,
)


class CompetitorBotTests(unittest.TestCase):
    def test_accepts_public_dated_observation(self):
        result = audit_competitor_observations([{
            "name": "Example Studio", "platform": "YouTube",
            "observation": "Public channel posted a new series trailer.",
            "source_url": "https://example.com/channel", "observed_at": "2026-12-10",
            "studio_channel": "Gatisjonaks Fun",
        }], today=date(2026, 12, 29))
        self.assertEqual(result["accepted_count"], 1)
        self.assertEqual(result["observations"][0]["freshness"], "recent")
        self.assertEqual(result["observations"][0]["studio_channel"], "Gatisjonaks Fun")

    def test_rejects_unsourced_observation(self):
        result = audit_competitor_observations([{
            "name": "Example Studio", "platform": "TikTok",
            "observation": "Unverified follower claim", "source_url": "",
            "observed_at": "2026-12-29",
        }], today=date(2026, 12, 29))
        self.assertEqual(result["accepted_count"], 0)
        self.assertIn("source_url must be a public HTTPS URL", result["rejected"][0]["reasons"])

    def test_resolves_youtube_handle_to_canonical_channel_id(self):
        channel_id = "UC" + "a" * 22
        page = f'<html><meta itemprop="channelId" content="{channel_id}"></html>'.encode()
        with patch("studio_bots.competitor.urlopen", return_value=BytesIO(page)):
            self.assertEqual(resolve_youtube_channel_id("@ExampleChannel"), channel_id)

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

    def test_resolves_handle_then_fetches_feed_and_preserves_channel_mapping(self):
        channel_id = "UC" + "b" * 22
        page = f'<html><meta itemprop="channelId" content="{channel_id}"></html>'.encode()
        feed = (
            '<feed xmlns="http://www.w3.org/2005/Atom" xmlns:yt="http://www.youtube.com/xml/schemas/2015">'
            '<entry><title>Garage tip</title><yt:videoId>garage123</yt:videoId>'
            '<published>2026-12-29T04:00:00+00:00</published></entry></feed>'
        ).encode()
        with patch("studio_bots.competitor.urlopen", side_effect=[BytesIO(page), BytesIO(feed)]):
            rows, errors = fetch_youtube_uploads([{
                "name": "Example Mechanic", "handle": "@ExampleMechanic",
                "studio_channel": "Gatisjonaks Mechanic",
            }])
        self.assertEqual(errors, [])
        self.assertEqual(rows[0]["studio_channel"], "Gatisjonaks Mechanic")


    def test_fetches_latest_uploads_from_scripthaul_with_free_key(self):
        channel_id = "UC" + "c" * 22
        payload = {
            "ok": True,
            "videos": [{
                "video_id": "video456",
                "title": "New workshop tip",
                "published_at": "2026-12-29T04:00:00Z",
                "url": "https://www.youtube.com/watch?v=video456",
            }],
        }
        with patch("studio_bots.competitor.urlopen", return_value=BytesIO(json.dumps(payload).encode())) as mocked:
            rows, errors = fetch_scripthaul_uploads([{
                "name": "Example Mechanic", "channel_id": channel_id,
                "studio_channel": "Gatisjonaks Mechanic",
            }], "free-test-key")
        self.assertEqual(errors, [])
        self.assertEqual(rows[0]["studio_channel"], "Gatisjonaks Mechanic")
        self.assertEqual(rows[0]["observed_at"], "2026-12-29")
        self.assertEqual(mocked.call_args.args[0].get_header("Authorization"), "Bearer free-test-key")

    def test_rejects_invalid_handle_without_network_request(self):
        with patch("studio_bots.competitor.urlopen") as mocked:
            rows, errors = fetch_youtube_uploads([{"name": "Example", "handle": "not a handle"}])
        self.assertEqual(rows, [])
        self.assertEqual(len(errors), 1)
        mocked.assert_not_called()


    def test_uses_free_ytdlp_fallback_when_public_rss_is_unavailable(self):
        channel_id = "UC" + "d" * 22
        output = json.dumps({
            "entries": [{
                "id": "video789",
                "title": "Latest free upload",
                "upload_date": "20261229",
            }],
        })
        completed = __import__("subprocess").CompletedProcess(
            args=["python", "-m", "yt_dlp"], returncode=0, stdout=output, stderr="",
        )
        with patch("studio_bots.competitor.urlopen", side_effect=OSError("HTTP 503")), \
             patch("studio_bots.competitor.subprocess.run", return_value=completed) as mocked:
            rows, errors = fetch_youtube_uploads([{
                "name": "Example Studio", "channel_id": channel_id,
                "studio_channel": "Gatisjonaks Fun",
            }])
        self.assertEqual(errors, [])
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["source_url"], "https://www.youtube.com/watch?v=video789")
        self.assertEqual(rows[0]["observed_at"], "2026-12-29")
        self.assertEqual(rows[0]["studio_channel"], "Gatisjonaks Fun")
        self.assertIn("-m", mocked.call_args.args[0])
        self.assertIn("yt_dlp", mocked.call_args.args[0])

    def test_rejects_malformed_competitor_rows_and_non_iso_dates(self):
        result = audit_competitor_observations([
            None,
            {
                "name": "Example", "platform": "YouTube",
                "observation": "Invalid compact date",
                "source_url": "https://example.com/channel",
                "observed_at": "20261229",
            },
        ], today=date(2026, 12, 29))
        self.assertEqual(result["accepted_count"], 0)
        self.assertEqual(len(result["rejected"]), 2)
        self.assertIn("observation must be an object", result["rejected"][0]["reasons"])
        self.assertIn("observed_at must be YYYY-MM-DD", result["rejected"][1]["reasons"])


    def test_keeps_latest_upload_when_yt_dlp_hides_publish_date(self):
        channel_id = "UC" + "e" * 22
        completed = __import__("subprocess").CompletedProcess(
            args=["python", "-m", "yt_dlp"], returncode=0,
            stdout=json.dumps({"entries": [{"id": "video987", "title": "Date hidden"}]}),
            stderr="",
        )
        with patch("studio_bots.competitor.subprocess.run", return_value=completed):
            rows, errors = fetch_ytdlp_uploads(
                [{"name": "Example", "channel_id": channel_id}],
                today=date(2026, 12, 29),
            )
        self.assertEqual(errors, [])
        self.assertEqual(rows[0]["date_basis"], "observed")
        self.assertEqual(rows[0]["observed_at"], "2026-12-29")
        audited = audit_competitor_observations(rows, today=date(2026, 12, 29))
        self.assertEqual(audited["observations"][0]["freshness"], "unknown_upload_age")
        self.assertIsNone(audited["observations"][0]["age_days"])

    def test_reports_empty_ytdlp_playlist_as_source_error(self):
        channel_id = "UC" + "f" * 22
        completed = __import__("subprocess").CompletedProcess(
            args=["python", "-m", "yt_dlp"], returncode=0,
            stdout=json.dumps({"entries": []}), stderr="",
        )
        with patch("studio_bots.competitor.subprocess.run", return_value=completed):
            rows, errors = fetch_ytdlp_uploads([{"name": "Empty", "channel_id": channel_id}])
        self.assertEqual(rows, [])
        self.assertIn("no public upload entries", errors[0]["reason"])


if __name__ == "__main__":
    unittest.main()
