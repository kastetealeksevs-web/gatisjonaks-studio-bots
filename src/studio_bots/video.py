from __future__ import annotations

import json
import shutil
import subprocess
from fractions import Fraction
from pathlib import Path


def validate_probe(probe: dict) -> dict:
    streams = probe.get("streams", [])
    video = next((s for s in streams if s.get("codec_type") == "video"), None)
    audio = next((s for s in streams if s.get("codec_type") == "audio"), None)
    errors = []
    if not video:
        return {"passed": False, "errors": ["No video stream found."]}
    width, height = int(video.get("width", 0)), int(video.get("height", 0))
    if width < 540 or height < 960:
        errors.append("Resolution must be at least 540x960.")
    if not height or abs((width / height) - (9 / 16)) > 0.02:
        errors.append("Video aspect ratio must be vertical 9:16.")
    try:
        fps = float(Fraction(str(video.get("avg_frame_rate", "0/1"))))
    except (ValueError, ZeroDivisionError):
        fps = 0.0
    if not 24 <= fps <= 60:
        errors.append("Frame rate must be between 24 and 60 fps.")
    try:
        duration = float(probe.get("format", {}).get("duration", 0))
    except (TypeError, ValueError):
        duration = 0.0
    if duration <= 0:
        errors.append("Video duration must be greater than zero.")
    if not audio:
        errors.append("Audio stream is missing.")
    return {
        "passed": not errors,
        "width": width,
        "height": height,
        "fps": round(fps, 3),
        "duration_seconds": round(duration, 3),
        "video_codec": video.get("codec_name"),
        "audio_codec": audio.get("codec_name") if audio else None,
        "errors": errors,
    }


def validate_file(path: Path) -> dict:
    ffprobe = shutil.which("ffprobe")
    if not ffprobe:
        return {"passed": False, "errors": ["ffprobe is not installed; no media validation performed."]}
    if not path.is_file() or path.stat().st_size == 0:
        return {"passed": False, "errors": ["File is missing or empty."]}
    result = subprocess.run(
        [ffprobe, "-v", "error", "-show_streams", "-show_format", "-of", "json", str(path)],
        capture_output=True, text=True, check=False,
    )
    if result.returncode:
        return {"passed": False, "errors": ["ffprobe could not parse the media file."]}
    return validate_probe(json.loads(result.stdout))


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Validate Studio vertical video technical requirements")
    parser.add_argument("--path", required=True)
    args = parser.parse_args()
    report = validate_file(Path(args.path).expanduser())
    print(json.dumps(report, ensure_ascii=False, indent=2))
    raise SystemExit(0 if report["passed"] else 1)
