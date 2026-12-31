# Mechanic cloud render QA — 2026-12-31

## Source run and artifact

- GitHub Actions run: https://github.com/kastetealeksevs-web/gatisjonaks-studio-bots/actions/runs/52999177308
- Run result: success, scheduled event, created 2026-12-31 16:25:13 UTC, completed 16:53:03 UTC.
- Artifact: gatisjonaks-mechanic-3d-trilingual-short, ID 18346265404, 4,052,194 bytes.
- Downloaded and inspected ZIP: 14 files, including 4 MP4s, three voice WAVs, three SRT files and QA JSON.

## Independent media checks

All four MP4s fully decoded through FFmpeg with no decoder errors.

| File | Duration | Frame size | Video | Audio |
|---|---:|---|---|---|
| LV | 8.00 s | 720x1280 | H.264, 24 fps | AAC, 96 kHz, mono |
| RU | 8.00 s | 720x1280 | H.264, 24 fps | AAC, 96 kHz, mono |
| EN | 8.00 s | 720x1280 | H.264, 24 fps | AAC, 96 kHz, mono |
| Visual-only base | 8.00 s | 720x1280 | H.264, 24 fps | AAC, 48 kHz, stereo |

## QA decision

**NOT APPROVED as premium or publishable content.**

A decoded LV frame at 3 seconds shows the subtitle block crossing the central turbine and hiding a significant part of the hero object. The background also renders flat grey rather than the intended dark studio environment. The three language voice tracks are mono 96 kHz AAC and use eSpeak NG; technical decode passes do not establish premium voice quality.

No public post was made. No Drive file was overwritten or uploaded. The content queue item remains script_ready with no verified asset path.

## Corrective changes committed 2026-12-31

- Blender world now uses a dark navy node-based background.
- Language captions moved from the central subtitle placement to a compact top caption area beneath the title, using timed drawtext overlays and separate caption text files.
- Audio export now explicitly resamples to 48 kHz stereo.
- QA now asserts 48 kHz stereo and extracts sample frames at 1, 4 and 7 seconds for each language into the artifact.

Commits:
- Renderer/background: see repository history around 2026-12-31 19:18 UTC.
- Caption/audio QA workflow: https://github.com/kastetealeksevs-web/gatisjonaks-studio-bots/commit/4afab3de8c122881cb84c94fcfdc2ffee94c767c

## Corrected rerun

- Cloud Video Factory run: https://github.com/kastetealeksevs-web/gatisjonaks-studio-bots/actions/runs/53024050655
- Studio Bot Tests run: https://github.com/kastetealeksevs-web/gatisjonaks-studio-bots/actions/runs/53024050689
- Both were in progress at 2026-12-31 19:18:30 UTC. No corrected artifact is claimed until both complete and the new artifact is downloaded and inspected.

## Exact next action

Poll both runs. If render succeeds, download its artifact, inspect all nine sample frames, confirm all three MP4s are H.264 720x1280 24 fps with 48 kHz stereo AAC, full-decode them, and assess whether the eSpeak narration is acceptable. Keep the queue item script_ready until factual, visual, audio and premium-quality checks all pass. Do not publish.
