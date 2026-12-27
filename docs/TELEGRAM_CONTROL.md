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