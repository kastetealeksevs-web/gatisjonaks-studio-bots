from __future__ import annotations

import argparse
import json
import re
from datetime import date, datetime
from pathlib import Path
from urllib.error import URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[2]
SIGNALS = ROOT / "data" / "market_signals.json"
ATOM = "{http://www.w3.org/2005/Atom}"
YT = "{http://www.youtube.com/xml/schemas/2015}"
CHANNEL_ID = re.compile(r"^UC[A-Za-z0-9_-]{22}$")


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
        from urllib.parse import urlparse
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
        "source_note": "Public competitor uploads are sourced from YouTube channel RSS; views, ranking and audience performance are not inferred.",
    }


def fetch_youtube_uploads(sources: list[dict], timeout: int = 15) -> tuple[list[dict], list[dict]]:
    rows, errors = [], []
    for source in sources:
        name = str(source.get("name", "")).strip()
        channel_id = str(source.get("channel_id", "")).strip()
        if not name or not CHANNEL_ID.fullmatch(channel_id):
            errors.append({"name": name or "unnamed", "reason": "a name and valid 24-character YouTube channel ID are required"})
            continue
        url = "https://www.youtube.com/feeds/videos.xml?" + urlencode({"channel_id": channel_id})
        request = Request(url, headers={"User-Agent": "GatisjonaksStudioBot/1.0"})
        try:
            with urlopen(request, timeout=timeout) as response:
                root = ET.fromstring(response.read())
        except (OSError, URLError, TimeoutError, ET.ParseError) as exc:
            errors.append({"name": name, "reason": str(exc)[:240]})
            continue
        for entry in root.findall(f"{ATOM}entry"):
            title = (entry.findtext(f"{ATOM}title") or "").strip()
            video_id = (entry.findtext(f"{YT}videoId") or "").strip()
            published = (entry.findtext(f"{ATOM}published") or "").strip()
            if not title or not video_id or not published:
                continue
            try:
                observed = datetime.fromisoformat(published.replace("Z", "+00:00")).date().isoformat()
            except ValueError:
                continue
            rows.append({
                "name": name,
                "platform": "YouTube",
                "observation": "New public video: " + title,
                "source_url": "https://www.youtube.com/watch?" + urlencode({"v": video_id}),
                "observed_at": observed,
            })
    return rows, errors


def main() -> int:
    parser = argparse.ArgumentParser(description="Audit public competitor observations or monitor YouTube channel RSS feeds")
    parser.add_argument("--live", action="store_true", help="Fetch public uploads for configured YouTube competitor channel IDs")
    parser.add_argument("--input", help="Optional JSON file containing a competitors array")
    parser.add_argument("--output", help="Optional JSON report path")
    args = parser.parse_args()
    try:
        source = Path(args.input).expanduser() if args.input else SIGNALS
        data = json.loads(source.read_text(encoding="utf-8")) if source.exists() else {"competitors": []}
        sources = data.get("competitors", [])
        if not isinstance(sources, list):
            raise ValueError("JSON input must contain a competitors array")
        if args.live:
            rows, source_errors = fetch_youtube_uploads(sources)
        else:
            rows, source_errors = sources, []
        report = audit_competitor_observations(rows)
        report["configured_sources"] = len(sources)
        report["source_errors"] = source_errors
    except (OSError, UnicodeError, json.JSONDecodeError, ValueError) as exc:
        parser.error(f"Competitor monitoring failed: {exc}")
    rendered = json.dumps(report, ensure_ascii=False, indent=2)
    if args.output:
        destination = Path(args.output).expanduser()
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_text(rendered + "\n", encoding="utf-8")
    print(rendered)
    return 1 if report["rejected"] or report["source_errors"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
