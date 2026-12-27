#!/usr/bin/env bash
set -u
printf 'Gatisjonaks Studio production preflight\n'
for cmd in python3 ffmpeg ffprobe; do
  if command -v "$cmd" >/dev/null 2>&1; then
    printf 'OK  %-8s %s\n' "$cmd" "$(command -v "$cmd")"
  else
    printf 'MISS %-8s not installed\n' "$cmd"
  fi
done
if python3 -c 'import piper_tts' >/dev/null 2>&1; then
  echo 'OK  Piper Python package available'
else
  echo 'MISS Piper Python package not installed (optional): python3 -m pip install piper-tts'
fi
if python3 -c 'import faster_whisper' >/dev/null 2>&1; then
  echo 'OK  faster-whisper Python package available'
else
  echo 'MISS faster-whisper not installed (optional; local transcription may be slow on CPU)'
fi
