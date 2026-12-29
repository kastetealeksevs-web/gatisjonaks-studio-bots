from __future__ import annotations

import argparse
import json
import re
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


VALID_STATUSES = {"idea", "script_ready", "asset_ready", "qa_passed", "ready_to_publish", "published"}


def parse_language_codes(value: str) -> list[str]:
    normalized = str(value or "").strip().lower()
    codes = list(dict.fromkeys(re.findall(r"(?<![a-z])(lv|ru|en)(?![a-z])", normalized)))
    if not codes:
        raise ValueError("language must specify at least one supported code: lv, ru or en")
    return codes


def prepare_content_package(item: dict) -> dict:
    if not isinstance(item, dict):
        raise ValueError("Content item must be a JSON object")
    missing = sorted(REQUIRED - set(item))
    if missing:
        raise ValueError("Missing content fields: " + ", ".join(missing))
    channel = str(item["channel"]).strip()
    language = str(item["language"]).strip().lower()
    if channel not in CHANNEL_TAGS:
        raise ValueError("Unknown Studio channel: " + (channel or "(empty)"))
    languages = parse_language_codes(language)
    title = str(item["title"]).strip()
    content_id = str(item["id"]).strip()
    if not content_id:
        raise ValueError("Content id must not be empty")
    if not title:
        raise ValueError("Title must not be empty")
    status = str(item["status"]).strip()
    if status not in VALID_STATUSES:
        raise ValueError("Unsupported content status: " + (status or "(empty)"))
    captions_by_language = {
        code: generate_caption({**item, "channel": channel, "language": code, "title": title})
        for code in languages
    }
    supplied_caption = str(item.get("caption") or "").strip()
    caption = supplied_caption or captions_by_language[languages[0]]
    raw_tags = item.get("hashtags") or CHANNEL_TAGS[channel]
    if not isinstance(raw_tags, list):
        raise ValueError("hashtags must be a list")
    hashtags = []
    for tag in raw_tags:
        cleaned = str(tag).strip().lstrip("#")
        if cleaned and cleaned not in hashtags:
            hashtags.append(cleaned)
    if not hashtags:
        raise ValueError("At least one hashtag is required")
    if not isinstance(item["publish_approved"], bool):
        raise ValueError("publish_approved must be a boolean")
    if status == "published":
        platforms = item.get("published_platforms")
        urls = item.get("platform_urls")
        if not isinstance(platforms, list) or not platforms or not isinstance(urls, dict):
            raise ValueError("Published content requires platform names and permalink evidence")
        for platform in platforms:
            link = str(urls.get(platform, "")).strip()
            if not str(platform).strip() or not link.startswith("https://"):
                raise ValueError("Each published platform requires a public HTTPS permalink")
    return {
        "content_id": content_id,
        "channel": channel,
        "title": title,
        "language": language,
        "languages": languages,
        "caption": caption,
        "captions_by_language": captions_by_language,
        "hashtags": hashtags,
        "status": status,
        "publish_approved": item["publish_approved"],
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
