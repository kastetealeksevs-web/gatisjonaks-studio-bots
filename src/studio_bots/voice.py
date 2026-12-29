from __future__ import annotations

import argparse
import shutil
import subprocess
import wave
from pathlib import Path


def validate_wav(path: Path) -> dict:
    if not path.is_file() or path.stat().st_size == 0:
        return {"passed": False, "errors": ["WAV file is missing or empty."]}
    try:
        with wave.open(str(path), "rb") as audio:
            channels = audio.getnchannels()
            sample_rate = audio.getframerate()
            frames = audio.getnframes()
            sample_width = audio.getsampwidth()
            if channels not in {1, 2} or sample_rate < 8000 or frames <= 0 or sample_width not in {1, 2, 3, 4}:
                return {"passed": False, "errors": ["WAV stream parameters or audio duration are invalid."]}
            return {
                "passed": True,
                "channels": channels,
                "sample_rate": sample_rate,
                "duration_seconds": round(frames / sample_rate, 3),
                "sample_width_bytes": sample_width,
                "errors": [],
            }
    except (wave.Error, EOFError, OSError) as exc:
        return {"passed": False, "errors": ["Invalid WAV output: " + str(exc)[:200]]}


def synthesize(text: str, model: str, output: str, timeout: int = 300) -> int:
    """Create and verify a WAV with an installed Piper runtime and local ONNX voice."""
    if not isinstance(text, str) or not text.strip():
        print("Voice text must not be empty")
        return 2
    python = shutil.which("python3")
    if not python:
        print("python3 not found")
        return 2
    model_path = Path(model).expanduser()
    if not model_path.is_file() or model_path.stat().st_size == 0:
        print(f"Piper voice model not found or empty: {model_path}")
        return 2
    config_path = Path(str(model_path) + ".json")
    if not config_path.is_file() or config_path.stat().st_size == 0:
        print(f"Piper voice config not found or empty: {config_path}")
        return 2
    out = Path(output).expanduser()
    if out.suffix.lower() != ".wav":
        print("Voice output must use the .wav extension")
        return 2
    out.parent.mkdir(parents=True, exist_ok=True)
    cmd = [python, "-m", "piper", "-m", str(model_path), "-f", str(out), "--", text]
    try:
        result = subprocess.run(cmd, check=False, capture_output=True, text=True, timeout=timeout)
    except (OSError, subprocess.TimeoutExpired) as exc:
        print("Piper execution failed: " + str(exc)[:200])
        return 1
    if result.returncode:
        print("Piper failed: " + (result.stderr or "unknown runtime error")[-500:])
        return result.returncode
    report = validate_wav(out)
    if not report["passed"]:
        print("; ".join(report["errors"]))
        return 1
    print(f"Voice created: {out} ({report['duration_seconds']} seconds, {report['sample_rate']} Hz)")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate a verified WAV narration with a local Piper voice model")
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--text")
    source.add_argument("--text-file")
    parser.add_argument("--model", required=True, help="Path to Piper ONNX model with matching .onnx.json config")
    parser.add_argument("--output", required=True, help="Destination WAV path")
    args = parser.parse_args()
    try:
        text = args.text if args.text is not None else Path(args.text_file).expanduser().read_text(encoding="utf-8")
    except (OSError, UnicodeError) as exc:
        parser.error(f"Could not read narration text: {exc}")
    return synthesize(text, args.model, args.output)


if __name__ == "__main__":
    raise SystemExit(main())
