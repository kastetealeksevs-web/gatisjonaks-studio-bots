import sys
import unittest
from pathlib import Path
from decimal import Decimal

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from studio_bots.operations import summarize_revenue_rows


class RevenueSummaryTests(unittest.TestCase):
    def test_reconciles_gross_fees_costs_and_paid_state(self):
        result = summarize_revenue_rows([
            {
                "income_eur": "10.00",
                "gross_eur": "",
                "platform_fee_eur": "1.00",
                "processor_fee_eur": "0.35",
                "cost_eur": "0.50",
                "payout_status": "paid",
            }
        ])
        self.assertEqual(result["gross_income_eur"], 10.00)
        self.assertEqual(result["platform_fees_eur"], 1.00)
        self.assertEqual(result["processor_fees_eur"], 0.35)
        self.assertEqual(result["other_costs_eur"], 0.50)
        self.assertEqual(result["net_eur"], 8.15)
        self.assertEqual(result["payout_status_counts"], {"paid": 1})

    def test_empty_ledger_returns_zero_totals(self):
        result = summarize_revenue_rows([])
        self.assertEqual(result["entries"], 0)
        self.assertEqual(result["net_eur"], 0.00)


if __name__ == "__main__":
    unittest.main()
