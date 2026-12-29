from __future__ import annotations

import csv
from decimal import Decimal, InvalidOperation
from pathlib import Path

REQUIRED = {"date", "channel", "source", "income_eur", "cost_eur", "note"}
CLEARED = {"cleared", "paid", "settled"}


def _amount(raw: str | None) -> Decimal:
    try:
        value = Decimal(raw or "0")
    except (InvalidOperation, TypeError):
        raise ValueError("invalid EUR amount")
    if not value.is_finite() or value < 0:
        raise ValueError("EUR amounts must be finite and non-negative")
    return value


def reconcile_rows(rows: list[dict[str, str]]) -> dict:
    verified_gross = pending_gross = platform_fees = processor_fees = costs = Decimal("0")
    verified_entries = pending_entries = 0
    unverified = []
    for line, row in enumerate(rows, start=2):
        missing = REQUIRED - set(row)
        if missing:
            unverified.append({"line": line, "reason": "missing columns: " + ", ".join(sorted(missing))})
            continue
        try:
            gross = _amount(row.get("gross_eur") or row.get("income_eur"))
            platform_fee = _amount(row.get("platform_fee_eur"))
            processor_fee = _amount(row.get("processor_fee_eur"))
            cost = _amount(row.get("cost_eur"))
        except ValueError as exc:
            unverified.append({"line": line, "reason": str(exc)})
            continue
        status = (row.get("payout_status") or "").strip().lower()
        evidence = (row.get("evidence_ref") or "").strip()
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
