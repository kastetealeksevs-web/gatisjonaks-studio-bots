# Studio Operator run — 2027-01-01

## Mission and budget
- Continue Gatisjonaks Studio across Music, Fun, Kid and Mechanic.
- Budget cap: EUR 0. No paid generations, wallet top-ups, paid trials, or publishing without verified QA and owner approval.
- Repository: https://github.com/kastetealeksevs-web/gatisjonaks-studio-bots

## Verified current production evidence

### Mechanic — 8-second 3D trilingual prototype
- Prior Cloud Video Factory run: https://github.com/kastetealeksevs-web/gatisjonaks-studio-bots/actions/runs/53167643878
- Job completed with failure. The Blender 3D visual-render step succeeded and produced `output/turbo-air-power.mp4`, 1,024,976 bytes, 8.000 seconds, as confirmed by FFprobe in the job log.
- The LV/RU/EN audio-generation and mux step also created outputs, but its QA script failed with the exact error:
  `AssertionError: ('lv', [{'codec_type': 'audio', 'avg_frame_rate': '0/0'}])`
  at 2027-01-01 17:05:37 UTC.
- Root cause: the FFprobe `-show_entries` selector omitted `sample_rate` and `channels`, while the subsequent assertion required both fields. This is a QA metadata-selection bug, not proof that audio encoding failed.
- Upload step was skipped; no artifact was available from that run. No Drive file was uploaded or overwritten and no public post was made.
- Corrective commit: https://github.com/kastetealeksevs-web/gatisjonaks-studio-bots/commit/0398de23638368e00cd4ca3aa91d09a07729a4c7 — FFprobe now explicitly includes `sample_rate,channels`.
- Replacement run: https://github.com/kastetealeksevs-web/gatisjonaks-studio-bots/actions/runs/53186883421 — dependency installation passed; Blender render was IN_PROGRESS at 2027-01-01 19:20 UTC. Artifact, audio and frame QA are still pending.
- Studio Bot Tests for the correction: https://github.com/kastetealeksevs-web/gatisjonaks-studio-bots/actions/runs/53186883374 — completed successfully.
- The current renderer is an 8-second 720x1280, 24fps proof clip. It is not the complete 60–75 second Mechanic episode and must not be marked publishable merely because technical checks pass.

## Video-generation route checks (2027-01-01)

- Canva H3 Max: previous attempt returned `quota_exceeded`; no video was generated. Canva reported the monthly AI limit resets 2027-01-20 UTC. No retry or upgrade.
- Runway connected workspace: authenticated Free workspace, 480 plan credits, but the fresh model check returned zero available video-generation models. Video-generation models are plan-gated; no generation attempted and no upgrade.
- Google Gemini API through Composio: the connected Instant account exposes video generation at a published charge of $0.023/sec at 360p (higher for higher resolutions). Not used because budget is €0.
- Google Vids: Google's official offer dated 2026-12-16 allows up to 25 AI videos at no cost through 2027-01-31 for personal Google and Workspace accounts. The connected Google Drive integration has read/download actions but no Vids creation action. The available browser automation (TinyFish) is metered; its wallet read on 2027-01-01 returned -$2.288 USD and auto-reload is unconfigured. No browser run or top-up was attempted.
- Google Flow: official help says non-subscribers receive 50 credits/day, but generation is through the Vids/Flow UI and no free connected creation API was available in this run.
- Hugging Face ZeroGPU: official docs confirm free access to existing public Spaces, with 2 minutes/day anonymous or 5 minutes/day for a free account. Agent API calls require an HF token to use the user's quota; no owner token is available in authorized secrets, so no authenticated generation was attempted.
- Cloudflare Workers AI video catalog models checked: FLUX 3 Video is priced $0.15 per HD video; Gemini Omni output is priced per token. These are third-party billable providers, not covered by the 10,000-Neuron free allocation. Not used.
- Result: no currently authorized, callable, zero-cost cloud video-generation path for Fun/Kid was found. Do not spend or mislabel stills/scripts/prototypes as completed episodes.

