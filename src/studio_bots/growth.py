from __future__ import annotations

import argparse
import csv
import json
import math
from pathlib import Path

CHANNELS = {
    "Gatisjonak Music": ("first-3-seconds hook", "average_view_percentage"),
    "Gatisjonaks Fun": ("cold-open character moment", "average_view_percentage"),
    "Gatisjonaks Kid": ("clear visual action with gentle narration", "average_view_percentage"),
    "Gatisjonaks Mechanic": ("show the practical result before the explanation", "average_view_percentage"),
}
REQUIRED = {"channel", "video_count", "avg_views", "avg_view_percentage"}


def plan_experiments(rows: list[dict[str, str]]) -> dict:
    grouped: dict[str, list[dict[str, str]]] = {}
    rejected_rows = []
    for index, row in enumerate(rows, start=1):
        if not isinstance(row, dict):
            rejected_rows.append({"row": index, "reason": "baseline row must be an object"})
            continue
        channel = str(row.get("channel", "")).strip()
        if channel not in CHANNELS:
            rejected_rows.append({
                "row": index,
                "channel": channel,
                "reason": "channel is missing or is not one of the four configured Studio channels",
            })
            continue
        grouped.setdefault(channel, []).append(row)
    plans = []
    for channel, (creative_variable, metric) in CHANNELS.items():
        matches = grouped.get(channel, [])
        if not matches:
            plans.append({"channel": channel, "status": "needs_baseline", "required_input": sorted(REQUIRED)})
            continue
        if len(matches) != 1:
            plans.append({"channel": channel, "status": "invalid_baseline", "reason": "duplicate channel rows; provide exactly one baseline row", "required_input": sorted(REQUIRED)})
            continue
        row = matches[0]
        try:
            count = int(row["video_count"])
            views = float(row["avg_views"])
            retention = float(row["avg_view_percentage"])
            if count < 1 or not math.isfinite(views) or views < 0 or not math.isfinite(retention) or not 0 <= retention <= 100:
                raise ValueError
        except (KeyError, TypeError, ValueError):
            plans.append({"channel": channel, "status": "invalid_baseline", "reason": "baseline values must be finite; video_count >= 1, avg_views >= 0 and retention between 0 and 100", "required_input": sorted(REQUIRED)})
            continue
        plans.append({
            "channel": channel,
            "status": "ready_for_owner_review",
            "baseline_video_count": count,
            "baseline_avg_views": round(views, 2),
            "baseline_avg_view_percentage": round(retention, 2),
            "test_variable": creative_variable,
            "primary_metric": metric,
            "test_design": "Compare the next 3 comparable original uploads with the previous 3 comparable uploads over a 7-day observation window.",
            "decision_rule": "Treat a 10% relative improvement in average view percentage as a hypothesis threshold, not a forecast. Keep the change only if the comparison is based on comparable formats and sufficient observations.",
            "guardrails": "No paid promotion, fake engagement, child-directed purchase prompts or automatic publishing. Record actual results only.",
        })
    return {
        "experiment_count": len(plans),
        "ready_for_review": sum(p["status"] == "ready_for_owner_review" for p in plans),
        "needs_baseline": sum(p["status"] == "needs_baseline" for p in plans),
        "invalid_baseline": sum(p["status"] == "invalid_baseline" for p in plans),
        "rejected_count": len(rejected_rows),
        "rejected_rows": rejected_rows,
        "plans": plans,
        "source_note": "Plans are hypotheses based only on supplied baseline data; no live analytics or experiment execution is claimed.",
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Create measurable zero-cost Studio growth experiments")
    parser.add_argument("--csv", required=True, help="CSV with channel,video_count,avg_views,avg_view_percentage")
    parser.add_argument("--output", help="Optional JSON report path")
    args = parser.parse_args()
    path = Path(args.csv).expanduser()
    if not path.is_file():
        parser.error(f"Baseline CSV not found: {path}")
    try:
        with path.open(newline="", encoding="utf-8-sig") as handle:
            reader = csv.DictReader(handle)
            if not reader.fieldnames or not REQUIRED.issubset(set(reader.fieldnames)):
                parser.error("CSV must contain: " + ",".join(sorted(REQUIRED)))
            result = plan_experiments(list(reader))
    except (OSError, UnicodeError, csv.Error) as exc:
        parser.error(f"Could not read baseline CSV: {exc}")
    rendered = json.dumps(result, ensure_ascii=False, indent=2)
    if args.output:
        destination = Path(args.output).expanduser()
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_text(rendered + "\n", encoding="utf-8")
    print(rendered)
    return 0 if result["invalid_baseline"] == 0 and result["rejected_count"] == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
