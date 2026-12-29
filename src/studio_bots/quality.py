from __future__ import annotations

import argparse
import json
import math
from pathlib import Path

from studio_bots.video import validate_file

CHANNELS = {
    "Gatisjonak Music",
    "Gatisjonaks Fun",
    "Gatisjonaks Kid",
    "Gatisjonaks Mechanic",
}


def evaluate_quality_evidence(record: dict) -> dict:
    errors = []
    channel = str(record.get("channel", "")).strip()
    if channel not in CHANNELS:
        errors.append("a known Studio channel is required")
    asset_path = str(record.get("asset_path", "")).strip()
    if not asset_path:
        errors.append("asset_path is missing")
    elif Path(asset_path).is_absolute() or ".." in Path(asset_path).parts:
        errors.append("asset_path must be repository-relative")

    def number(field: str) -> float:
        try:
            value = float(record.get(field, 0))
            return value if math.isfinite(value) else 0.0
        except (TypeError, ValueError):
            return 0.0

    duration = number("duration_seconds")
    width, height = int(number("width")), int(number("height"))
    fps = number("fps")
    if duration <= 0:
        errors.append("positive duration evidence is required")
    if width < 540 or height < 960:
        errors.append("minimum 540x960 resolution is required")
    if not height or abs((width / height) - (9 / 16)) > 0.02:
        errors.append("vertical 9:16 aspect ratio is required")
    if not 24 <= fps <= 60:
        errors.append("frame rate must be 24–60 fps")
    if record.get("has_audio") is not True:
        errors.append("audio stream is not verified")
    if record.get("visual_qa") != "passed" or not str(record.get("visual_evidence_ref", "")).strip():
        errors.append("human visual QA and its evidence reference are required")
    if record.get("audio_qa") != "passed" or not str(record.get("audio_evidence_ref", "")).strip():
        errors.append("human audio QA and its evidence reference are required")
    if channel == "Gatisjonak Music" and (
        record.get("rights_cleared") is not True or not str(record.get("rights_evidence_ref", "")).strip()
    ):
        errors.append("Music rights clearance evidence is missing")
    if channel == "Gatisjonaks Kid" and (
        record.get("child_safety_review") != "passed" or not str(record.get("child_safety_evidence_ref", "")).strip()
    ):
        errors.append("Kid age-suitability/safety review evidence is missing")
    if channel == "Gatisjonaks Mechanic" and (
        record.get("technical_review") != "passed" or not str(record.get("technical_evidence_ref", "")).strip()
    ):
        errors.append("Mechanic technical safety review evidence is missing")
    return {
        "passed": not errors,
        "channel": channel,
        "errors": errors,
        "publication_authorized": False,
        "note": "Quality evidence check only; this does not approve publication or replace human review.",
    }


def evaluate_asset_quality(record: dict, root: Path) -> dict:
    asset_value = str(record.get("asset_path", "")).strip()
    if not asset_value or Path(asset_value).is_absolute() or ".." in Path(asset_value).parts:
        return {
            "passed": False,
            "technical": {"passed": False, "errors": ["A safe repository-relative asset_path is required."]},
            "quality": evaluate_quality_evidence(record),
        }
    base = root.resolve()
    asset = (base / asset_value).resolve()
    if not asset.is_relative_to(base):
        return {
            "passed": False,
            "technical": {"passed": False, "errors": ["Asset path escapes the approved root."]},
            "quality": evaluate_quality_evidence(record),
        }
    technical = validate_file(asset)
    merged = {
        **record,
        "asset_path": asset_value,
        "duration_seconds": technical.get("duration_seconds", 0),
        "width": technical.get("width", 0),
        "height": technical.get("height", 0),
        "fps": technical.get("fps", 0),
        "has_audio": bool(technical.get("audio_codec")),
    }
    quality = evaluate_quality_evidence(merged)
    errors = list(quality["errors"])
    if not technical.get("passed"):
        errors.extend(technical.get("errors", ["Technical media validation failed."]))
    quality["errors"] = errors
    quality["passed"] = quality["passed"] and technical.get("passed") is True
    return {"passed": quality["passed"], "technical": technical, "quality": quality}


def main() -> int:
    parser = argparse.ArgumentParser(description="Run technical and human-evidence QA on a Studio media asset")
    parser.add_argument("--evidence-json", required=True, help="JSON file containing asset_path, channel and review evidence")
    parser.add_argument("--root", default=".", help="Approved asset root")
    args = parser.parse_args()
    try:
        record = json.loads(Path(args.evidence_json).expanduser().read_text(encoding="utf-8"))
        if not isinstance(record, dict):
            raise ValueError("Evidence JSON must contain an object")
        report = evaluate_asset_quality(record, Path(args.root).expanduser())
    except (OSError, UnicodeError, json.JSONDecodeError, ValueError) as exc:
        parser.error(str(exc))
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0 if report["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
