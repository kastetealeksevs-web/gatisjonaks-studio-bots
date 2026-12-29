from __future__ import annotations

import argparse
import csv
import json
from collections import defaultdict
from datetime import date
from pathlib import Path

REQUIRED = {"date", "channel", "video_title", "views", "likes", "comments", "shares"}
METRICS = ("views", "likes", "comments", "shares")


def summarize_analytics(rows: list[dict[str, str]]) -> dict:
    by_channel = defaultdict(lambda: {"views": 0, "likes": 0, "comments": 0, "shares": 0, "videos": 0})
    by_day = defaultdict(int)
    video_rows = []
    rejected = []
    seen = set()
    totals = {field: 0 for field in METRICS}
    for line, row in enumerate(rows, start=2):
        missing = REQUIRED - set(row)
        if missing:
            rejected.append({"line": line, "reason": "missing columns: " + ", ".join(sorted(missing))})
            continue
        errors = []
        try:
            day = date.fromisoformat(str(row.get("date") or "").strip()).isoformat()
        except ValueError:
            day = None
            errors.append("invalid date")
        metrics = {}
        for field in METRICS:
            try:
                raw = str(row.get(field) or "").strip()
                value = int(raw)
                if value < 0:
                    raise ValueError
                metrics[field] = value
            except (ValueError, TypeError):
                errors.append("invalid " + field)
        channel = str(row.get("channel") or "").strip()
        title = str(row.get("video_title") or "").strip()
        if not channel or not title:
            errors.append("channel and video_title are required")
        if errors:
            rejected.append({"line": line, "reason": ", ".join(errors)})
            continue
        identity = (day, channel, title)
        if identity in seen:
            rejected.append({"line": line, "reason": "duplicate date/channel/video_title row"})
            continue
        seen.add(identity)
        bucket = by_channel[channel]
        for field, value in metrics.items():
            bucket[field] += value
            totals[field] += value
        bucket["videos"] += 1
        by_day[day] += metrics["views"]
        video_rows.append({"date": day, "channel": channel, "video_title": title, **metrics})
    top = sorted(video_rows, key=lambda x: (x["views"], x["date"], x["video_title"]), reverse=True)[:10]
    return {
        "accepted_rows": len(video_rows),
        "rejected_rows": rejected,
        "totals": totals,
        "by_channel": dict(sorted(by_channel.items())),
        "daily_views": dict(sorted(by_day.items())),
        "top_videos": top,
        "source_note": "Only supplied platform-export CSV rows are used; duplicate rows and invalid metrics are rejected. No live ingestion or missing values are inferred.",
    }


def read_csv(path: Path) -> dict:
    with path.open(newline="", encoding="utf-8-sig") as handle:
        reader = csv.DictReader(handle)
        if not reader.fieldnames or not REQUIRED.issubset(set(reader.fieldnames)):
            raise ValueError("CSV must contain: " + ", ".join(sorted(REQUIRED)))
        return summarize_analytics(list(reader))


def main() -> int:
    parser = argparse.ArgumentParser(description="Aggregate Studio analytics from exported platform CSV")
    parser.add_argument("--csv", required=True)
    parser.add_argument("--output", help="Optional JSON report path")
    args = parser.parse_args()
    path = Path(args.csv).expanduser()
    if not path.is_file():
        parser.error(f"CSV file not found: {path}")
    try:
        result = read_csv(path)
    except (OSError, UnicodeError, csv.Error, ValueError) as exc:
        parser.error(str(exc))
    rendered = json.dumps(result, ensure_ascii=False, indent=2)
    if args.output:
        destination = Path(args.output).expanduser()
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_text(rendered + "\n", encoding="utf-8")
    print(rendered)
    return 1 if result["rejected_rows"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
