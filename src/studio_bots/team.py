from __future__ import annotations

BOTS = [
    ("Studio Manager", "Coordinates the work queue and checks", "partial", "Daily audit and controlled continuation workflows exist; no autonomous decision engine."),
    ("Views", "Reads real platform performance and retention", "partial", "CSV totals and engagement rate work; live platform APIs and retention are not connected."),
    ("Growth", "Turns performance findings into organic growth experiments", "planned", "No experiment engine or platform execution yet."),
    ("Trend", "Collects and scores current trends", "planned", "No live trend data source connected."),
    ("Competitor", "Tracks public competitor content and patterns", "planned", "No collection or comparison pipeline yet."),
    ("Content", "Creates briefs, captions and publishing metadata", "partial", "Music campaign pack and metadata package exist; full AI content pipeline is not connected."),
    ("Video", "Builds and validates video assets", "partial", "Media file validation exists; automated premium video rendering is not implemented."),
    ("Voice", "Generates narration from a local Piper model", "partial", "A Piper wrapper exists; CLI integration and model/runtime verification remain."),
    ("Publishing", "Publishes through approved official platform APIs", "planned", "Publishing is deliberately disabled; official API permissions are not connected."),
    ("Analytics", "Aggregates and reports performance data", "partial", "CSV aggregation exists; automated platform ingestion and dashboards remain."),
    ("Monetization", "Tracks eligible revenue and opportunities", "planned", "No platform revenue connections or financial ledger."),
    ("Quality", "Checks assets and workflow rules", "partial", "Queue checks and basic media validation exist; premium visual/audio QA is not automated."),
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
