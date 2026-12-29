import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from studio_bots.content import generate_caption, prepare_content_package


class ContentBotTests(unittest.TestCase):
    def test_prepares_normalized_metadata_without_publishing(self):
        item = {
            "id": "kid-1", "channel": "Gatisjonaks Kid", "title": " Stars ",
            "language": "lv", "status": "script_ready", "caption": "  A gentle story. ",
            "hashtags": ["#Kids", "Kids", "Stars"], "publish_approved": False,
        }
        result = prepare_content_package(item)
        self.assertEqual(result["title"], "Stars")
        self.assertEqual(result["hashtags"], ["Kids", "Stars"])
        self.assertEqual(result["publication_action"], "not_performed")

    def test_generates_localized_caption_for_all_channels_and_languages(self):
        channels = (
            "Gatisjonak Music", "Gatisjonaks Fun",
            "Gatisjonaks Kid", "Gatisjonaks Mechanic",
        )
        for channel in channels:
            for language in ("lv", "ru", "en"):
                with self.subTest(channel=channel, language=language):
                    caption = generate_caption({"channel": channel, "language": language, "title": "Test"})
                    self.assertIn("Test", caption)
                    self.assertGreater(len(caption), 20)

    def test_generates_caption_and_default_tags_when_missing(self):
        item = {
            "id": "kid-2", "channel": "Gatisjonaks Kid", "title": "Zvaigznes",
            "language": "lv", "status": "script_ready", "hashtags": [],
            "publish_approved": False,
        }
        result = prepare_content_package(item)
        self.assertIn("Zvaigznes", result["caption"])
        self.assertIn("GatisjonaksKid", result["hashtags"])
        self.assertIn("Pieaugušajiem", result["caption"])

    def test_rejects_unsupported_language_and_unknown_channel(self):
        with self.assertRaises(ValueError):
            generate_caption({"channel": "Gatisjonaks Kid", "language": "de", "title": "Test"})
        with self.assertRaises(ValueError):
            generate_caption({"channel": "Other", "language": "en", "title": "Test"})

    def test_rejects_unsupported_language_even_when_caption_is_supplied(self):
        item = {
            "id": "kid-3", "channel": "Gatisjonaks Kid", "title": "Stars",
            "language": "de", "status": "script_ready", "caption": "Ready caption",
            "hashtags": ["Kids"], "publish_approved": False,
        }
        with self.assertRaises(ValueError):
            prepare_content_package(item)

    def test_rejects_published_item_without_evidence(self):
        item = {
            "id": "fun-1", "channel": "Gatisjonaks Fun", "title": "Episode",
            "language": "lv", "status": "published", "caption": "Caption",
            "hashtags": ["Fun"], "publish_approved": True,
        }
        with self.assertRaises(ValueError):
            prepare_content_package(item)


if __name__ == "__main__":
    unittest.main()
