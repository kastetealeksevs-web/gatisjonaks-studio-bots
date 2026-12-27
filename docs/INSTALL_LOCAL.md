# Local workstation setup

This setup is for a Linux/macOS/Windows computer. Android Termux can run the lightweight Python queue tools, but not the recommended Wan 2.2 GPU generation stack.

## Lightweight tools

1. Install Python 3.11 or newer.
2. Install FFmpeg and ensure both `ffmpeg` and `ffprobe` are on PATH.
3. Install Piper: `python -m pip install piper-tts`.
4. Download a voice only after checking its language, sample and license: `python -m piper.download_voices` (see upstream Piper CLI documentation for current command syntax).
5. Run `bash scripts/preflight.sh`.

## GPU video generation

Install ComfyUI using its official instructions, then install a compatible Wan 2.2 workflow and model files. Do this only on a machine with a supported GPU and sufficient VRAM/storage. Model downloads are large. Do not attempt on the Redmi phone or GitHub Actions runner.

## Commercial rights

Before publishing monetized content, verify the license for the exact model checkpoint, LoRA, voice and any input assets. Open-source code does not automatically make every model or voice commercially unrestricted.