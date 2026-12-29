from __future__ import annotations

BOTS = [
    ("Telegram Control", "Receives commands, runs bounded AI status analysis and returns Studio reports", "working", "Cloudflare Worker command paths /status, /boti, /atskaite, /agent and /dziesma are covered by Node integration tests; webhook secret and chat allowlist are enforced. Workflow dispatch remains deliberately manual because the deployed GitHub token lacks Actions: write."),
    ("Studio Manager", "Coordinates the work queue and checks channel readiness", "working", "Validates queue schema, required fields, duplicate IDs, unknown channels and auto-publish guard; saves JSON reports."),
    ("Views", "Aggregates exported platform performance metrics", "working", "Strict CSV ingestion, non-negative integer metrics, invalid-row reporting and engagement aggregation; live platform APIs are intentionally not claimed."),
    ("Growth", "Plans measurable organic growth experiments", "working", "Validates finite channel baselines and creates bounded 7-day organic experiments; actual channel baselines and measured outcomes remain owner data inputs."),
    ("Trend", "Collects and validates public trend signals", "working", "Fetches free Google Trends RSS by country, parses dated entries and checks source/freshness; live IE RSS endpoint was reachable."),
    ("Competitor", "Monitors public benchmark YouTube uploads", "working", "Free YouTube RSS plus yt-dlp fallback collects public uploads without a paid API or secret. Live CI collected 20 dated-or-explicitly-undated uploads across all four configured benchmark channels with zero source errors; unknown upload dates are never presented as confirmed publication dates."),
    ("Content", "Generates channel-safe multilingual captions and metadata", "working", "Deterministic LV/RU/EN caption templates for all four channels, normalized hashtags and no-publish guard; no paid AI API required."),
    ("Video", "Renders and validates vertical video assets", "working", "FFmpeg 1080x1920 H.264/AAC 30fps renderer and ffprobe validation; real render round-trip passed in CI."),
    ("Voice", "Generates Latvian, Russian and English narration", "working", "Free eSpeak NG fallback generated and validated real LV/RU/EN WAV files in CI; Piper remains an optional higher-quality engine when licensed models are supplied."),
    ("Publishing", "Checks asset, QA, account and owner approval gates", "working", "Requires real asset path, visual/audio QA evidence, destination-account reference and explicit owner approval; never uploads automatically."),
    ("Analytics", "Aggregates channel analytics and reports top videos", "working", "Validates exported CSV rows, rejects duplicates and malformed metrics, calculates channel/day totals and writes JSON reports."),
    ("Monetization", "Reconciles income, fees and costs", "working", "CSV ledger checks dates, EUR amounts and duplicate transactions; only cleared payments with evidence_ref count as verified revenue."),
    ("Quality", "Runs technical media and channel-specific QA gates", "working", "Uses ffprobe on actual assets and requires visual/audio evidence plus Music rights, Kid safety or Mechanic technical sign-off as applicable.")
]


def print_team_status() -> int:
    print("GATISJONAKS STUDIO BOT TEAM")
    print("Status: working = tested within documented scope; partial = blocked by missing external input or permission")
    for name, purpose, status, detail in BOTS:
        print(f"[{status.upper():7}] {name}: {purpose}")
        print(f"          {detail}")
    print(f"\nTotal modules: {len(BOTS)}")
    print(f"Working: {sum(x[2] == 'working' for x in BOTS)} | Partial: {sum(x[2] == 'partial' for x in BOTS)} | Planned: {sum(x[2] == 'planned' for x in BOTS)}")
    return 0
