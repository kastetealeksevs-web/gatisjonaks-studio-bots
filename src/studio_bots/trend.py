from __future__ import annotations

import json
from datetime import date
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[2]
SIGNALS = ROOT / "data" / "market_signals.json"


def audit_trend_observations(rows: list[dict], today: date | None = None) -> dict:
    today = today or date.today()
    accepted = []
    rejected = []
    for index, row in enumerate(rows, start=1):
        topic = str(row.get("topic", "")).strip()
        platform = str(row.get("platform", "")).strip()
        observation = str(row.get("observation", "")).strip()
        source_url = str(row.get("source_url", "")).strip()
        observed_at = str(row.get("observed_at", "")).strip()
        reason = []
        try:
            observed_date = date.fromisoformat(observed_at)
        except ValueError:
            observed_date = None
            reason.append("observed_at must be YYYY-MM-DD")
        parsed = urlparse(source_url)
        if parsed.scheme != "https" or not parsed.netloc:
            reason.append("source_url must be a public HTTPS URL")
        if not topic or not platform or not observation:
            reason.append("topic, platform and observation are required")
        if observed_date and observed_date > today:
            reason.append("observed_at cannot be in the future")
        if reason:
            rejected.append({"row": index, "reasons": reason})
            continue
        age_days = (today - observed_date).days
        accepted.append({
            "topic": topic,
            "platform": platform,
            "observation": observation,
            "source_url": source_url,
            "observed_at": observed_date.isoformat(),
            "age_days": age_days,
            "freshness": "recent" if age_days <= 14 else "older",
        })
    return {
        "accepted_count": len(accepted),
        "rejected": rejected,
        "observations": accepted,
        "source_note": "Only supplied public observations are audited; this module does not scrape live trends or claim popularity.",
    }


def run() -> int:
    data = json.loads(SIGNALS.read_text(encoding="utf-8")) if SIGNALS.exists() else {"trends": []}
    report = audit_trend_observations(data.get("trends", []))
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 1 if report["rejected"] else 0


if __name__ == "__main__":
    raise SystemExit(run())
