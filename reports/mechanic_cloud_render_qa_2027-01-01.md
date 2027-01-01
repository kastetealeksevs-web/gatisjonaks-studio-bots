# Mechanic Cloud Render QA — 2027-01-01

## Run and artifact evidence

- GitHub Actions run: https://github.com/kastetealeksevs-web/gatisjonaks-studio-bots/actions/runs/53186883421
- Run result: `success`; all seven render, voice, mux and artifact-upload steps completed.
- Artifact: https://github.com/kastetealeksevs-web/gatisjonaks-studio-bots/actions/runs/53186883421/artifacts/18420404037
- Artifact name: `gatisjonaks-mechanic-3d-trilingual-short`
- Artifact ZIP size: 8,615,293 bytes.
- Artifact SHA-256: `e1a5bf8ee30dda4a06d75d49242de3983a266d04d5ade63eb6b6790184f52c15`
- Artifact downloaded and unpacked during this run. 29 files were present.

## Technical checks — PASS

| Version | MP4 size | Duration | Frame size | Frame rate | Audio |
|---|---:|---:|---:|---:|---|
| LV | 1,049,391 B | 8.00 s | 720×1280 | 24 fps | AAC stereo, 48 kHz |
| RU | 1,052,652 B | 8.00 s | 720×1280 | 24 fps | AAC stereo, 48 kHz |
| EN | 1,047,085 B | 8.00 s | 720×1280 | 24 fps | AAC stereo, 48 kHz |

- FFprobe metadata assertions passed for all three files.
- Full FFmpeg decode passed for LV/RU/EN.
- Three language SRT files exist.
- Nine visual sample frames exist (1s, 4s and 7s for each language).
- Source visual-only Blender MP4: 1,024,976 bytes, 8.00 seconds.
- Blender 5.0.1 completed the 3D render.

## Editorial / premium acceptance — NOT PASSED

- Independent frame inspection of LV samples at 1s, 4s and 7s shows the same close-up turbocharger rotor composition with only rotor movement. No clear sequential demonstration of filter → compressor → intercooler → intake manifold → cylinders is shown.
- The current narration is a short generic eSpeak NG synthetic voice line, not the approved 60–75 second technical voiceover in `production/mechanic/turbo-gaiss.md`.
- This is an 8-second technical render proof, not the finished Mechanic episode.
- Do not publish, do not mark the queue item complete, and do not describe the 60–75 second brief as delivered.

## State

- 3D proof render: VERIFIED technical export.
- Full Mechanic episode: IN_PROGRESS.
- Public publication: NOT APPROVED.
- Spend: €0.

## Exact next action

Expand the Blender scene into the complete 60–75 second airflow sequence in the approved brief, then render the LV/RU/EN narration versions, inspect the whole scene progression and audio, and keep all versions private until full editorial QA and owner publication permission are satisfied.
