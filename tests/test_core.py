import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

class StudioConfigTests(unittest.TestCase):
    def test_four_channels_are_defined(self):
        data = json.loads((ROOT / "config" / "channels.json").read_text(encoding="utf-8"))
        self.assertEqual(len(data["channels"]), 4)
        self.assertFalse(data["auto_publish"])

    def test_queue_has_unique_ids(self):
        data = json.loads((ROOT / "data" / "content_queue.json").read_text(encoding="utf-8"))
        ids = [item["id"] for item in data["items"]]
        self.assertEqual(len(ids), len(set(ids)))

class BotTeamTests(unittest.TestCase):
    def test_thirteen_modules_are_registered(self):
        import sys
        sys.path.insert(0, str(ROOT / "src"))
        from studio_bots.team import BOTS
        self.assertEqual(len(BOTS), 13)

    def test_bot_statuses_are_explicit(self):
        import sys
        sys.path.insert(0, str(ROOT / "src"))
        from studio_bots.team import BOTS
        self.assertTrue(all(bot[2] in {"working", "partial", "planned"} for bot in BOTS))

class OperationsTests(unittest.TestCase):
    def test_market_signal_template_has_required_sections(self):
        data = json.loads((ROOT / "data" / "market_signals.json").read_text(encoding="utf-8"))
        self.assertEqual(set(data), {"trends", "competitors", "experiments"})

    def test_revenue_ledger_has_expected_columns(self):
        import csv
        with (ROOT / "data" / "revenue.csv").open(newline="", encoding="utf-8") as handle:
            reader = csv.DictReader(handle)
            self.assertTrue({"date", "channel", "source", "income_eur", "cost_eur", "note"}.issubset(set(reader.fieldnames or [])))

if __name__ == "__main__":
    unittest.main()
