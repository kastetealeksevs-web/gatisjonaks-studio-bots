import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from studio_bots.content import prepare_content_package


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
