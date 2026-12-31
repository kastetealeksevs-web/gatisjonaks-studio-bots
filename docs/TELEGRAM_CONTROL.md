# Telegram control bot

Deployed Worker endpoint: `https://gatisjonaks-studio-telegram.cgug-casino.workers.dev/`

This is a Cloudflare Worker webhook. It does not run on the phone and uses Telegram's official Bot API.

## Commands
- `/start` or `/help`: command list
- `/status`: last eight GitHub Actions runs
- `/turpinat`: dispatches the controlled continuation workflow

## Required secrets
Configure these as Cloudflare Worker secrets, never commit them:
- `TELEGRAM_BOT_TOKEN`: token from @BotFather
- `TELEGRAM_WEBHOOK_SECRET`: random string containing only A-Z, a-z, 0-9, underscore or hyphen
- `GITHUB_TOKEN`: fine-grained GitHub token with Actions: read and write for this repository
- `ALLOWED_CHAT_ID`: optional; recommended restriction to the owner's numeric Telegram chat ID

## Deployment
Deploy this folder as a Cloudflare Worker, then set the Telegram webhook to:
`https://api.telegram.org/bot<TOKEN>/setWebhook`
with JSON body:
`{"url":"https://<worker-name>.<account>.workers.dev/","secret_token":"<TELEGRAM_WEBHOOK_SECRET>"}`

Set secrets in Cloudflare dashboard or Wrangler secrets. Do not paste tokens into chat or GitHub files.

## Important limits
This Worker is event-driven, not a continuously running process. Telegram calls it when a message arrives. GitHub Actions performs scheduled work separately. The free Cloudflare Workers plan has request/CPU limits; it is not an unlimited video-rendering server. Heavy AI video generation remains a separate GPU requirement.

## Safety
The Telegram command only starts a workflow_dispatch job. It does not publish to social platforms or spend credits. Publishing remains approval-gated.

## Current command behavior and permission requirements — checked 2026-12-29

- /status: reads the latest eight GitHub Actions workflow runs.
- /atskaite: dispatches .github/workflows/weekly-operations.yml. A success reply means GitHub accepted the dispatch; the actual run and weekly-operations-brief artifact must still be checked.
- /turpinat: dispatches .github/workflows/continue.yml, which runs the Python project audit and unit tests. It does not continue this ChatGPT conversation.
- /boti: currently returns a static text registry. It does not execute live health checks for all 13 modules.
- /dziesma: dispatches the existing Music campaign workflow.
- /kanali: returns the channel overview.

## Fine-grained GitHub token permissions

For repository kastetealeksevs-web/gatisjonaks-studio-bots, the Worker calls GitHub endpoints to read workflow runs, read repository files, read issue #1 and dispatch workflows. The GITHUB_TOKEN secret therefore needs repository-scoped permissions:
- **Actions:** Read and write (read runs and dispatch weekly-operations.yml / continue.yml).
- **Contents:** Read (read docs/BUSINESS_STATUS.md).
- **Issues:** Read (read issue #1 for the bounded agent decision).

Do not grant organization-wide access. Do not paste the token into chat or commit it to GitHub. Update the Cloudflare Worker Secret only through the owner's secure account session. After updating, test /atskaite, verify the workflow run, and verify the artifact separately.

## Error handling and truthful status

A Telegram command response is not proof that the downstream workflow completed. A green GitHub audit is not proof that a video was rendered or published. The 13-module registry is not live health monitoring. Record each command, workflow URL, artifact URL and result separately.


## Studio Operator upgrade — 2026-12-31

- /operator and /agent invoke the bounded AI operator. It reads business status, content queue and recent GitHub runs, and may dispatch only the existing Mechanic cloud render workflow.
- /produce mechanic starts that render with duplicate-run and cooldown guards. /queue reports per-channel queue counts.
- Fun, Kid and Music rendering are explicitly reported as not yet wired; no false ready status.
- The operator never publishes, spends money, changes account permissions or touches owner-only actions.
- Scheduled cadence remains every six hours; it is not a continuous background process.
