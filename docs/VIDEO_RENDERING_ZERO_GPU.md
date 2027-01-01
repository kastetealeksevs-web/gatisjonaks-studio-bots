# €0 video rendering route: Hugging Face ZeroGPU + Wan 2.2

Status: CANDIDATE VERIFIED BY DOCUMENTATION; production export not yet tested.

## Recommended candidate

- Public Space: https://huggingface.co/spaces/zerogpu-aoti/wan2-2-fp8da-aoti-faster
- Live status observed on 2026-12-28: Running on Zero.
- Model: Wan-AI/Wan2.2-I2V-A14B-Diffusers.
- Space implements image-to-video with Wan 2.2 14B, FP8 quantization, Lightning LoRA and AOTI compilation.
- Input: one still image plus motion prompt.
- Output: MP4 and seed.
- UI source: https://huggingface.co/spaces/zerogpu-aoti/wan2-2-fp8da-aoti-faster/blob/main/app.py
- App uses a Gradio API endpoint wired to `generate_video`; it accepts an image, prompt, inference steps, negative prompt, duration, guidance scales and seed.

## Cost and quota

Hugging Face ZeroGPU documentation says existing ZeroGPU Spaces are free to use. Current documented daily quotas are 2 GPU minutes unauthenticated and 5 GPU minutes for a free account, with queue priority depending on remaining quota. This is a shared, rate-limited service, not a 24/7 worker or guaranteed production SLA. Quota resets 24 hours after first use.

Documentation: https://huggingface.co/docs/hub/spaces-zerogpu

## Commercial-use check

Wan-AI's official Wan2.2 repository states the models are licensed under Apache 2.0 and says the authors claim no rights over generated content, subject to the license and legal-use restrictions. The specific Hugging Face model used by the Space is also marked Apache 2.0.

- Official model card: https://huggingface.co/Wan-AI/Wan2.2-I2V-A14B-Diffusers
- Official Wan2.2 repository/license: https://github.com/Wan-Video/Wan2.2

The public Space is operated by a third party. Model licensing does not by itself establish the Space operator's data retention/privacy practices, service availability, or ownership terms for the hosting service. Do not upload confidential/private material. Prefer original Studio-created still frames and prompts.

## Production constraints

- This is image-to-video, not text-to-video. A consistent, high-quality original first frame is required.
- The current Space is configured for 16 fps and 8–80 frames (roughly 0.5–5 seconds), with dimensions bounded by 480–832 pixels. It is suitable for short animated shots, not a complete finished long-form video.
- Its UI default is 6 inference steps; higher steps increase GPU runtime. Start with a short 2-second test and a low step count, then inspect output quality.
- Build a complete video by combining multiple approved shots, original voice/music, captions and sound design in post-production. Do not stretch one short generated shot into a full episode.
- Each exported file must pass the Studio media audit and human visual/audio QA before any publishing approval.
- The free quota is not a guaranteed commercial service. If the Space is unavailable or the quota is exhausted, queue the task and continue with other production work. Do not switch to a paid service.

## LTX-2.5 alternative: not yet selected

LTX-2.5 has a newer Community License with royalty-free commercial production use for entities below USD 10 million annual revenue, subject to its use restrictions. However, the available public ZeroGPU LTX-2.5 demos inspected on 2026-12-28 require a Space owner HF_TOKEN with gated-model access. This makes them less immediately usable than the public Wan2.2 Space. The official LTX-2.5 model page requires a user to log in and accept its terms before model access.

- Model and license: https://huggingface.co/Lightricks/LTX-2.5
- License: https://github.com/Lightricks/LTX-2/blob/main/LICENSE-2_x
- Example demo requiring owner token: https://huggingface.co/spaces/munavirkk/ltx-2-5-video-studio

Important license distinction: the older LTX-Video 0.9.x RAIL-M license is research-only. Do not use the older official LTX Video Fast Space for monetized Studio output unless a separate commercial permission is obtained. It is not the selected route.

## Live API access check — 2026-12-28

