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


## Channel launch-package and reference-media audit — 2027-01-01 19:25 UTC

Read-only Drive exports reviewed:
- Music launch package: https://docs.google.com/document/d/1BjelZ3hvLrvBfAPDqIjww3b6QQP_-FggW99jyYKDIzc/edit
- Fun launch package: https://docs.google.com/document/d/1NYFji69oh4M6iguQgH8gZsh1cZXhvXs5bwzfzLpzp0o/edit
- Kid launch package: https://docs.google.com/document/d/11y0xx9BjMZwQhdDzylwBY6niClk5eVYvpuf2xrpmTfs/edit
- Mechanic launch package: https://docs.google.com/document/d/1eejxEu798HfyMJLvwegbGAUU71Q62Lj3FOoXuJ_VAnw/edit

### Release conflict / missing source
- Music package (2026-12-26) says RISE ABOVE was already used on Instagram and should not be reposted; it lists STILL STANDING as the next release concept. This conflicts with the current execution plan's RISE ABOVE full-song release at 2027-01-02 18:00 Ireland unless the earlier use was only a teaser/snippet.
- Drive searches by RISE name returned only MP4 teaser/Reel files. Searches for audio/mpeg and audio/wav returned no files; no named RISE ABOVE rights document was found.
- This is an owner-only release gate: confirm the actual intended track, whether prior Instagram use was a snippet, the original master location, rights ownership/control, and exact distributor/release destination/metadata. No full song publication or release-readiness claim before confirmation.

### Fun reference and queue alignment
- Fun launch package distinguishes short-form “Rajona Protokols” from the premium flagship “Eņģeļi bija aizņemti”.
- Existing EP01 full reference: ANGeLI_BIJA_AIZNEMTI_EP01_FULL_2MIN.mp4, 46,239,851 bytes, 2:00.12, 1280x720, 24fps, H.264 High, AAC stereo 48kHz; full FFmpeg decode succeeded.
- EP01 short reference: 9,610,274 bytes, 15.00s, 1080x1920, 30fps, H.264 High, AAC stereo 48kHz; full decode succeeded.
- Sampled EP01 frames show the established cinematic 3D cast and multi-scene visual language. The EP02 “Lucifera maiņas diena” brief is consistent with the premium flagship series. Added missing queue item fun-angel-ep02 as script_ready; recommended 16:9 master to match the verified full EP01, subject to final format lock.
- No EP02 render exists.

### Kid reference and full-episode choice
- Kid launch package targets 2–4-year-old preschool stories at 2–4 minutes and 5–8-year-old stories at 4–6 minutes, with distinct age bands.
- Existing “The Missing Blue” draft: 739,475 bytes, 16.00s, 720x1280, 30fps, H.264 Constrained Baseline, AAC stereo 96kHz; full decode succeeded. Sampled frames show a flat, simple graphic/2D style, not the premium soft-3D look specified for the new cloudlet story.
- The best current full Kid episode candidate is “Mazais mākonis, kas pazaudēja lietu”: ages 3–5, 3:20–3:40 per language, 9:16 premium soft 3D, three separate LV/RU/EN voice tracks, no subtitles/on-screen text. The 30s bunny and 50–65s Moon scripts are short-form companions, not full episodes. Queue notes were updated accordingly.
- No new Kid render exists.

### Mechanic scope note
- The Mechanic launch package's top priority is “Never Open a Hot Coolant Cap” (safety-first); the current “Turbo: kā gaiss nonāk motorā” render is a separate existing queue task. Continue the current Turbo render to completion, but do not conflate it with the launch package's coolant-safety priority.


## Fun canon correction — 2027-01-01 19:29 UTC

Read the canonical Fun Production Bible v0.1 (27 Dec 2026): https://docs.google.com/document/d/15fDyEf2cXSDAlQ1TIfrHLJIPzcTYndPuMhOyRO60s1g/edit

It defines only three principal characters for the current arc:
- Rūdis — confident disaster, compact/broad, warm ivory uniform with cobalt accents.
- Buksis — anxious operator, taller/narrower, pale-blue neat uniform.
- Lucis — calm Devil, tallest, burgundy/charcoal coat, restrained movement.

The production bible's EP01 cliffhanger has Lucis requesting two personal assistants; Rūdis and Buksis are pulled through the portal. The first EP02 draft in the repository used Gabriels, Metatrons, Lucifer and Artis and a disconnected studio-shift premise. That was a continuity error. It has been replaced with a canon-aligned 5:30 episode, “Divi palīgi, viena kafejnīca”, which starts immediately after the portal cliffhanger and advances the series arc. The queue item remains script_ready, not asset_ready. The canonical character model sheets/turnarounds are not available in the repository; the EP01 full MP4 is the only current visual reference, so exact model continuity remains a render blocker.


