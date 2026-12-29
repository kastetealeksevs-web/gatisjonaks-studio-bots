from __future__ import annotations

import argparse
import json
import math
import shutil
import subprocess
from fractions import Fraction
from pathlib import Path


def validate_probe(probe: dict) -> dict:
    if not isinstance(probe, dict):
        return {"passed": False, "errors": ["ffprobe output must be a JSON object."]}
    streams = probe.get("streams")
    if not isinstance(streams, list):
        return {"passed": False, "errors": ["ffprobe output is missing a streams list."]}
    video = next((s for s in streams if isinstance(s, dict) and s.get("codec_type") == "video"), None)
    audio = next((s for s in streams if isinstance(s, dict) and s.get("codec_type") == "audio"), None)
    errors = []
    if not video:
        return {"passed": False, "errors": ["No video stream found."]}
    try:
        width, height = int(video.get("width", 0)), int(video.get("height", 0))
    except (TypeError, ValueError):
        width, height = 0, 0
        errors.append("Video dimensions are invalid.")
    if width < 540 or height < 960:
        errors.append("Resolution must be at least 540x960.")
    if not height or abs((width / height) - (9 / 16)) > 0.02:
        errors.append("Video aspect ratio must be vertical 9:16.")
    fps = 0.0
    for rate_field in ("avg_frame_rate", "r_frame_rate"):
        try:
            candidate = float(Fraction(str(video.get(rate_field, "0/1"))))
        except (ValueError, ZeroDivisionError, TypeError):
            candidate = 0.0
        if math.isfinite(candidate) and candidate > 0:
            fps = candidate
            break
    if not math.isfinite(fps) or not 24 <= fps <= 60:
        errors.append("Frame rate must be between 24 and 60 fps.")
    format_data = probe.get("format")
    if not isinstance(format_data, dict):
        format_data = {}
        errors.append("ffprobe output is missing format metadata.")
    try:
        duration = float(format_data.get("duration", 0))
    except (TypeError, ValueError):
        duration = 0.0
    if not math.isfinite(duration) or duration <= 0:
        errors.append("Video duration must be finite and greater than zero.")
    video_codec = str(video.get("codec_name") or "").lower()
    audio_codec = str(audio.get("codec_name") or "").lower() if audio else None
    if video_codec != "h264":
        errors.append("Video codec must be H.264.")
    if not audio:
        errors.append("Audio stream is missing.")
    elif audio_codec != "aac":
        errors.append("Audio codec must be AAC.")
    return {
        "passed": not errors,
        "width": width,
        "height": height,
        "fps": round(fps, 3) if math.isfinite(fps) else 0,
        "duration_seconds": round(duration, 3) if math.isfinite(duration) else 0,
        "video_codec": video_codec or None,
        "audio_codec": audio_codec,
        "errors": errors,
    }


def validate_file(path: Path) -> dict:
    ffprobe = shutil.which("ffprobe")
    if not ffprobe:
        return {"passed": False, "errors": ["ffprobe is not installed; no media validation performed."]}
    try:
        if not path.is_file() or path.stat().st_size == 0:
            return {"passed": False, "errors": ["File is missing or empty."]}
        result = subprocess.run(
            [ffprobe, "-v", "error", "-show_streams", "-show_format", "-of", "json", str(path)],
            capture_output=True, text=True, check=False, timeout=60,
        )
        if result.returncode:
            return {"passed": False, "errors": ["ffprobe could not parse the media file."]}
        return validate_probe(json.loads(result.stdout))
    except (OSError, subprocess.TimeoutExpired, json.JSONDecodeError) as exc:
        return {"passed": False, "errors": ["ffprobe failed: " + str(exc)[:200]]}


def render_vertical_video(input_path: Path, output_path: Path) -> dict:
    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        return {"passed": False, "rendered": False, "errors": ["ffmpeg is not installed."]}
    try:
        if not input_path.is_file() or input_path.stat().st_size == 0:
            return {"passed": False, "rendered": False, "errors": ["Input video is missing or empty."]}
    except OSError as exc:
        return {"passed": False, "rendered": False, "errors": ["Could not inspect input video: " + str(exc)[:200]]}
    if input_path.resolve() == output_path.resolve():
        return {"passed": False, "rendered": False, "errors": ["Input and output paths must be different."]}
    if output_path.suffix.lower() != ".mp4":
        return {"passed": False, "rendered": False, "errors": ["Output must use the .mp4 extension."]}
    try:
        output_path.parent.mkdir(parents=True, exist_ok=True)
    except OSError as exc:
        return {"passed": False, "rendered": False, "errors": ["Could not create output folder: " + str(exc)[:200]]}
    command = [
        ffmpeg, "-hide_banner", "-loglevel", "error", "-y", "-i", str(input_path),
        "-map", "0:v:0", "-map", "0:a:0?",
        "-vf", "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,fps=30,setsar=1",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "23", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(output_path),
    ]
    try:
        result = subprocess.run(command, capture_output=True, text=True, check=False, timeout=600)
    except (OSError, subprocess.TimeoutExpired) as exc:
        try:
            output_path.unlink(missing_ok=True)
        except OSError:
            pass
        return {"passed": False, "rendered": False, "errors": ["ffmpeg failed: " + str(exc)[:200]]}
    if result.returncode:
        try:
            output_path.unlink(missing_ok=True)
        except OSError:
            pass
        return {"passed": False, "rendered": False, "errors": [(result.stderr or "ffmpeg returned a non-zero exit code")[-1000:]]}
    try:
        if not output_path.is_file() or output_path.stat().st_size == 0:
            return {"passed": False, "rendered": False, "errors": ["ffmpeg returned success but no output file was created."]}
    except OSError as exc:
        return {"passed": False, "rendered": False, "errors": ["Could not inspect rendered output: " + str(exc)[:200]]}
    qa = validate_file(output_path)
    return {
        **qa,
        "rendered": True,
        "output_path": str(output_path),
        "render_command": "ffmpeg vertical 1080x1920 H.264/AAC 30fps",
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Render or validate Studio vertical videos with free FFmpeg tools")
    parser.add_argument("--path", help="Validate an existing video")
    parser.add_argument("--render-input", help="Source video to convert to vertical MP4")
    parser.add_argument("--render-output", help="Destination MP4 path")
    args = parser.parse_args()
    if args.render_input:
        if not args.render_output:
            parser.error("--render-output is required with --render-input")
        report = render_vertical_video(Path(args.render_input).expanduser(), Path(args.render_output).expanduser())
    elif args.path:
        report = validate_file(Path(args.path).expanduser())
    else:
        parser.error("Provide --path or both --render-input and --render-output")
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0 if report["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
