from __future__ import annotations

BOTS = [
    ("Studio Manager", "Coordinates the work queue and checks", "working", "Queue snapshot, per-channel counts, duplicate-ID and unknown-channel checks implemented in studio_manager.py with unit tests."),
    ("Views", "Reads real platform performance and retention", "working", "Strict CSV ingestion, non-negative metric validation, rejected-row reporting and engagement aggregation implemented in views.py with unit tests; live platform APIs remain unconnected."),
    ("Growth", "Plans measurable organic growth experiments", "partial", "Zero-cost 7-day experiment planner implemented in growth.py; awaiting verified per-channel baseline CSV and experiment outcome tracking."),
    ("Trend", "Reviews dated trend observations", "partial", "HTTPS source/date/freshness validator implemented in trend.py; live trend collection is not connected."),
    ("Competitor", "Reviews public competitor observations", "partial", "HTTPS source/date/freshness validator implemented in competitor.py; no automated competitor feed or scraping is connected."),
    ("Content", "Creates briefs, captions and publishing metadata", "partial", "Validated queue-to-metadata package implemented in content.py with no-publish guard; AI caption generation and platform-specific adaptation remain."),
    ("Video", "Builds and validates video assets", "partial", "ffprobe-based vertical 9:16 resolution, frame-rate, duration and audio-stream QA implemented in video.py; video rendering is not implemented."),
    ("Voice", "Generates narration from a local Piper model", "partial", "Piper wrapper now rejects empty text and verifies non-empty WAV output; tests cover success/failure paths, but real model/runtime and multilingual pronunciation remain unverified."),
    ("Publishing", "Checks publication readiness and approval gates", "partial", "Explicit approval, QA evidence, asset and destination-account gate implemented in publishing.py; platform upload/API integration remains disabled."),
    ("Analytics", "Aggregates and reports performance data", "partial", "Cross-channel CSV summaries, daily views and top-video ranking implemented in analytics.py; live platform ingestion and dashboards remain."),
    ("Monetization", "Tracks revenue and costs", "partial", "Evidence-gated EUR reconciliation in monetization.py counts only cleared payments with evidence_ref; payment-platform feeds remain unconnected."),
    ("Quality", "Checks assets and workflow rules", "partial", "Technical media evidence and channel-specific visual/audio/rights/safety sign-off gate implemented in quality.py; human reviews still required."),
    ("Telegram Control", "Accepts commands and reports workflow status", "working", "Telegram webhook and command menu respond; commands dispatch limited GitHub workflows.")
]

def print_team_status() -> int:
    print("GATISJONAKS STUDIO BOT TEAM")
    print("Status: working = verified; partial = some functions exist; planned = not built")
    for name, purpose, status, detail in BOTS:
        print(f"[{status.upper():7}] {name}: {purpose}")
        print(f"          {detail}")
    print(f"\nTotal modules: {len(BOTS)}")
    print(f"Working: {sum(x[2] == 'working' for x in BOTS)} | Partial: {sum(x[2] == 'partial' for x in BOTS)} | Planned: {sum(x[2] == 'planned' for x in BOTS)}")
    return 0
