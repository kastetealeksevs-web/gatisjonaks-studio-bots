from __future__ import annotations

import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
QUEUE = ROOT / "data" / "content_queue.json"
REQUIRED = {"id", "channel", "title", "language", "status", "hashtags", "publish_approved"}
CHANNEL_TAGS = {
    "Gatisjonak Music": ["GatisjonakMusic", "OriginalMusic"],
    "Gatisjonaks Fun": ["GatisjonaksFun", "Humor"],
    "Gatisjonaks Kid": ["GatisjonaksKid", "KidsAnimation"],
    "Gatisjonaks Mechanic": ["GatisjonaksMechanic", "AutoTips"],
}
LANGUAGE_NOTES = {
    "lv": {
        "Gatisjonak Music": "Klausies un atbalsti oriģinālmūziku.",
        "Gatisjonaks Fun": "Humors un izklaide vienā epizodē.",
        "Gatisjonaks Kid": "Pieaugušajiem: noskatieties kopā ar bērnu.",
        "Gatisjonaks Mechanic": "Pirms darba ievēro drošību un auto ražotāja norādes.",
    },
    "ru": {
        "Gatisjonak Music": "Слушайте и поддерживайте оригинальную музыку.",
        "Gatisjonaks Fun": "Юмор и развлечения в одном эпизоде.",
        "Gatisjonaks Kid": "Для взрослых: смотрите вместе с ребёнком.",
        "Gatisjonaks Mechanic": "Перед работой соблюдайте технику безопасности и рекомендации производителя.",
    },
    "en": {
        "Gatisjonak Music": "Listen and support original music.",
        "Gatisjonaks Fun": "Humour and entertainment in one episode.",
        "Gatisjonaks Kid": "For adults: watch together with your child.",
        "Gatisjonaks Mechanic": "Follow safety precautions and the vehicle manufacturer's guidance before working.",
    },
}


def generate_caption(item: dict) -> str:
    channel = str(item.get("channel", "")).strip()
    language = str(item.get("language", "")).strip().lower()
    title = str(item.get("title", "")).strip()
    if channel not in CHANNEL_TAGS:
        raise ValueError("Unknown Studio channel: " + (channel or "(empty)"))
    if language not in LANGUAGE_NOTES:
        raise ValueError("language must be lv, ru or en")
    if not title:
        raise ValueError("A title is required to generate a caption")
    summary = str(item.get("description", "")).strip()
    lead = {
        "lv": "Video tēma: ",
        "ru": "Тема видео: ",
        "en": "Video topic: ",
    }[language]
    pieces = [lead + title]
    if summary:
        pieces.append(summary)
    pieces.append(LANGUAGE_NOTES[language][channel])
    return " ".join(pieces)


def prepare_content_package(item: dict) -> dict:
    missing = sorted(REQUIRED - set(item))
    if missing:
        raise ValueError("Missing content fields: " + ", ".join(missing))
    channel = str(item["channel"]).strip()
    language = str(item["language"]).strip().lower()
    if channel not in CHANNEL_TAGS:
        raise ValueError("Unknown Studio channel: " + (channel or "(empty)"))
    if language not in LANGUAGE_NOTES:
        raise ValueError("language must be lv, ru or en")
    title = str(item["title"]).strip()
    if not title:
        raise ValueError("Title must not be empty")
    caption = str(item.get("caption") or "").strip() or generate_caption(item)
    raw_tags = item.get("hashtags") or CHANNEL_TAGS.get(str(item["channel"]).strip(), [])
    if not isinstance(raw_tags, list):
        raise ValueError("hashtags must be a list")
    hashtags = []
    for tag in raw_tags:
        cleaned = str(tag).strip().lstrip("#")
        if cleaned and cleaned not in hashtags:
            hashtags.append(cleaned)
    if not hashtags:
        raise ValueError("At least one hashtag is required")
    if item["status"] == "published" and not item.get("published_platforms"):
        raise ValueError("Published content requires platform evidence")
    return {
        "content_id": item["id"],
        "channel": channel,
        "title": title,
        "language": language,
        "caption": caption,
        "hashtags": hashtags,
        "status": item["status"],
        "publish_approved": item["publish_approved"] is True,
        "publication_action": "not_performed",
        "note": "Caption and metadata are generated only from supplied fields and channel templates. No account is accessed and nothing is published.",
    }


def package_from_queue(content_id: str) -> dict:
    data = json.loads(QUEUE.read_text(encoding="utf-8"))
    item = next((row for row in data.get("items", []) if row.get("id") == content_id), None)
    if item is None:
        raise KeyError(f"Unknown content id: {content_id}")
    return prepare_content_package(item)


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate safe Studio captions and metadata without publishing")
    parser.add_argument("--id", required=True)
    args = parser.parse_args()
    try:
        result = package_from_queue(args.id)
    except (OSError, UnicodeError, json.JSONDecodeError, KeyError, ValueError) as exc:
        parser.error(str(exc))
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
