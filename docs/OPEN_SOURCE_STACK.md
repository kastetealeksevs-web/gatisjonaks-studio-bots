# Open-source production stack (zero API spend)

This is the selected codebase map for the four Gatisjonaks Studio channels. These are upstream projects, not code copied into this repository. Check each project's current license and the license of every model/voice before commercial use.

## 1. Video generation (GPU required)

- ComfyUI: https://github.com/comfyanonymous/ComfyUI
- Wan 2.2 models: https://github.com/Wan-Video/Wan2.2
- WanGP interface for several open models: https://github.com/Loglogs/Wan2GP

Recommended first model to evaluate: Wan 2.2 TI2V 5B. It is still a heavy model and needs a compatible GPU. It will NOT run realistically on the project's Redmi phone or a standard GitHub Actions runner. GitHub Actions is for orchestration, not AI video inference.

## 2. Editing and rendering

- FFmpeg: https://github.com/FFmpeg/FFmpeg
- MoviePy: https://github.com/Zulko/moviepy

Use FFmpeg for reliable assembly, resizing, audio mixing, subtitles and encoding. Use MoviePy only where Python-level timeline logic is useful. The bot must check input media and output before it marks a render complete.

## 3. Voice generation

- Piper TTS: https://github.com/OHF-Voice/piper1-gpl
- Python package: `pip install piper-tts`
- Voice download docs: https://github.com/OHF-Voice/piper1-gpl/blob/main/docs/CLI.md

Piper is local/offline. Downloaded voice models have their own licenses. Do not assume every voice is cleared for commercial use. Latvian/Russian/English voice availability and quality must be tested separately before choosing channel voices.

## 4. Speech recognition and subtitles

- faster-whisper: https://github.com/SYSTRAN/faster-whisper
- Whisper: https://github.com/openai/whisper

Run locally where suitable hardware exists. CPU mode is possible but may be slow. The workflow must allow human correction of names, jokes and multilingual subtitles.

## 5. What can run free on GitHub

- Queue validation, metadata packaging, file checks, scheduled reports and unit tests.
- GitHub Actions standard runners are free for public repositories.
- Do not use hosted runners to download multi-GB models or attempt long GPU video generation.

## 6. Production architecture

1. Planner writes a structured episode manifest and shot list.
2. Asset checker verifies every scene image/video and audio file exists.
3. Voice bot creates narration with a locally installed, licensed Piper voice.
4. Render bot assembles approved assets with FFmpeg.
5. QA bot checks duration, resolution, audio stream and black/frozen frames where tools permit.
6. Human approval gate reviews the final file and captions.
7. Publisher adapters use official platform APIs only where account scopes and platform review permit. Otherwise create a ready-to-upload package; never bypass platform restrictions.
8. Analytics bot imports platform CSV exports and produces a weekly report.

## 7. Reality check for this project

The user's current Android phone is suitable for managing the queue and lightweight scripts, not for running Wan 2.2. A genuinely free GPU runtime is not guaranteed to be available continuously. Therefore this repository can automate planning, QA, voice, editing and packaging now; premium generative video remains dependent on access to a suitable free GPU or another already-authorized free generator. No paid service is silently substituted.