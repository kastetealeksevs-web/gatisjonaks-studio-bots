from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CHANNELS = {
    "Gatisjonak Music": ("first-3-seconds hook", "average_view_percentage"),
    "Gatisjonaks Fun": ("cold-open character moment", "average_view_percentage"),
    "Gatisjonaks Kid": ("clear visual action with gentle narration", "average_view_percentage"),
    "Gatisjonaks Mechanic": ("show the practical result before the explanation", "average_view_percentage"),
}
REQUIRED = {"channel", "video_count", "avg_views", "avg_view_percentage"}


def plan_experiments(rows: list[dict[str, str]]) -> dict:
    by_channel = {row.get("channel", "").strip(): row for row in rows}
    plans = []
    for channel, (creative_variable, metric) in CHANNELS.items():
        row = by_channel.get(channel)
        if not row:
            plans.append({"channel": channel, "status": "needs_baseline", "required_input": sorted(REQUIRED)})
            continue
        try:
            count = int(row["video_count"])
            views = float(row["avg_views"])
            retention = float(row["avg_view_percentage"])
            if count < 1 or views < 0 or not 0 <= retention <= 100:
                raise ValueError
        except (KeyError, TypeError, ValueError):
            plans.append({"channel": channel, "status": "invalid_baseline", "required_input": sorted(REQUIRED)})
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
        "plans": plans,
        "source_note": "Plans are hypotheses based on supplied baseline data; no live analytics or experiment execution is claimed.",
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Create measurable zero-cost Studio growth experiments")
    parser.add_argument("--csv", required=True, help="CSV with channel,video_count,avg_views,avg_view_percentage")
    args = parser.parse_args()
    path = Path(args.csv).expanduser()
    if not path.is_file():
        parser.error(f"Baseline CSV not found: {path}")
    with path.open(newline="", encoding="utf-8-sig") as handle:
        reader = csv.DictReader(handle)
        if not reader.fieldnames or not REQUIRED.issubset(set(reader.fieldnames)):
            parser.error("CSV must contain: " + ",".join(sorted(REQUIRED)))
        result = plan_experiments(list(reader))
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