## Test recovery — 2027-01-01 19:30 UTC
- Studio Bot Tests run 53187715911 failed at 19:26:52 UTC after the new Fun EP02 queue item was added. Exact assertion: `AssertionError: 10 != 11` in `test_existing_queue_briefs_are_complete_but_assets_are_not_claimed`; production audit also reported the new EP02 brief missing the exact required sections (storyboard, visual direction, caption, publication gate).
- Inspection showed the old EP02 draft had scene headings but no explicit `## Scene plan`, `## Visual direction`, `## Caption draft` or `## Publication gate`. Added those sections, then discovered the deeper canon mismatch against the canonical Fun Production Bible and rewrote the episode to use Rūdis, Buksis and Lucis, continue the EP01 portal cliffhanger and target 5–7 minutes.
- Script correction commit 5a5593dbbd35246a305765e043db14277b78d139 passed Studio Bot Tests run 53188045385. Queue note commit 4010c7d56be7dee120d33881d618cae966db881c passed run 53188066438. The brief now passes the production-audit section checks; it remains script_ready, not rendered.

- Additional Drive check on 2027-01-01: exact-name searches for files containing “Rūdis”, “Buksis” or “Lucis” returned no model-sheet or asset files. The only canonical source found is the Production Bible document and the EP01 MP4 reference.


## Fun EP01 runtime confirmation — 2027-01-01 19:31 UTC
- Canonical Fun Production Bible v0.1 gives the EP01 pilot screenplay a target runtime of 6:05 and the series target of 5–7 minutes.
- The available file labelled ANGELI_BIJA_AIZNEMTI_EP01_FULL_2MIN.mp4 is only 2:00.12. The EP02 canon-aligned script is currently 5:30 to match the production bible, not the shorter available MP4.
- Owner must confirm whether the 2-minute EP01 file is an abridged public cut or the actual final series runtime before the EP02 runtime is locked. Do not silently change the production-bible target or assume the short file is a full 6-minute episode.


## RISE ABOVE candidate-source verification — 2027-01-01 19:32 UTC