The Space's published `agents.md` was fetched and inspected. It explicitly states that anonymous API calls fail with `You have exceeded your ZeroGPU runs limit`; requests require an `X-HF-Authorization: Bearer <HF_TOKEN>` header, and the token consumes the user's own quota. The app exposes a Gradio API, but the public API is not anonymously callable. Do not attempt to bypass this limit or use another person's token.

- Agent instructions: https://huggingface.co/spaces/zerogpu-aoti/wan2-2-fp8da-aoti-faster/agents.md
- API info endpoint: https://zerogpu-aoti-wan2-2-fp8da-aoti-faster.hf.space/gradio_api/info

## Owner action required

1. Open the public Wan2.2 Space while signed into the owner's Hugging Face account: https://huggingface.co/spaces/zerogpu-aoti/wan2-2-fp8da-aoti-faster
2. If using the UI, sign in and try a short non-confidential 2-second test from an original Studio still image. If the Space rejects the account/quota, stop; do not purchase credits.
3. If the operator is to call the Gradio API, the owner must provide an authorized HF token through a secure secret/vault mechanism, never in chat or GitHub. The token must have only the minimum required access. No secure secret handoff is currently configured for this Studio workflow.
4. Download the MP4 and place it in the Studio media workspace for codec, duration, resolution, aspect ratio, playback and visual QA.

No API token, paid credit or subscription has been used. No generation has yet been performed, so no video asset is claimed as complete.


## Fresh zero-cost route audit — 2027-01-01

The earlier Wan 2.2 conclusion remains unchanged: the public Space is documented as free, but its API instructions require an owner HF token for the user's own quota. The current authorized Studio secrets do not expose an HF token, so no generation is attempted. The documented free quota is 2 minutes/day anonymous or 5 minutes/day on a free account; this is a small shared quota, not a production pipeline. See https://huggingface.co/docs/hub/spaces-zerogpu and https://huggingface.co/docs/hub/spaces-agents.

Other routes checked:
- Canva H3 Max: monthly AI quota exhausted; reset reported as 2027-01-20 UTC. No retry or paid upgrade.
- Runway: connected Free workspace has 480 plan credits but no available video-generation model in the fresh model listing. Do not upgrade.
- Google Gemini video API: Composio Instant tool is explicitly priced at $0.023/sec at 360p; no use.
- Google Vids: official Google offer allows up to 25 AI video generations at no cost through 2027-01-31 for personal Google/Workspace accounts: https://blog.google/products-and-platforms/products/workspace/vids-25-videos-offer/. However, the connected Google Drive integration has no Vids-create action. Current browser automation is metered and TinyFish wallet was read-only checked at -$2.288 USD with auto-reload unconfigured; do not use or top up.
- Google Flow: official help lists 50 daily credits for non-subscribers, but only through the interactive Flow UI; no authorized free cloud-generation API is exposed in the connected tools. https://support.google.com/flow/answer/16526234?hl=en
- Cloudflare Workers AI video models are third-party billable providers, not covered by the Workers Free 10,000-Neuron daily allocation. Example: FLUX 3 Video HD is $0.15/video; Gemini Omni output is $12 per 1M tokens. https://developers.cloudflare.com/ai/models/black-forest-labs/flux-3-video/ and https://developers.cloudflare.com/ai/models/google/gemini-omni-1-2-flash/ and https://developers.cloudflare.com/workers-ai/platform/pricing/

Conclusion: no currently authorized, callable, zero-cost cloud route for full Fun/Kid episodes was found on 2027-01-01. Keep those items BLOCKED until an actual free generation route can be invoked without owner credentials, paid wallet use or a manual browser session. Continue with the existing free GitHub Actions Blender proof pipeline for short 3D prototypes, but do not claim a full episode from a short proof.


## Additional free-route audit — 2027-01-01 19:42 UTC

