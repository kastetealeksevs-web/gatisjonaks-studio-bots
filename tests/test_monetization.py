import csv
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from studio_bots.monetization import read_ledger, reconcile_rows


class MonetizationBotTests(unittest.TestCase):
    def paid_row(self):
        return {
            "date": "2026-12-29", "channel": "Music", "source": "Ko-fi",
            "income_eur": "25", "gross_eur": "25", "platform_fee_eur": "1",
            "processor_fee_eur": "0.5", "cost_eur": "0", "note": "Paid",
            "payout_status": "cleared", "evidence_ref": "receipt-1",
        }

    def test_only_cleared_income_with_evidence_counts(self):
        pending = {
            "date": "2026-12-29", "channel": "Fun", "source": "Ko-fi",
            "income_eur": "25", "gross_eur": "25", "platform_fee_eur": "0",
            "processor_fee_eur": "0", "cost_eur": "0", "note": "Pending",
            "payout_status": "pending", "evidence_ref": "",
        }
        result = reconcile_rows([self.paid_row(), pending])
        self.assertEqual(result["verified_gross_income_eur"], 25.0)
        self.assertEqual(result["pending_or_unverified_gross_eur"], 25.0)
        self.assertEqual(result["verified_net_eur"], 23.5)

    def test_empty_ledger_reports_zero_verified_income(self):
        result = reconcile_rows([])
        self.assertEqual(result["verified_entries"], 0)
        self.assertEqual(result["verified_gross_income_eur"], 0.0)
        self.assertEqual(result["verified_net_eur"], 0.0)

    def test_rejects_bad_dates_amounts_and_duplicate_transactions(self):
        row = self.paid_row()
        duplicate = {**row, "transaction_id": "tx-1"}
        duplicate_copy = {**duplicate}
        invalid = {**row, "date": "not-a-date", "income_eur": "NaN"}
        result = reconcile_rows([duplicate, duplicate_copy, invalid])
        self.assertEqual(result["verified_entries"], 1)
        self.assertEqual(len(result["unverified_rows"]), 2)
        self.assertIn("duplicate", result["unverified_rows"][0]["reason"])

    def test_reads_csv_and_rejects_missing_columns(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "revenue.csv"
            with path.open("w", newline="", encoding="utf-8") as handle:
                writer = csv.DictWriter(handle, fieldnames=sorted(self.paid_row()))
                writer.writeheader()
                writer.writerow(self.paid_row())
            self.assertEqual(read_ledger(path)["verified_entries"], 1)
            path.write_text("date,income_eur\n2026-12-29,25\n", encoding="utf-8")
            with self.assertRaises(ValueError):
                read_ledger(path)


if __name__ == "__main__":
    unittest.main()
