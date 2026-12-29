from __future__ import annotations

import argparse
import json
import re
from datetime import date
from email.utils import parsedate_to_datetime
from pathlib import Path
from urllib.error import URLError
from urllib.parse import urlparse
from urllib.request import Request, urlopen
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[2]
SIGNALS = ROOT / "data" / "market_signals.json"
GOOGLE_TRENDS_RSS = "https://trends.google.com/trending/rss"


def audit_trend_observations(rows: list[dict], today: date | None = None) -> dict:
    today = today or date.today()
    accepted = []
    rejected = []
    for index, row in enumerate(rows, start=1):
        if not isinstance(row, dict):
            rejected.append({"row": index, "reasons": ["observation must be an object"]})
            continue
        topic = str(row.get("topic", "")).strip()
        platform = str(row.get("platform", "")).strip()
        observation = str(row.get("observation", "")).strip()
        source_url = str(row.get("source_url", "")).strip()
        observed_at = str(row.get("observed_at", "")).strip()
        reason = []
        try:
            if not re.fullmatch(r"\\d{4}-\\d{2}-\\d{2}", observed_at):
                raise ValueError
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
        "source_note": "Trend observations are sourced from supplied data or Google Trends RSS; this is a search-interest signal, not proof of video-platform popularity.",
    }


def fetch_google_trends(geo: str = "IE", timeout: int = 15) -> list[dict]:
    if not isinstance(geo, str):
        raise ValueError("geo must be a two-letter ASCII country code, for example IE or LV")
    geo = geo.strip().upper()
    if not re.fullmatch(r"[A-Z]{2}", geo):
        raise ValueError("geo must be a two-letter country code, for example IE or LV")
    if not isinstance(timeout, (int, float)) or timeout <= 0:
        raise ValueError("timeout must be a positive number of seconds")
    request = Request(
        f"{GOOGLE_TRENDS_RSS}?geo={geo}",
        headers={"User-Agent": "GatisjonaksStudioBot/1.0 (+https://github.com/kastetealeksevs-web/gatisjonaks-studio-bots)"},
    )
    with urlopen(request, timeout=timeout) as response:
        payload = response.read()
    root = ET.fromstring(payload)
    rows = []
    for item in root.findall("./channel/item"):
        title = (item.findtext("title") or "").strip()
        link = (item.findtext("link") or "").strip()
        pub_date = (item.findtext("pubDate") or "").strip()
        if not title or not link or not pub_date:
            continue
        try:
            observed = parsedate_to_datetime(pub_date).date().isoformat()
        except (TypeError, ValueError, OverflowError):
            continue
        rows.append({
            "topic": title,
            "platform": "Google Trends",
            "observation": "Trending search query from Google Trends RSS; position in feed: " + str(len(rows) + 1),
            "source_url": link,
            "observed_at": observed,
        })
    return rows


def main() -> int:
    parser = argparse.ArgumentParser(description="Audit Studio trend observations or collect Google Trends RSS")
    parser.add_argument("--live", action="store_true", help="Fetch the free Google Trends RSS feed")
    parser.add_argument("--geo", default="IE", help="Two-letter country code for the RSS feed (default: IE)")
    parser.add_argument("--input", help="Optional JSON file containing a trends array")
    parser.add_argument("--output", help="Optional JSON report path")
    args = parser.parse_args()
    try:
        if args.live:
            rows = fetch_google_trends(args.geo)
        else:
            source = Path(args.input).expanduser() if args.input else SIGNALS
            data = json.loads(source.read_text(encoding="utf-8")) if source.exists() else {"trends": []}
            rows = data.get("trends", [])
            if not isinstance(rows, list):
                raise ValueError("JSON input must contain a trends array")
        report = audit_trend_observations(rows)
    except (OSError, UnicodeError, json.JSONDecodeError, ET.ParseError, URLError, TimeoutError, ValueError) as exc:
        parser.error(f"Trend collection failed: {exc}")
    rendered = json.dumps(report, ensure_ascii=False, indent=2)
    if args.output:
        destination = Path(args.output).expanduser()
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_text(rendered + "\n", encoding="utf-8")
    print(rendered)
    return 1 if report["rejected"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