## Queue and publishing
- Current content queue: 17 items; 7 published, 8 script_ready, 2 idea.
- No queue item was changed to asset_ready or qa_passed in this run.
- No new public posts. Existing Music teaser drafts remain private and unapproved. RISE ABOVE full-song embargo remains until 2027-01-02 18:00 Ireland time.
- No revenue claim or financial change.

## Exact next actions
1. Poll Mechanic run 53186883421 to terminal state. If it succeeds, download its artifact immediately and inspect all 9 extracted frames, full-decode all three MP4s, verify 720x1280/24fps/H.264/48kHz stereo AAC, duration, audio intelligibility and visual layout. Keep it a proof clip unless the complete 60–75s brief is met.
2. If the run fails, inspect the exact step log and correct only the demonstrated cause; do not blindly rerun.
3. For Fun EP02 and Kid episodes, keep production BLOCKED until a zero-cost cloud generation/render route is actually callable through authorized tools. Google Vids is a time-limited no-cost candidate but currently has no connected create action; do not spend TinyFish wallet or use paid Gemini/Runway/Canva upgrades.
4. Do not publish any new material without full playback/visual/audio/rights QA and the required owner publishing approval.


## RISE ABOVE teaser independent media QA — 2027-01-01 19:22 UTC

Connected Google Drive was used to download the four private revised drafts to an isolated analysis sandbox. All source Drive files were left unchanged.

| Variant | Size | Duration | Video | Audio | Sampled visual result |
|---|---:|---:|---|---|---|
| LV1 REV4 | 2,740,739 B | 15.00 s | H.264 High, 720x1280, 30fps | AAC stereo, 48kHz, 191 kb/s | NEEDS_REVISION: central image repeats through middle; lyric/body text small |
| LV2 REV4 | 2,955,004 B | 15.00 s | H.264 High, 720x1280, 30fps | AAC stereo, 48kHz, 192 kb/s | PASS on sampled frames: title, hero image and lightning end-card progression; some body text small |
| EN REV3 | 2,745,492 B | 15.00 s | H.264 High, 720x1280, 30fps | AAC stereo, 48kHz, 191 kb/s | NEEDS_REVISION: same central image repeats; lyric/body text small |
| RU REV3 | 2,727,946 B | 15.00 s | H.264 High, 720x1280, 30fps | AAC stereo, 48kHz, 191 kb/s | NEEDS_REVISION: same central image repeats; lyric/body text small |

All four files passed a full FFmpeg decode with return code 0 and no decode errors. Audio was extracted to 48kHz stereo PCM for stream and level checks. Peak/RMS:
- LV1: peak 0.4859 (-6.3 dBFS), RMS 0.07134 (-22.9 dBFS)
- LV2: peak 0.4610 (-6.7 dBFS), RMS 0.07780 (-22.2 dBFS)
- EN/RU: peak 0.4859 (-6.3 dBFS), RMS 0.07134 (-22.9 dBFS)

Visual samples were extracted at 0/3/6/9/12/14s for LV1 and 0/7/14s for LV2/EN/RU. The current review is sampled-frame only, not a complete human listening/playback approval. No files were overwritten or published. LV1/EN/RU remain in NEEDS_REVISION; LV2 remains private and awaits full playback and owner approval.

### Tool recovery notes
- Remote workbench initially returned `FileNotFoundError: [Errno 2] No such file or directory: 'ffprobe'`; installed the free `imageio-ffmpeg` package and used its bundled FFmpeg binary.
- OpenCV import then failed with `libGL.so.1: cannot open shared object file`; recovered by using FFmpeg frame extraction and Pillow only.
- Attempted to transfer the temporary analysis copy to the local container; `curl: (6) Could not resolve host: backend.composio.dev`. No local file was created; all media QA was completed in the remote sandbox instead. Drive originals were not changed.
