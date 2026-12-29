from __future__ import annotations

import shutil
import subprocess
from pathlib import Path


def synthesize(text: str, model: str, output: str) -> int:
    """Create a WAV using an already-downloaded Piper voice model."""
    if not text.strip():
        print("Voice text must not be empty")
        return 2
    if not shutil.which("python3"):
        print("python3 not found")
        return 2
    model_path = Path(model).expanduser()
    if not model_path.is_file():
        print(f"Piper voice model not found: {model_path}")
        return 2
    out = Path(output).expanduser()
    out.parent.mkdir(parents=True, exist_ok=True)
    cmd = ["python3", "-m", "piper", "-m", str(model_path), "-f", str(out), "--", text]
    result = subprocess.run(cmd, check=False)
    if result.returncode:
        print("Piper failed; check installation and voice model compatibility")
        return result.returncode
    if not out.is_file() or out.stat().st_size == 0:
        print("Piper returned without a usable WAV file")
        return 1
    print(f"Voice created: {out} ({out.stat().st_size} bytes)")
    return 0
