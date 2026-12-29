from __future__ import annotations

import argparse
import csv
import json
from decimal import Decimal, InvalidOperation
from pathlib import Path
from typing import Iterable

NUMERIC_FIELDS = ("views", "likes", "comments", "shares")
REQUIRED_FIELDS = {"video_title", *NUMERIC_FIELDS}


def summarize_rows(rows: Iterable[dict[str, str]]) -> dict:
    totals = {field: 0 for field in NUMERIC_FIELDS}
    accepted = 0
    rejected = []
    for line_number, row in enumerate(rows, start=2):
        missing = REQUIRED_FIELDS - set(row)
        if missing:
            rejected.append({"line": line_number, "reason": "missing columns: " + ", ".join(sorted(missing))})
            continue
        parsed = {}
        errors = []
        for field in NUMERIC_FIELDS:
            raw = (row.get(field) or "").strip()
            try:
                value = Decimal(raw)
                if not value.is_finite() or value < 0 or value != value.to_integral_value():
                    raise InvalidOperation
                parsed[field] = int(value)
            except (InvalidOperation, ValueError):
                errors.append(field)
        if errors:
            rejected.append({"line": line_number, "reason": "invalid non-negative numeric value(s): " + ", ".join(errors)})
            continue
        for field, value in parsed.items():
            totals[field] += value
        accepted += 1
    interactions = totals["likes"] + totals["comments"] + totals["shares"]
    return {
        "accepted_rows": accepted,
        "rejected_rows": rejected,
        **totals,
        "interactions": interactions,
        "engagement_rate": round(interactions / totals["views"], 4) if totals["views"] else 0.0,
        "source_note": "CSV rows only; no live platform API ingestion is claimed.",
    }


def read_csv(path: Path) -> dict:
    with path.open(newline="", encoding="utf-8-sig") as handle:
        reader = csv.DictReader(handle)
        if not reader.fieldnames or not REQUIRED_FIELDS.issubset(set(reader.fieldnames)):
            raise ValueError("CSV must contain columns: " + ", ".join(sorted(REQUIRED_FIELDS)))
        return summarize_rows(reader)


def main() -> int:
    parser = argparse.ArgumentParser(description="Aggregate verified Studio video analytics from a CSV export")
    parser.add_argument("--csv", required=True, help="Path to a platform-exported CSV file")
    args = parser.parse_args()
    path = Path(args.csv).expanduser()
    if not path.is_file():
        parser.error(f"CSV file not found: {path}")
    try:
        result = read_csv(path)
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 1 if result["rejected_rows"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
