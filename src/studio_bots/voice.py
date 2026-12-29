from __future__ import annotations

import argparse
import shutil
import subprocess
import wave
from pathlib import Path

ESPEAK_VOICES = {"lv": "lv", "ru": "ru", "en": "en-us"}


def validate_wav(path: Path) -> dict:
    try:
        if not isinstance(path, Path):
            path = Path(path)
        if not path.is_file() or path.stat().st_size == 0:
            return {"passed": False, "errors": ["WAV file is missing or empty."]}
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
    try:
        model_path = Path(model).expanduser()
        if not model_path.is_file() or model_path.stat().st_size == 0:
            print(f"Piper voice model not found or empty: {model_path}")
            return 2
        config_path = Path(str(model_path) + ".json")
        if not config_path.is_file() or config_path.stat().st_size == 0:
            print(f"Piper voice config not found or empty: {config_path}")
            return 2
    except (OSError, TypeError, ValueError) as exc:
        print("Could not inspect Piper model files: " + str(exc)[:200])
        return 2
    out = Path(output).expanduser()
    if out.suffix.lower() != ".wav":
        print("Voice output must use the .wav extension")
        return 2
    try:
        out.parent.mkdir(parents=True, exist_ok=True)
    except OSError as exc:
        print("Could not create voice output folder: " + str(exc)[:200])
        return 2
    cmd = [python, "-m", "piper", "-m", str(model_path), "-f", str(out), "--", text]
    try:
        result = subprocess.run(cmd, check=False, capture_output=True, text=True, timeout=timeout)
    except (OSError, subprocess.TimeoutExpired) as exc:
        out.unlink(missing_ok=True)
        print("Piper execution failed: " + str(exc)[:200])
        return 1
    if result.returncode:
        out.unlink(missing_ok=True)
        print("Piper failed: " + (result.stderr or "unknown runtime error")[-500:])
        return result.returncode
    report = validate_wav(out)
    if not report["passed"]:
        out.unlink(missing_ok=True)
        print("; ".join(report["errors"]))
        return 1
    print(f"Voice created: {out} ({report['duration_seconds']} seconds, {report['sample_rate']} Hz)")
    return 0


def synthesize_espeak(text: str, language: str, output: str, timeout: int = 120) -> int:
    """Free multilingual eSpeak NG fallback for Latvian, Russian and English."""
    if not isinstance(text, str) or not text.strip():
        print("Voice text must not be empty")
        return 2
    voice = ESPEAK_VOICES.get(str(language).strip().lower())
    if not voice:
        print("language must be lv, ru or en")
        return 2
    executable = shutil.which("espeak-ng")
    if not executable:
        print("espeak-ng not found; install the free eSpeak NG runtime")
        return 2
    out = Path(output).expanduser()
    if out.suffix.lower() != ".wav":
        print("Voice output must use the .wav extension")
        return 2
    try:
        voices = subprocess.run([executable, "--voices"], capture_output=True, text=True, check=False, timeout=30)
        available = {
            parts[1].lower()
            for line in voices.stdout.splitlines()
            if len(parts := line.split()) >= 3 and parts[0].isdigit()
        }
        if voice not in available:
            print(f"eSpeak NG voice '{voice}' is not installed")
            return 2
        out.parent.mkdir(parents=True, exist_ok=True)
        result = subprocess.run(
            [executable, "-v", voice, "-w", str(out), text],
            capture_output=True, text=True, check=False, timeout=timeout,
        )
    except (OSError, subprocess.TimeoutExpired) as exc:
        out.unlink(missing_ok=True)
        print("eSpeak NG execution failed: " + str(exc)[:200])
        return 1
    if result.returncode:
        out.unlink(missing_ok=True)
        print("eSpeak NG failed: " + (result.stderr or "unknown runtime error")[-500:])
        return result.returncode
    report = validate_wav(out)
    if not report["passed"]:
        out.unlink(missing_ok=True)
        print("; ".join(report["errors"]))
        return 1
    print(f"Voice created: {out} ({language}, {report['duration_seconds']} seconds)")
    return 0


def synthesize_multilingual(texts: dict[str, str], output_dir: str) -> dict:
    if not isinstance(texts, dict):
        return {"passed": False, "languages": {}, "engine": "eSpeak NG", "error": "texts must be a language-to-text object"}
    try:
        root = Path(output_dir).expanduser()
    except (TypeError, ValueError) as exc:
        return {"passed": False, "languages": {}, "engine": "eSpeak NG", "error": "invalid output directory: " + str(exc)[:160]}
    results = {}
    for language in ("lv", "ru", "en"):
        if not str(texts.get(language, "")).strip():
            results[language] = {"passed": False, "error": "translation text is missing"}
            continue
        target = root / f"{language}.wav"
        code = synthesize_espeak(texts[language], language, str(target))
        results[language] = {"passed": code == 0, "output": str(target) if code == 0 else None}
    return {
        "passed": all(item["passed"] for item in results.values()),
        "languages": results,
        "engine": "eSpeak NG",
        "note": "Free local text-to-speech. Review pronunciation and pacing before publication.",
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate verified multilingual WAV narration with Piper or free eSpeak NG")
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--text")
    source.add_argument("--text-file")
    parser.add_argument("--engine", choices=("espeak", "piper"), default="espeak")
    parser.add_argument("--language", choices=("lv", "ru", "en"), default="en")
    parser.add_argument("--model", help="Piper ONNX model path with matching .onnx.json config")
    parser.add_argument("--output", required=True, help="Destination WAV path")
    args = parser.parse_args()
    try:
        text = args.text if args.text is not None else Path(args.text_file).expanduser().read_text(encoding="utf-8")
    except (OSError, UnicodeError) as exc:
        parser.error(f"Could not read narration text: {exc}")
    if args.engine == "piper":
        if not args.model:
            parser.error("--model is required when --engine piper")
        return synthesize(text, args.model, args.output)
    return synthesize_espeak(text, args.language, args.output)


if __name__ == "__main__":
    raise SystemExit(main())