- Located the existing Drive file [Rising Above.mp4](https://drive.google.com/file/d/1xtUsRuZfEPJ8D8NS67lF96CSTQFDIzaq/view).
- Metadata: 10,024,141 bytes; 4:18.01; 824x1464 at 10fps; H.264 High; AAC stereo 48kHz, 194 kb/s. Full FFmpeg decode passed.
- Compared 5-second 2kHz mono windows using normalized cross-correlation. All four revised teaser audio streams match the candidate recording: LV1 0.99434 at 5.0s; LV2 0.99411 at 15.0s; EN 0.99434 at 5.0s; RU 0.99434 at 5.0s. This verifies that the teaser audio comes from the same recording, not that the MP4 is the original master or that rights are cleared.
- No standalone WAV/MP3 master or named rights document was found. Keep the candidate and teaser drafts private until the owner confirms the source identity, rights and release destination.
- The 2026-12-26 Music launch package's “already used on Instagram, do not repost” note may refer to a teaser, while the 2026-12-30–2027-01-02 Reels pack explicitly authorises teaser-only promotion before 2027-01-02 18:00 Ireland and prohibits the full song before then. Treat this as an owner confirmation point, not proof of a release conflict.

### Additional tool recovery notes
- Open-source faster-whisper installation completed, but local transcription failed with `open() got an unexpected keyword argument 'metadata_errors'`; no transcript was produced. Canonical Fun Production Bible supplied the authoritative cast instead.
- First bulk cross-correlation attempt crashed the remote workbench while using full 15-second windows. Retried with 5-second, 2kHz windows; all four variants matched successfully. No Drive file was modified.


## RISE ABOVE source visual inspection — 2027-01-01 19:33 UTC
- Sampled the 4:18.01 Drive candidate at 0s, 120s and 240s. The same still image and text layout persists; it is not a dynamic animated film. The AAC audio is the full 4:18 recording and matches all four teaser audio tracks.
- The file may be the current full-song video, but it is not a premium cinematic visual asset and is not confirmed as the original audio master or rights-cleared. Do not treat it as the final release visual or publish it without owner confirmation.


## Public Music channel inventory — 2027-01-01 19:34 UTC
- Public channel resolved: https://www.youtube.com/@gatisjonak (channel ID UC8OQhEjHrJKPIfW990o2o_A).
- Public Videos tab: 2 items: “Gatisjonak Music – Motivation (Official Music Video)” (146s) and “Svoij Putj (Свой путь) | Gatisjonak Music” (138s).
- Public Shorts tab: 3 items: “Svoij Putj (Свой путь) 🎧 #shorts”; “RISE ABOVE. The chorus is coming. 🔥🎧”; “RISE ABOVE — Something is coming | Full release January 2”.
- Public Playlists tab: “Favorites” (19 entries) and “sss” (17 entries), both mostly third-party music; do not count these as original Gatisjonak tracks.
- Therefore only two public full music videos and one additional named original track (Svoij Putj) are verified from the channel listing. The owner's reported 13-song catalogue may include private/unlisted/off-platform tracks; the other 10 titles are not verified. Do not fabricate or infer them.
- Direct public links: https://www.youtube.com/watch?v=DPd8R_zH1z8 ; https://www.youtube.com/watch?v=GyrFc2Kmw9U ; https://www.youtube.com/shorts/5uJ71VuzgTo ; https://www.youtube.com/shorts/GkkcdFNaUyE ; https://www.youtube.com/shorts/Oj4NXJpv4zs


## 2027-01-01 19:35 UTC — Public Svoij Putj Short reconciled
- Public channel metadata confirms the Svoij Putj Short was uploaded 2027-01-01, is 15 seconds, and links to the existing full song. It was missing from the queue.
- Added queue item music-svoij-putj-short-2027-01-01 with status published and direct URL https://www.youtube.com/shorts/5uJ71VuzgTo. No new post was created by this run.
- Queue now: 19 items total — 8 published, 9 script_ready, 2 idea.
- This Short promotes an existing track; it is not counted as a fourth original song.


## Source-audio analysis recovery note — 2027-01-01 19:35 UTC
- An optional PCM loudness/clipping measurement of the 4:18 candidate caused the remote workbench to crash before producing output. The workbench reported `WorkbenchCrashed` and loss of in-memory state. No Drive file was changed and no partial output was written to Drive.
- No retry was made because the required identity check and full decode had already passed; subjective listening and detailed loudness analysis remain pending. Do not treat the absence of that optional measurement as audio approval.


## Fun EP01 publication evidence check — 2027-01-01 19:36 UTC
- The public Gatisjonaks Fun YouTube channel currently lists 4 videos and 6 Shorts, all unrelated Russian New Year/short-form titles; no Eņģeļi bija aizņemti EP01 is listed.
- Public search for the exact EP01 title on YouTube/Instagram returned no results; TikTok profile extraction is unsupported by the metadata tool and the web index blocks TikTok. This does not prove the episode was never posted elsewhere, but no public URL was verified.
- The private Drive MP4 (2:00.12, 1280x720, 24fps, H.264 High, AAC stereo 48kHz) full-decodes successfully. It is not publication evidence.
- To comply with the no-unverified-publication rule, queue item fun-angel-ep01 was changed from published to script_ready, publication_status=UNVERIFIED, and a canon-derived EP01 brief was added. Existing MP4 remains a private draft reference.
- Owner action: if EP01 was posted on Instagram/TikTok or another channel, provide the public URL and platform; only then restore published status. Queue now 19 items: 7 published, 10 script_ready, 2 idea.


## Mechanic run log visibility — 2027-01-01 19:40 UTC
- Replacement run 53186883421 remains in the Blender render step after dependency installation succeeded. A read-only attempt to fetch its live job log returned `404 BlobNotFound` at 19:40:25 UTC; GitHub has not exposed the log blob while the job is still running.
- No retry, cancellation or duplicate render was started. Next action is to poll the same run and fetch logs/artifacts only after it reaches a terminal state.


## Fun channel destination confirmation — 2027-01-01 19:41 UTC
- Public Gatisjonaks Fun channel @gatisjonaksFun currently exposes 4 videos and 6 Shorts; sampled titles are Russian-language New Year/short-form content. No Latvian Eņģeļi bija aizņemti EP01 is visible.
- This may be a language/brand mismatch or a different channel than the intended Latvian Fun destination. Do not publish the Latvian EP02 to this channel until the owner confirms the correct channel/account and language strategy.
- The private EP01 Drive file remains a draft reference; no public publication URL has been verified.


## Zero-cost video route check — 2027-01-01 19:42 UTC
- ReelSDK claims 2 free no-sign-up shorts/day, 30–60s, but the free generator is English/Spanish slideshow-style content, not premium 3D; the API requires Google sign-in and prepaid credit. No authorized connector exists and browser automation is unavailable at the current wallet balance. Not callable in this run.
- IMA Studio advertises free/no-card generation, but its terms do not guarantee commercial suitability, permit anonymized content use for service improvement and give the platform promotional rights over publicly shared outputs. Not approved for Studio business content.
- No new authorized zero-cost route for full Fun/Kid episodes found. Full details in docs/VIDEO_RENDERING_ZERO_GPU.md. €0 budget unchanged.

- Second read-only log fetch at 2027-01-01 19:42:29 UTC also returned `404 BlobNotFound` while run 53186883421 remained in progress. No further retry or cancellation; continue polling the same run.
