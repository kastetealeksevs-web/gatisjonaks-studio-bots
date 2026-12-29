from __future__ import annotations

import json
from datetime import date
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[2]
SIGNALS = ROOT / "data" / "market_signals.json"


def audit_competitor_observations(rows: list[dict], today: date | None = None) -> dict:
    today = today or date.today()
    accepted, rejected = [], []
    for index, row in enumerate(rows, start=1):
        name = str(row.get("name", "")).strip()
        platform = str(row.get("platform", "")).strip()
        observation = str(row.get("observation", "")).strip()
        source_url = str(row.get("source_url", "")).strip()
        observed_at = str(row.get("observed_at", "")).strip()
        errors = []
        try:
            observed_date = date.fromisoformat(observed_at)
        except ValueError:
            observed_date = None
            errors.append("observed_at must be YYYY-MM-DD")
        parsed = urlparse(source_url)
        if parsed.scheme != "https" or not parsed.netloc:
            errors.append("source_url must be a public HTTPS URL")
        if not name or not platform or not observation:
            errors.append("name, platform and observation are required")
        if observed_date and observed_date > today:
            errors.append("observed_at cannot be in the future")
        if errors:
            rejected.append({"row": index, "reasons": errors})
            continue
        age = (today - observed_date).days
        accepted.append({
            "name": name,
            "platform": platform,
            "observation": observation,
            "source_url": source_url,
            "observed_at": observed_date.isoformat(),
            "age_days": age,
            "freshness": "recent" if age <= 30 else "stale",
        })
    return {
        "accepted_count": len(accepted),
        "rejected": rejected,
        "observations": accepted,
        "source_note": "Only supplied public competitor observations are audited; this module does not scrape or infer competitor performance.",
    }


def run() -> int:
    data = json.loads(SIGNALS.read_text(encoding="utf-8")) if SIGNALS.exists() else {"competitors": []}
    report = audit_competitor_observations(data.get("competitors", []))
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 1 if report["rejected"] else 0


if __name__ == "__main__":
    raise SystemExit(run())
