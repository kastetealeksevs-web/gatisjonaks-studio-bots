from __future__ import annotations

import csv
import json
from collections import defaultdict
from datetime import date
from pathlib import Path

REQUIRED = {"date", "channel", "video_title", "views", "likes", "comments", "shares"}


def summarize_analytics(rows: list[dict[str, str]]) -> dict:
    by_channel = defaultdict(lambda: {"views": 0, "likes": 0, "comments": 0, "shares": 0, "videos": 0})
    by_day = defaultdict(int)
    video_rows = []
    rejected = []
    for line, row in enumerate(rows, start=2):
        missing = REQUIRED - set(row)
        errors = []
        if missing:
            rejected.append({"line": line, "reason": "missing columns: " + ", ".join(sorted(missing))})
            continue
        try:
            day = date.fromisoformat(row["date"].strip()).isoformat()
        except (ValueError, AttributeError):
            day = None
            errors.append("invalid date")
        metrics = {}
        for field in ("views", "likes", "comments", "shares"):
            try:
                value = int(row[field])
                if value < 0:
                    raise ValueError
                metrics[field] = value
            except (ValueError, TypeError):
                errors.append("invalid " + field)
        channel = row["channel"].strip()
        title = row["video_title"].strip()
        if not channel or not title:
            errors.append("channel and video_title are required")
        if errors:
            rejected.append({"line": line, "reason": ", ".join(errors)})
            continue
        bucket = by_channel[channel]
        for field, value in metrics.items():
            bucket[field] += value
        bucket["videos"] += 1
        by_day[day] += metrics["views"]
        video_rows.append({"channel": channel, "video_title": title, **metrics})
    top = sorted(video_rows, key=lambda x: x["views"], reverse=True)[:10]
    return {
        "accepted_rows": len(video_rows),
        "rejected_rows": rejected,
        "by_channel": dict(sorted(by_channel.items())),
        "daily_views": dict(sorted(by_day.items())),
        "top_videos": top,
        "source_note": "Only supplied platform-export CSV rows are used; no live ingestion or missing values are inferred.",
    }


def read_csv(path: Path) -> dict:
    with path.open(newline="", encoding="utf-8-sig") as handle:
        reader = csv.DictReader(handle)
        if not reader.fieldnames or not REQUIRED.issubset(set(reader.fieldnames)):
            raise ValueError("CSV must contain: " + ", ".join(sorted(REQUIRED)))
        return summarize_analytics(list(reader))


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Aggregate Studio analytics from exported platform CSV")
    parser.add_argument("--csv", required=True)
    args = parser.parse_args()
    path = Path(args.csv).expanduser()
    if not path.is_file():
        parser.error(f"CSV file not found: {path}")
    try:
        result = read_csv(path)
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    print(json.dumps(result, ensure_ascii=False, indent=2))
    raise SystemExit(1 if result["rejected_rows"] else 0)
