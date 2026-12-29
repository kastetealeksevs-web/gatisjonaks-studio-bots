from __future__ import annotations


def evaluate_quality_evidence(record: dict) -> dict:
    errors = []
    channel = record.get("channel", "")
    if not record.get("asset_path"):
        errors.append("asset_path is missing")
    if record.get("duration_seconds", 0) <= 0:
        errors.append("positive duration evidence is required")
    if record.get("width", 0) < 540 or record.get("height", 0) < 960:
        errors.append("minimum 540x960 resolution is required")
    width, height = record.get("width", 0), record.get("height", 0)
    if height and abs((width / height) - (9 / 16)) > 0.02:
        errors.append("vertical 9:16 aspect ratio is required")
    if not 24 <= record.get("fps", 0) <= 60:
        errors.append("frame rate must be 24–60 fps")
    if record.get("has_audio") is not True:
        errors.append("audio stream is not verified")
    if record.get("visual_qa") != "passed":
        errors.append("human visual QA is not passed")
    if record.get("audio_qa") != "passed":
        errors.append("human audio QA is not passed")
    if channel == "Gatisjonak Music" and record.get("rights_cleared") is not True:
        errors.append("Music rights clearance is missing")
    if channel == "Gatisjonaks Kid" and record.get("child_safety_review") != "passed":
        errors.append("Kid age-suitability/safety review is missing")
    if channel == "Gatisjonaks Mechanic" and record.get("technical_review") != "passed":
        errors.append("Mechanic technical safety review is missing")
    return {
        "passed": not errors,
        "channel": channel,
        "errors": errors,
        "publication_authorized": False,
        "note": "Quality evidence check only; this does not approve publication or replace human review.",
    }
