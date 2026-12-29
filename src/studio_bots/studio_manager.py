from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
QUEUE = ROOT / "data" / "content_queue.json"
CHANNELS = ROOT / "config" / "channels.json"
ACTIONABLE = {"idea", "script_ready", "asset_ready", "qa_passed", "ready_to_publish"}


def build_manager_snapshot(queue_data: dict, channels_data: dict) -> dict:
    items = queue_data.get("items", [])
    channels = channels_data.get("channels", [])
    ids = [item.get("id") for item in items]
    duplicate_ids = sorted({item_id for item_id in ids if ids.count(item_id) > 1 and item_id})
    by_channel = {}
    for channel in channels:
        rows = [item for item in items if item.get("channel") == channel]
        by_channel[channel] = {
            "queued": len(rows),
            "published": sum(item.get("status") == "published" for item in rows),
            "actionable": sum(item.get("status") in ACTIONABLE for item in rows),
            "missing_asset": [item.get("id") for item in rows if item.get("status") in {"asset_ready", "qa_passed", "ready_to_publish"} and not item.get("asset_path")],
            "awaiting_approval": [item.get("id") for item in rows if item.get("status") == "ready_to_publish" and not item.get("publish_approved")],
        }
    unknown_channels = sorted({item.get("channel") for item in items if item.get("channel") not in channels})
    return {
        "queue_total": len(items),
        "duplicate_ids": duplicate_ids,
        "unknown_channels": unknown_channels,
        "by_channel": by_channel,
        "next_items": [
            {"id": item.get("id"), "channel": item.get("channel"), "title": item.get("title"), "status": item.get("status")}
            for item in items if item.get("status") in ACTIONABLE
        ][:8],
        "auto_publish": bool(channels_data.get("auto_publish", False)),
    }


def run() -> int:
    queue_data = json.loads(QUEUE.read_text(encoding="utf-8"))
    channels_data = json.loads(CHANNELS.read_text(encoding="utf-8"))
    snapshot = build_manager_snapshot(queue_data, channels_data)
    print(json.dumps(snapshot, ensure_ascii=False, indent=2))
    return 1 if snapshot["duplicate_ids"] or snapshot["unknown_channels"] else 0


if __name__ == "__main__":
    raise SystemExit(run())
