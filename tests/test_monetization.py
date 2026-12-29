import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from studio_bots.monetization import reconcile_rows


class MonetizationBotTests(unittest.TestCase):
    def test_only_cleared_income_with_evidence_counts(self):
        result = reconcile_rows([
            {"date": "2026-12-29", "channel": "Music", "source": "Ko-fi", "income_eur": "25", "gross_eur": "25", "platform_fee_eur": "1", "processor_fee_eur": "0.5", "cost_eur": "0", "note": "Paid", "payout_status": "cleared", "evidence_ref": "receipt-1"},
            {"date": "2026-12-29", "channel": "Fun", "source": "Ko-fi", "income_eur": "25", "gross_eur": "25", "platform_fee_eur": "0", "processor_fee_eur": "0", "cost_eur": "0", "note": "Pending", "payout_status": "pending", "evidence_ref": ""},
        ])
        self.assertEqual(result["verified_gross_income_eur"], 25.0)
        self.assertEqual(result["pending_or_unverified_gross_eur"], 25.0)
        self.assertEqual(result["verified_net_eur"], 23.5)

    def test_empty_ledger_reports_zero_verified_income(self):
        result = reconcile_rows([])
        self.assertEqual(result["verified_entries"], 0)
        self.assertEqual(result["verified_gross_income_eur"], 0.0)
        self.assertEqual(result["verified_net_eur"], 0.0)


if __name__ == "__main__":
    unittest.main()
