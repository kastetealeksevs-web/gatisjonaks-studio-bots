from __future__ import annotations

import argparse
import csv
import json
from datetime import date
from decimal import Decimal, InvalidOperation
from pathlib import Path

REQUIRED = {"date", "channel", "source", "income_eur", "cost_eur", "note"}
CLEARED = {"cleared", "paid", "settled"}


def _amount(raw: str | None, *, allow_blank: bool = True) -> Decimal:
    if raw is None or str(raw).strip() == "":
        if allow_blank:
            return Decimal("0")
        raise ValueError("EUR amount is required")
    try:
        value = Decimal(str(raw).strip())
    except (InvalidOperation, TypeError):
        raise ValueError("invalid EUR amount")
    if not value.is_finite() or value < 0:
        raise ValueError("EUR amounts must be finite and non-negative")
    return value


def reconcile_rows(rows: list[dict[str, str]]) -> dict:
    verified_gross = pending_gross = platform_fees = processor_fees = costs = Decimal("0")
    verified_entries = pending_entries = 0
    unverified = []
    seen = set()
    for line, row in enumerate(rows, start=2):
        missing = REQUIRED - set(row)
        if missing:
            unverified.append({"line": line, "reason": "missing columns: " + ", ".join(sorted(missing))})
            continue
        try:
            date.fromisoformat(str(row.get("date") or "").strip())
            channel = str(row.get("channel") or "").strip()
            source = str(row.get("source") or "").strip()
            note = str(row.get("note") or "").strip()
            if not channel or not source or not note:
                raise ValueError("channel, source and note are required")
            gross_raw = row.get("gross_eur") or row.get("income_eur")
            gross = _amount(gross_raw, allow_blank=False)
            platform_fee = _amount(row.get("platform_fee_eur"))
            processor_fee = _amount(row.get("processor_fee_eur"))
            cost = _amount(row.get("cost_eur"), allow_blank=False)
        except (ValueError, TypeError) as exc:
            unverified.append({"line": line, "reason": str(exc) if str(exc) else "invalid ledger row"})
            continue
        transaction_id = str(row.get("transaction_id") or "").strip()
        identity = ("id", transaction_id) if transaction_id else (
            "row", str(row.get("date")), channel, source, str(gross), note
        )
        if identity in seen:
            unverified.append({"line": line, "reason": "duplicate transaction/ledger row"})
            continue
        seen.add(identity)
        status = str(row.get("payout_status") or "").strip().lower()
        evidence = str(row.get("evidence_ref") or "").strip()
        if status in CLEARED and evidence:
            verified_gross += gross
            platform_fees += platform_fee
            processor_fees += processor_fee
            costs += cost
            verified_entries += 1
        else:
            pending_gross += gross
            pending_entries += 1
            unverified.append({
                "line": line,
                "reason": "payment is not verified as cleared with evidence_ref",
            })
    net = verified_gross - platform_fees - processor_fees - costs
    return {
        "verified_entries": verified_entries,
        "pending_entries": pending_entries,
        "verified_gross_income_eur": round(float(verified_gross), 2),
        "pending_or_unverified_gross_eur": round(float(pending_gross), 2),
        "platform_fees_eur": round(float(platform_fees), 2),
        "processor_fees_eur": round(float(processor_fees), 2),
        "verified_costs_eur": round(float(costs), 2),
        "verified_net_eur": round(float(net), 2),
        "unverified_rows": unverified,
        "note": "Only cleared payments with an evidence reference count as verified revenue. This module does not create payments or infer income.",
    }


def read_ledger(path: Path) -> dict:
    with path.open(newline="", encoding="utf-8-sig") as handle:
        reader = csv.DictReader(handle)
        if not reader.fieldnames or not REQUIRED.issubset(set(reader.fieldnames)):
            raise ValueError("Revenue ledger is missing required columns.")
        return reconcile_rows(list(reader))


def main() -> int:
    parser = argparse.ArgumentParser(description="Reconcile Studio income and costs from an evidence-backed CSV ledger")
    parser.add_argument("--csv", required=True, help="Revenue ledger CSV")
    parser.add_argument("--output", help="Optional JSON report path")
    args = parser.parse_args()
    path = Path(args.csv).expanduser()
    if not path.is_file():
        parser.error(f"Revenue ledger not found: {path}")
    try:
        result = read_ledger(path)
    except (OSError, UnicodeError, csv.Error, ValueError) as exc:
        parser.error(str(exc))
    rendered = json.dumps(result, ensure_ascii=False, indent=2)
    if args.output:
        destination = Path(args.output).expanduser()
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_text(rendered + "\n", encoding="utf-8")
    print(rendered)
    return 1 if result["unverified_rows"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
