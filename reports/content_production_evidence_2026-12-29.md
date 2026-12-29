# Studio production evidence — 2026-12-29

## RISE ABOVE pre-release teaser draft

- State: READY_FOR_QA, unpublished.
- Source: owner Drive file [Gatisjonak_Music_Rise_Above_Reel_v1.mp4](https://drive.google.com/file/d/1blwb3qwwa9_bAfCk2-oWThVSe1B9idkk/view).
- Source metadata: MP4, 3,766,778 bytes, 30 seconds, H.264, 720x1280, 30 fps, AAC stereo 48 kHz.
- Draft: [RISE_ABOVE_Prelaunch_Teaser_LV_v1_DRAFT_DO_NOT_PUBLISH.mp4](https://drive.google.com/file/d/1x4ZawXCcPWek7xx557Bt-ZqL8Z8iTq25/view).
- Drive verification: file exists in the existing Music folder, MIME type video/mp4, size 3,939,224 bytes, modified 2026-12-29 19:37 UTC.
- Edit: 15 seconds from the genuine source clip, original audio retained, vertical 9:16, branded RISE ABOVE title and Latvian CTA for 2 January 2027 at 18:00 Ireland time. It is a promotional teaser only, not the full song.
- Technical QA: full FFmpeg decode exit code 0; H.264 720x1280 at 30 fps; AAC stereo 48 kHz; duration exactly 15.00 seconds; mean audio level -22.9 dB, peak -6.2 dB; no decode errors or clipping detected.
- Visual frame files were sampled at 1, 6, 11 and 14 seconds. A full human playback/visual approval has not been completed. Keep READY_FOR_QA and do not publish.
- Publication gate: full song remains embargoed until 2027-01-02 18:00 Ireland time. Before that, only promotional teasers are permitted; publishing remains subject to account/permission verification and owner approval.

## Mechanic cloud renderer

- Scheduled GitHub Actions run [52564639623](https://github.com/kastetealeksevs-web/gatisjonaks-studio-bots/actions/runs/52564639623) completed successfully on 2026-12-29.
- Artifact: `gatisjonaks-mechanic-3d-trilingual-short`, ID 18166830927, 4,882,894 bytes, retained until 2027-01-12.
- Contains the 3D turbo render and LV/RU/EN MP4 variants. Each language export was verified as H.264 720x1280 at 24 fps, AAC audio, 8.00 seconds, and fully readable as an MP4. Audio peak levels: LV -2.1 dB, RU -0.9 dB, EN -2.9 dB.
- Visual review of a sample frame found the earlier side-flow rings read as loop/chain shapes and the render lacked clear explanatory captions. This is a working prototype, not final premium content.
- Renderer improved in commit `ffd8d0cc9ca0cf4f000ac2844e5dd70a9307a15d`: continuous intake/exhaust curves, machined fasteners and a slow camera push-in.
- Caption/title overlay pipeline added in commit `f8d8341ff6f15d5dd3c1b332a567f00ac80f5679`: separate LV/RU/EN subtitles and branded title cards. Tests passed in [run 52598281003](https://github.com/kastetealeksevs-web/gatisjonaks-studio-bots/actions/runs/52598281003).
- Blender 5 compatibility failure in [run 52597128849](https://github.com/kastetealeksevs-web/gatisjonaks-studio-bots/actions/runs/52597128849): exact error `AttributeError: 'Action' object has no attribute 'fcurves'` while setting camera keyframe interpolation. Fix in commit `9818a351dab312c02667990462178fb6deb9599f`: removed unsupported FCurve access and kept Blender's default Bezier interpolation. New render [run 52598322653](https://github.com/kastetealeksevs-web/gatisjonaks-studio-bots/actions/runs/52598322653) is in progress at report time.
- Earlier overlapping run `52598280944` was cancelled by the workflow's `cancel-in-progress: true` concurrency rule when the corrected commit arrived; it was not treated as a successful render and no artifact was used.

## Recovery log

1. 2026-12-29 ~19:35 UTC, Composio remote workbench FFmpeg render attempt at 1080x1920, 20 seconds, medium preset: process exited `-9`; partial output was 48 bytes. Partial file was removed before retry. No Drive upload or other external side effect occurred.
2. Same task retried once with materially lower resource use at source-native 720x1280, 15 seconds, one FFmpeg thread and ultrafast preset. Result: 3,939,224-byte MP4; full decode passed. Draft was saved as a new Drive file, leaving the source unchanged.
3. Blender 5 FCurve error was diagnosed from the actual workflow log, fixed in source, and rerun as run 52598322653. No credentials, account permissions, paid services or publishing actions were changed.

## Next actions

1. Verify run 52598322653 and inspect its new artifact; require actual LV/RU/EN caption streams burned into the video, correct duration, resolution and audio.
2. Complete visual QA of the RISE ABOVE draft and the new Mechanic render. Keep both unpublished until approved.
3. Continue with the Music release pack and Fun EP02 / Kid V2 proof renders using only available approved original assets; do not invent audio.


## RISE ABOVE teaser v2 — 2026-12-29

- Source: same owner-approved 30-second Music teaser; second 15-second cut uses the latter half of the source and a different Latvian hook: “Ne katra uzvara sākas ar aplausiem.” The original source audio is retained.
- Draft: [RISE_ABOVE_Prelaunch_Teaser_LV_v2_DRAFT_DO_NOT_PUBLISH.mp4](https://drive.google.com/file/d/1jdZZOIoYC1q_1tvp7c0kYa6ogFjHezwV/view).
- Drive verification: file exists in the same Music folder, MIME type video/mp4, size 5,140,152 bytes, modified 2026-12-29 19:43 UTC. The first draft and source remain unchanged.
- Technical QA: 15.00 seconds, H.264 720×1280 at 30 fps, AAC stereo 48 kHz, full FFmpeg decode exit code 0, mean audio -22.1 dB, peak -6.8 dB, no decode errors or clipping detected.
- State: READY_FOR_QA, unpublished. Full visual/human playback review remains pending. Both pre-release drafts remain subject to owner approval before publication.


## Localized RISE ABOVE teaser drafts — EN and RU — 2026-12-29

- English: [RISE_ABOVE_Prelaunch_Teaser_EN_v1_DRAFT_DO_NOT_PUBLISH.mp4](https://drive.google.com/file/d/1muuRyapto4qWjnksiV3oyV1Bhir5HrQ6/view), 3,945,092 bytes, verified in the existing Music folder.
- Russian: [RISE_ABOVE_Prelaunch_Teaser_RU_v1_DRAFT_DO_NOT_PUBLISH.mp4](https://drive.google.com/file/d/1Hu1SBLio09wZiipJRz3491lyiRuHBmad/view), 3,948,796 bytes, verified in the existing Music folder.
- Both use the genuine 15-second source cut and original audio, with localized release CTA: January 2, 2027 at 18:00 Ireland time / 2 January 2027 at 18:00 Ireland time. Both are 720×1280, 30 fps, H.264, AAC stereo 48 kHz, exactly 15.00 seconds; full FFmpeg decode exit code 0; mean audio -22.9 dB, peak -6.2 dB; no decode errors or clipping detected.
- State: READY_FOR_QA, unpublished. Full visual/human playback review remains pending. No new song or replacement audio was created.
