from __future__ import annotations

import argparse
import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
QUEUE = ROOT / "data" / "content_queue.json"
CHANNELS = ROOT / "config" / "channels.json"
ACTIONABLE = {"idea", "script_ready", "asset_ready", "qa_passed", "ready_to_publish"}
ASSET_STATUSES = {"asset_ready", "qa_passed", "ready_to_publish"}
VALID_STATUSES = ACTIONABLE | {"published"}


def build_manager_snapshot(queue_data: dict, channels_data: dict) -> dict:
    if not isinstance(queue_data, dict) or not isinstance(channels_data, dict):
        raise ValueError("Queue and channel configuration must be JSON objects")
    items = queue_data.get("items", [])
    channels = channels_data.get("channels", [])
    if not isinstance(items, list) or not all(isinstance(item, dict) for item in items):
        raise ValueError("Queue items must be a list of objects")
    if not isinstance(channels, list) or not all(isinstance(channel, str) and channel.strip() for channel in channels):
        raise ValueError("Configured channels must be a list of non-empty strings")

    duplicate_channels = sorted(value for value, count in Counter(channels).items() if count > 1)
    invalid_statuses = [
        {"row": index, "id": str(item.get("id", "")).strip(), "status": str(item.get("status", "")).strip()}
        for index, item in enumerate(items, start=1)
        if str(item.get("status", "")).strip() not in VALID_STATUSES
    ]

    ids = [str(item.get("id", "")).strip() for item in items]
    counts = Counter(value for value in ids if value)
    duplicate_ids = sorted(value for value, count in counts.items() if count > 1)
    missing_required = [
        {"row": index, "missing": [field for field in ("id", "channel", "title", "status") if not str(item.get(field, "")).strip()]}
        for index, item in enumerate(items, start=1)
        if any(not str(item.get(field, "")).strip() for field in ("id", "channel", "title", "status"))
    ]
    unknown_channels = sorted({
        str(item.get("channel", "")).strip() or "(missing)"
        for item in items
        if str(item.get("channel", "")).strip() not in channels
    })
    by_channel = {}
    for channel in channels:
        rows = [item for item in items if item.get("channel") == channel]
        by_channel[channel] = {
            "queued": len(rows),
            "published": sum(item.get("status") == "published" for item in rows),
            "actionable": sum(item.get("status") in ACTIONABLE for item in rows),
            "missing_asset": [item.get("id") for item in rows if item.get("status") in ASSET_STATUSES and not item.get("asset_path")],
            "awaiting_approval": [item.get("id") for item in rows if item.get("status") == "ready_to_publish" and item.get("publish_approved") is not True],
        }
    next_items = [
        {"id": item.get("id"), "channel": item.get("channel"), "title": item.get("title"), "status": item.get("status")}
        for item in items if item.get("status") in ACTIONABLE
    ][:8]
    auto_publish = channels_data.get("auto_publish") is True
    health = "blocked" if duplicate_ids or unknown_channels or missing_required or invalid_statuses or duplicate_channels or not channels or auto_publish else "ok"
    return {
        "health": health,
        "queue_total": len(items),
        "duplicate_ids": duplicate_ids,
        "unknown_channels": unknown_channels,
        "duplicate_channels": duplicate_channels,
        "invalid_statuses": invalid_statuses,
        "missing_required_fields": missing_required,
        "by_channel": by_channel,
        "next_items": next_items,
        "readiness_blockers": {
            "missing_assets": sum(len(row["missing_asset"]) for row in by_channel.values()),
            "awaiting_owner_approval": sum(len(row["awaiting_approval"]) for row in by_channel.values()),
        },
        "auto_publish": auto_publish,
        "source_note": "Snapshot of the local Studio queue and channel configuration; it does not publish or infer asset existence.",
    }


def run(queue_path: Path = QUEUE, channels_path: Path = CHANNELS, output_path: Path | None = None) -> int:
    try:
        queue_data = json.loads(queue_path.read_text(encoding="utf-8"))
        channels_data = json.loads(channels_path.read_text(encoding="utf-8"))
        snapshot = build_manager_snapshot(queue_data, channels_data)
    except (OSError, UnicodeError, json.JSONDecodeError, ValueError) as exc:
        print(json.dumps({"health": "blocked", "error": str(exc)}, ensure_ascii=False, indent=2))
        return 2
    rendered = json.dumps(snapshot, ensure_ascii=False, indent=2)
    if output_path:
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(rendered + "\n", encoding="utf-8")
    print(rendered)
    return 1 if snapshot["health"] == "blocked" else 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Build a validated Studio queue and channel snapshot")
    parser.add_argument("--queue", default=str(QUEUE))
    parser.add_argument("--channels", default=str(CHANNELS))
    parser.add_argument("--output")
    args = parser.parse_args()
    output = Path(args.output).expanduser() if args.output else None
    return run(Path(args.queue).expanduser(), Path(args.channels).expanduser(), output)


if __name__ == "__main__":
    raise SystemExit(main())
