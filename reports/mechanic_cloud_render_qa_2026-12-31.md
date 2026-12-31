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


## Retry execution update — 2026-12-31 19:20 UTC

- Run 53024050655 was cancelled at 19:18:47 UTC when a newer push-triggered run entered the same concurrency group. It had completed dependency installation but had not begun the render step; no output artifact was produced. This is a safe cancellation with no partial media output.
- The active replacement is Cloud Video Factory run 53024073702, created 19:18:31 UTC from workflow commit 4afab3de8c122881cb84c94fcfdc2ffee94c767c. Dependency installation passed; Blender render step is in progress.
- Studio Bot Tests run 53024050689 passed. Follow-up test runs 53024116230, 53024135735 and 53024141102 also completed successfully after the evidence/status/handoff commits.
- Attempted to read the live render job log twice. Both reads returned exact GitHub log-storage error `BlobNotFound` while the job was still active. Job-status reads continue to work and confirm the render step is in progress. This is a log-availability limitation, not a confirmed render failure. Do not retry log retrieval again until the run reaches a terminal state.
- Local FFmpeg filter proof using the previous base render confirmed the new timed top-caption overlay parses and renders without errors, and explicit audio conversion produces AAC 48 kHz stereo. The background correction can only be verified from the new Blender artifact.

Next action: wait for run 53024073702 to finish, then inspect its artifact and nine frame samples. Do not claim corrected output before that.


## Free neural narration research — 2026-12-31

Piper is an offline neural TTS engine installable with `pip install piper-tts`; it can run on a standard CPU runner. Official documentation: https://github.com/OHF-Voice/piper1-gpl

Commercial-use review of the upstream voice catalogue:
- English `en_US-joe-medium`: CC0, listed by the Piper project's commercial-use guide.
- Russian `ru_RU-denis-medium`: CC0, listed by the same guide.
- Latvian `lv_LV-aivars-medium`: its model card says CC0 for the dataset, but the commercial-use guide explicitly excludes it because its training base is not documented. Do not use it in commercial Studio output until the full chain is clarified.
- Russian `ru_RU-ruslan-medium` is CC BY-NC-SA 4.0, so it is not suitable for this commercial project.

This provides a legitimate no-cost candidate for improved EN/RU voice samples, but no Piper audio has yet been generated or approved. Exact official reference: https://github.com/OHF-Voice/piper1-gpl/blob/main/docs/COMMERCIAL_USE.md
