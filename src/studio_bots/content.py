from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
QUEUE = ROOT / "data" / "content_queue.json"
REQUIRED = {"id", "channel", "title", "language", "status", "caption", "hashtags", "publish_approved"}


def prepare_content_package(item: dict) -> dict:
    missing = sorted(REQUIRED - set(item))
    if missing:
        raise ValueError("Missing content fields: " + ", ".join(missing))
    if not str(item["caption"]).strip():
        raise ValueError("Caption must not be empty")
    hashtags = []
    for tag in item.get("hashtags", []):
        cleaned = str(tag).strip().lstrip("#")
        if cleaned and cleaned not in hashtags:
            hashtags.append(cleaned)
    if not hashtags:
        raise ValueError("At least one hashtag is required")
    if item["status"] == "published" and not item.get("published_platforms"):
        raise ValueError("Published content requires platform evidence")
    return {
        "content_id": item["id"],
        "channel": item["channel"],
        "title": item["title"].strip(),
        "language": item["language"],
        "caption": item["caption"].strip(),
        "hashtags": hashtags,
        "status": item["status"],
        "publish_approved": item["publish_approved"] is True,
        "publication_action": "not_performed",
        "note": "Metadata package only. No account is accessed and nothing is published.",
    }


def package_from_queue(content_id: str) -> dict:
    data = json.loads(QUEUE.read_text(encoding="utf-8"))
    item = next((row for row in data.get("items", []) if row.get("id") == content_id), None)
    if item is None:
        raise KeyError(f"Unknown content id: {content_id}")
    return prepare_content_package(item)


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Prepare safe Studio content metadata without publishing")
    parser.add_argument("--id", required=True)
    args = parser.parse_args()
    print(json.dumps(package_from_queue(args.id), ensure_ascii=False, indent=2))
