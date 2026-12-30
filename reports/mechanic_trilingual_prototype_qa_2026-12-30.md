# Mechanic trilingual prototype QA — 2026-12-30

## Source artifact

- Workflow run: https://github.com/kastetealeksevs-web/gatisjonaks-studio-bots/actions/runs/52600355549
- Artifact ID: 18178554999
- Artifact size: 5,154,040 bytes
- Artifact download was completed and ZIP contents inspected on 2026-12-30.
- Contains LV/RU/EN MP4s, three voice WAVs, three SRT caption files and ffprobe JSON reports.

## Technical checks on the downloaded MP4s

All three language MP4s were independently checked with ffprobe:

| Variant | Size | Duration | Video | Audio |
|---|---:|---:|---|---|
| LV | 1,134,542 bytes | 8.00 s | H.264, 720×1280, 24 fps | AAC |
| RU | 1,126,627 bytes | 8.00 s | H.264, 720×1280, 24 fps | AAC |
| EN | 1,134,541 bytes | 8.00 s | H.264, 720×1280, 24 fps | AAC |

The exported files were fully decoded with FFmpeg during the follow-up local inspection. No decoder errors were reported.

## Visual QA result

**FAIL — not approved for publication.** A frame inspection found duplicate/overlapping title text: the Blender scene contained embedded 3D typography while the language finishing stage added another title/subtitle layer. The videos are technical pipeline prototypes only, not premium final content.

## Scheduled run failure and recovery

- 2026-12-30 16:05:23 UTC: scheduled Cloud Video Factory run 52787583155 started.
- Install step failed at 2026-12-30 16:18:17 UTC with exact error: `##[error]Process completed with exit code 124.`
- The log shows the timed `apt-get install` command was still downloading the large Blender dependency set. Render, voice generation and artifact upload steps were skipped. No new artifact was created by this failed run.
- Recovery changes:
  - Removed duplicate typography from the Blender scene; the language-specific finishing stage is now the sole typography source.
  - Reduced subtitle size and added a dark caption background.
  - Increased the bounded apt install timeout from 12 to 20 minutes and removed unnecessary EGL/GL package requests.
  - Added full FFmpeg decode validation for all three language exports.
  - Corrected the shell heredoc boundary.
- Commits: renderer `d4abfc96cb2b189657bbe957824b65531d55ca65`; workflow `f2549b5bc7f1c922e604c4301a3563099f19c89f`; heredoc fix `1da915a45870ff747083a0ba1d3752558ad75427`.

## Current retry

- Cloud Video Factory run 52827794975: `in_progress` at 2026-12-30 19:53 UTC.
- Studio Bot Tests run 52827794837: `queued` at 2026-12-30 19:53 UTC.
- Do not claim the corrected output exists until the new artifact is available and the title/caption frames are visually checked again.

## Drive destination

The connected Drive account was checked read-only. Existing channel folders were found:
- Music: https://drive.google.com/drive/folders/1wCgIiPs98arGqHZDAl8YvXtgT0-4FWx2
- Fun: https://drive.google.com/drive/folders/1VWnBA8no_gZBDMc14XodvQmHkbo-EdQ0
- Kid: https://drive.google.com/drive/folders/1TI2rVN6ruX4s-8WaIMUry8_wVa0ej2gG
- Mechanic: https://drive.google.com/drive/folders/1XJg6Q1B2BkGMLZ3qpjxpAH9DmFdGAWNT

The Mechanic folder currently contains older MP4s and a launch document. No file was uploaded or overwritten during this run. The downloaded artifact has not yet been copied into Drive.

## Exact next action

Poll run 52827794975 and test run 52827794837. If the render succeeds, download its new artifact, inspect LV/RU/EN title and caption frames, verify all audio streams and full FFmpeg decode, then save the approved prototype to the existing Mechanic Drive folder. Keep it unpublished until a full factual and visual review passes.


## Additional render retry failure — 2026-12-30 19:53 UTC

- After the install timeout was fixed, run 52827794975 installed Blender/FFmpeg/eSpeak successfully but Blender aborted before rendering.
- Exact log: `Couldn't open libEGL.so.1: libEGL.so.1: cannot open shared object file: No such file or directory`; shell then reported `Aborted (core dumped)` and `Process completed with exit code 134`.
- Cause: the prior install simplification removed the runtime package `libegl1`. This was a real missing runtime dependency, not a render-script defect.
- Recovery: restored `libegl1` to the apt install list in commit `acae132184ffce92cbf2755e73bcf417b8024d7f`. No partial video or artifact was produced by run 52827794975.
- Corrected retry: Cloud Video Factory run 52827950265 was queued at 19:54 UTC. It must complete and its output must be inspected before any claim of success.


## Verification update — 2026-12-30 19:54 UTC

- Studio Bot Tests run 52827794837 completed successfully after the typography and workflow fixes. Additional test runs 52827879056 and 52827888685 also completed successfully. No test failures are recorded in these runs.
- EGL-corrected Cloud Video Factory run 52827950265 remains `in_progress` in the install step at 19:54:40 UTC. Render step has not started yet.
- Two attempts to fetch the live job log while the job was still running returned HTTP 404 `BlobNotFound` from the temporary log-download endpoint. Job-status reads still succeed and confirm the install step is in progress. This is a log-availability issue while the job is running; no workflow side effect was replayed.


- 2026-12-30 19:54: latest run 52827950265 advanced past the install step; the Blender render step is now `in_progress`. No new artifact has been created yet.


- Schedule timing discrepancy: the workflow file currently declares `15 8 * * *` (08:15 UTC), but scheduled run 52787583155 has GitHub `created_at` 2026-12-30T16:05:23Z. The scheduled trigger did occur, but its recorded time does not match the configured cron. Do not promise exact 08:15 execution; investigate the discrepancy in the next run.
