# Gatisjonaks Studio — monetisation-first operating plan

This is an execution specification, not a claim that monetisation is already active. The business objective is to activate legitimate revenue as early as each channel/platform permits, while keeping operating spend at EUR 0.

## Non-negotiable business target

- Four operating brands: Gatisjonak Music, Gatisjonaks Fun, Gatisjonaks Kid, Gatisjonaks Mechanic.
- Premium 3D/immersive production target. Do not publish low-quality placeholders as finished work.
- Monetisation is a current workstream, not a distant phase.
- Record only real, verified earnings and costs. Never fabricate revenue, views, audience, eligibility or payout events.
- Route eligible platform payouts to the owner's approved PayPal account where the platform supports PayPal and the account passes its checks. The account address supplied by the owner is held in private configuration only and must never be committed here.
- Minimise payout fees and platform-held balances subject to platform minimums, payout schedules, tax rules and account eligibility. Do not send uneconomic one-cent transfers or create artificial transactions.

## Fastest direct-support route: Ko-fi → owner's PayPal

Ko-fi is the first direct-support route to set up because it sends each supporter payment directly to the connected PayPal or Stripe account, without a Ko-fi-held balance or minimum payout. Ko-fi Free mode charges 0% service fee on one-time tips; PayPal/Stripe processing fees still apply. Important: Ko-fi currently starts new creators in Contributor status, which charges 5% on one-time tips. The owner must explicitly opt out of Contributor/Standard mode in Payment Settings to use Free mode and the 0% one-time-tip rate. Keep EUR as the page currency to avoid unnecessary currency conversion. Set a sensible suggested support amount (for example €3 or €5), not €0.01, because fixed payment-processing fees make tiny payments uneconomic. The owner must create the page and connect PayPal. Do not mark this route live until the page is public and a real test payment is reconciled.

Prepared page copy: `marketing/KOFI_PAGE_COPY.md`.

Official references:
- https://help.ko-fi.com/hc/en-us/articles/360002506494-Does-Ko-fi-take-a-fee
- https://help.ko-fi.com/hc/en-us/articles/115003980093-How-do-I-get-paid
- https://help.ko-fi.com/hc/en-us/articles/29745501815709-Beginner-FAQs

## Revenue tracks to activate in parallel

1. **Direct support (Ko-fi → PayPal)** — create the page, use EUR, explicitly opt out of the default Contributor/Standard mode to select Free (0% one-time-tip service fee), connect PayPal, test and reconcile.
2. **Platform creator monetisation** — check eligibility, country availability, age/account requirements, minimum audience/watch thresholds, payout methods and tax onboarding for each connected account. Apply as soon as eligible.
2. **Affiliate revenue** — identify relevant, reputable affiliate programmes for each channel (music tools, creator gear, family-safe educational products, automotive tools/parts). Apply only where the programme permits the channel's content and audience. Disclose affiliate relationships clearly.
3. **Direct commercial offers** — prepare a media kit and simple rate card for sponsorships, product demonstrations and licensed original music. Do not claim audience figures that have not been verified.
4. **Owned digital products/licensing** — prepare original music licensing and useful digital assets only where rights are clear. Kid content must not use manipulative purchase prompts or collect children's personal data.
5. **Audience conversion** — create consistent calls to action and a compliant link hub. No spam, fake engagement, purchased followers or misleading claims.

## Channel-specific first commercial angles

- Music: original-track licensing, streaming distribution where a genuinely free route exists, creator-use licences and music-related affiliate links.
- Fun: sponsorships and suitable creator/entertainment affiliate links once audience data supports an offer.
- Kid: parent/teacher-facing educational resources and carefully vetted family-safe sponsorships. No behavioural advertising assumptions about children.
- Mechanic: tool/parts affiliate links, sponsored demonstrations and practical digital guides. Clearly separate editorial opinions from paid placements.

## Required automation

- Maintain a revenue ledger with source, channel, gross amount, currency, fees, net amount, date, payout threshold/status and evidence reference.
- Import platform statements/exports or official APIs only. No scraping private dashboards or storing passwords.
- Alert in Telegram when a payout becomes eligible, is requested, is paid, fails or needs owner action.
- Reconcile platform gross revenue, fees, payout amount and PayPal receipt. A payout is complete only after receipt is verified.
- Keep secrets and payout-account details in Cloudflare/GitHub secret storage, never in repository files.
- Keep manual approval for applications, contracts, tax declarations, bank/PayPal changes and any financial transfer.

## Current verified implementation

- EUR revenue CSV and a local summary command exist.
- Live platform revenue feeds, payout integrations, PayPal reconciliation, affiliate accounts, sponsorship sales and platform creator monetisation are not yet connected.
- Therefore current verified business revenue remains unconfirmed. Do not report revenue until evidence is recorded.

## Execution order (start now)

1. Owner creates the Ko-fi page and connects PayPal using the prepared copy; verify a test receipt and fees.
2. Build a platform-by-platform eligibility and payout matrix for every connected channel/account.
2. Prepare monetisation application checklists and direct links; mark only verified eligibility.
3. Create affiliate shortlist and application-ready channel descriptions/disclosures.
4. Prepare a truthful one-page media kit using verified analytics only.
5. Implement ledger schema, payout-state tracking and Telegram alerts.
6. Connect only official, approved APIs or imports; test reconciliation with zero-value/sandbox data before live financial actions.

## Acceptance criteria

A revenue track is marked active only when the account/programme is approved, the earning method is live, a real eligible event exists, and the ledger can reconcile it. A payout track is marked working only after an actual payout is received and matched to its source. Planning documents alone do not count as revenue.
