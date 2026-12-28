# Gatisjonaks Studio Bots

Bezmaksas Python rīku komplekts četru kanālu satura darba plūsmai: Music, Fun, Kid un Mechanic.

## Ko šie boti dara

- **Planner/Audit bot** pārbauda satura rindas laukus, kanālu nosaukumus, termiņus un publicēšanas apstiprinājumus.
- **Production QA bot** pārbauda, vai norādītie video faili eksistē, vai nav tukši, un vai pieejams `ffprobe`, pārbauda to tehnisko informāciju.
- **Metadata bot** no satura rindas izveido publicēšanas pakotni Markdown formātā.
- **Analytics bot** apkopo no platformām eksportētu CSV statistiku, aprēķina skatījumu un iesaistes rādītājus.
- **Scheduler bot** palaiž ikdienas auditu GitHub Actions vidē un saglabā atskaiti kā artefaktu.
- **Botu komandas reģistrs** parāda visu 13 moduļu pārbaudīto statusu ar `python -m studio_bots.cli team`.

## Botu komandas statusa nozīme

`working` nozīmē pārbaudītu darbību, `partial` nozīmē daļēji ieviestas funkcijas, bet `planned` nozīmē, ka modulis vēl nav uzbūvēts. Reģistrs ir caurspīdīgs progresa panelis, nevis apgalvojums, ka visi 13 boti jau darbojas autonomi.

## Svarīgi ierobežojumi

Šī sistēma pati nerada premium 3D video un tai nav bezmaksas universāla LLM API. Idejas un scenārijus sagatavo esošie ChatGPT darba procesi/automatizācijas; šis Python slānis tos strukturē, pārbauda un sagatavo. Publicēšana ir drošības režīmā: kods neko nepublicē un neprasa platformu paroles vai API atslēgas. Platformu publicēšanas integrācijas pievienojamas tikai pēc oficiālo API atļauju un bezmaksas kvotu pārbaudes.

## Ātra palaišana

```bash
python -m studio_bots.cli audit
python -m studio_bots.cli team
python -m studio_bots.cli package --id fun-angel-ep01
python -m studio_bots.cli media --path media/episode.mp4
python -m studio_bots.cli analytics --csv data/analytics.csv
```

Python 3.11+, tikai standarta bibliotēka. `ffprobe` nav obligāts, bet dod detalizētāku video pārbaudi.

## Satura rindas rediģēšana

Rediģē `data/content_queue.json`. Katram ierakstam vajag `id`, `channel`, `title`, `language`, `status`, `caption`, `hashtags`, `asset_path`, `publish_approved`. Statusi: `idea`, `script_ready`, `asset_ready`, `qa_passed`, `ready_to_publish`, `published`. `published` drīkst iestatīt tikai pēc faktiskas platformas pārbaudes.

## Kanāli

- Gatisjonak Music
- Gatisjonaks Fun
- Gatisjonaks Kid
- Gatisjonaks Mechanic

Budžets: 0 €. Neievieto repozitorijā paroles, tokenus vai privātus video failus.

## Operations, growth and finance workflows

Run a weekly operations brief:

```bash
python -m studio_bots.cli ops-report
python -m studio_bots.cli production-audit
```

The brief combines the four-channel queue with user-supplied trend observations, competitor observations and measurable growth experiments. It does not claim to scrape platforms or discover live trends automatically. Add dated, sourced observations to `data/market_signals.json`. The latest connected-account analytics snapshot is in `reports/platform_metrics_snapshot_2026-12-28.md`; connector values with missing or inconsistent fields are explicitly flagged, not treated as verified totals.

Track actual income and costs:

```bash
python -m studio_bots.cli revenue
```

Record verified amounts in `data/revenue.csv`. Keep `income_eur` as legacy gross income (or fill `gross_eur`), and record `platform_fee_eur`, `processor_fee_eur`, `cost_eur`, `payout_status`, `payout_method`, `payout_reference` and `evidence_ref` where available. The report reconciles gross income, fees, other costs, net income and payout states. No revenue is assumed.

The publication gate stays manual. The system can prepare and audit a publication package, but it does not post without official platform API access and explicit human approval. The project remains €0-budget; no paid services are enabled.


## Monetisation — immediate priority

Monetisation is an active workstream, not a future-only phase. The verified platform requirements, account eligibility gates, payout constraints and next actions are tracked in:

- `marketing/KOFI_PAGE_COPY.md` (prepared direct-support page copy; owner must connect PayPal)
- `docs/MONETISATION_NOW.md`
- `docs/MONETISATION_READINESS_MATRIX.md`
- `docs/OWNER_ACTIONS.md` (only owner-only account approvals, with direct links)
- `config/monetization.json`

Do not mark a revenue route active until the platform/account is approved and a real earning event is recorded. Do not commit payout email addresses, credentials or account identifiers. PayPal is a preferred destination only where the platform officially supports it and the fee/payout rules make sense. Amazon.ie currently pays by bank transfer with a minimum threshold, not PayPal.


## Pilnais biznesa stāvoklis un autonomā turpināšana

- `docs/BUSINESS_STATUS.md` ir kanoniskā tabula par paveikto, procesā esošo, bloķēto un vēl nesākto visos četros kanālos, tehniskajā infrastruktūrā un monetizācijā.
- `docs/VIDEO_RENDERING_ZERO_GPU.md` dokumentē pārbaudīto €0 Wan 2.2 ZeroGPU kandidātu, Apache 2.0 licenci, ikdienas kvotu un ražošanas ierobežojumus.
- `AUTONOMOUS_STUDIO_RULES.txt` nosaka, ka operators katrā V, atsākšanā un jaunā sarunā pilnībā pārlasa noteikumus un biznesa statusu, pārbauda pierādījumus un turpina no nākamā nepabeigtā uzdevuma.