### ReelSDK
- Public page claims 2 free no-sign-up shorts/day, 30–60s, 1080x1920, no card; after that $0.30/short. The free no-sign-up route offers six English voices and ten Spanish voices, not Latvian/Russian. It creates a finished slideshow-style short with AI pictures, voice, captions and music, not premium 3D animation. Source: https://reelsdk.com/best/ai-text-to-video-generators-no-sign-up/
- Terms say users keep rights to inputs and outputs, and its music is CC0; files are deleted after 7 days and links are public to anyone who has them. API access requires Google sign-in and an API key; prepaid credit starts at $5, with a limited $0.50 free credit for the first 3 new accounts per IP/day. Sources: https://reelsdk.com/terms and https://reelsdk.com/privacy
- No ReelSDK connector is available in authorized tools; the no-sign-up web form requires browser interaction, and the available browser wallet is negative. Do not use an undocumented endpoint or create a new account. Not currently callable in this automation.

### IMA Studio
- Landing page advertises free/no-card video generation, but also refers to free-trial eligibility and paid model credits. Source: https://imastudio.com/ai-video-generator
- Terms retain user ownership but explicitly say AI output rights depend on law, Ima gives no guarantee of commercial suitability, and user is solely responsible for legal risk. Ima may use content in aggregated/anonymized form to improve services; public sharing grants additional promotional/display rights. Sources: https://imastudio.com/terms-and-conditions
- This is not a sufficiently clear commercial-use/privacy basis for Gatisjonaks Studio's business content. Do not submit Studio scripts, characters or audio.

### Conclusion
No new authorized zero-cost route for full Fun/Kid episodes was found. ReelSDK is limited to short 30–60s English/Spanish slideshow-style videos and is not callable without browser interaction; IMA Studio's terms are too ambiguous for commercial Studio use. Keep the existing €0 constraint. Continue the GitHub Actions Blender proof pipeline for Mechanic, and do not claim a full episode from a short proof.


## Procedural Blender render route — 2027-01-01

A separate €0 procedural 3D route is now available through the existing public GitHub repository's standard `ubuntu-latest` Actions runner. GitHub's current official billing documentation says standard GitHub-hosted runners in public repositories are free and unlimited; larger runners are billable and are not used here. Sources: https://docs.github.com/en/actions/how-tos/write-workflows/choose-where-workflows-run/choose-the-runner-for-a-job and https://docs.github.com/en/billing/concepts/product-billing/github-actions

- Mechanic proof: run 53186883421 completed and exported three 8-second Blender 5.0.1 MP4s (LV/RU/EN). Technical metadata and full decode passed. Editorial QA did not pass: the 8-second close-up is not the complete 60–75 second airflow explanation. Detailed report: [mechanic_cloud_render_qa_2027-01-01.md](../reports/mechanic_cloud_render_qa_2027-01-01.md).
- Kid proof pipeline: `.github/workflows/kid-video-factory.yml` + `production/render/kid_bunny_stars.py`. Current run 53190788388 is rendering a 30-second vertical 3D bunny short, then it will create separate LV/RU/EN voice exports and run codec/duration/decode checks. No completed artifact or editorial approval is claimed until the run and media inspection finish.
- The Blender route is procedural scene rendering, not text-to-video AI. It can produce short original 3D prototypes without paid credits. It does not magically supply approved series models, natural dialogue, cleared music or long-form story continuity.
- Fun EP02 has been rewritten to follow the canonical Rūdis/Buksis/Lucis Production Bible and the EP01 cliffhanger. Full render remains blocked until approved character models/turnarounds are available and the original Music master is verified.
- Kid's priority pilot “The Missing Blue Flower” has a canonical 4-minute script. Existing Drive drafts are 15.999-second portrait MP4s, while the launch document describes a 10-second landscape draft; inspect the actual visuals/source assets before reuse. No approved Rabbit/Bird model sheets or Music master have been verified.
- Keep all generated assets private. Full playback, visual continuity, dialogue/music rights and adult/owner review remain required before publication. €0 spent.

This route supersedes only the claim that no callable free 3D render path exists for short proofs. It does not supersede the conclusion that no free, authorized generative AI route for complete premium Fun/Kid episodes has been found.
