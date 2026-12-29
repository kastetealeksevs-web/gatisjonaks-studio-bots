from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
from datetime import date, datetime, timezone
from pathlib import Path
from urllib.error import URLError
from urllib.parse import urlencode, urlparse
from urllib.request import Request, urlopen
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[2]
SIGNALS = ROOT / "data" / "market_signals.json"
ATOM = "{http://www.w3.org/2005/Atom}"
YT = "{http://www.youtube.com/xml/schemas/2015}"
CHANNEL_ID = re.compile(r"^UC[A-Za-z0-9_-]{22}$")
HANDLE = re.compile(r"^@?[A-Za-z0-9._-]{3,30}$")


def resolve_youtube_channel_id(handle: str, timeout: int = 20) -> str:
    value = str(handle or "").strip()
    if not HANDLE.fullmatch(value):
        raise ValueError("a valid public YouTube handle is required")
    normalized = value if value.startswith("@") else "@" + value
    request = Request(
        "https://www.youtube.com/" + normalized,
        headers={"User-Agent": "Mozilla/5.0 (compatible; GatisjonaksStudioBot/1.0)"},
    )
    with urlopen(request, timeout=timeout) as response:
        html = response.read().decode("utf-8", "replace")
    patterns = (
        r'"channelId"\s*:\s*"(UC[A-Za-z0-9_-]{22})"',
        r"itemprop=['\"]channelId['\"]\s+content=['\"](UC[A-Za-z0-9_-]{22})['\"]",
        r'"externalId"\s*:\s*"(UC[A-Za-z0-9_-]{22})"',
    )
    for pattern in patterns:
        match = re.search(pattern, html)
        if match:
            return match.group(1)
    raise ValueError("YouTube channel page did not expose a canonical channel ID")


def audit_competitor_observations(rows: list[dict], today: date | None = None) -> dict:
    today = today or date.today()
    accepted, rejected = [], []
    for index, row in enumerate(rows, start=1):
        if not isinstance(row, dict):
            rejected.append({"row": index, "reasons": ["observation must be an object"]})
            continue
        name = str(row.get("name", "")).strip()
        platform = str(row.get("platform", "")).strip()
        observation = str(row.get("observation", "")).strip()
        source_url = str(row.get("source_url", "")).strip()
        observed_at = str(row.get("observed_at", "")).strip()
        errors = []
        try:
            if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", observed_at):
                raise ValueError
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
        item = {
            "name": name,
            "platform": platform,
            "observation": observation,
            "source_url": source_url,
            "observed_at": observed_date.isoformat(),
            "age_days": None if str(row.get("date_basis", "published")) == "observed" else age,
            "freshness": "unknown_upload_age" if str(row.get("date_basis", "published")) == "observed" else ("recent" if age <= 30 else "stale"),
            "date_basis": str(row.get("date_basis", "published")),
        }
        studio_channel = str(row.get("studio_channel", "")).strip()
        if studio_channel:
            item["studio_channel"] = studio_channel
        accepted.append(item)
    return {
        "accepted_count": len(accepted),
        "rejected": rejected,
        "observations": accepted,
        "source_note": "Uploads are sourced from public YouTube RSS or the free yt-dlp extractor. date_basis=observed means the upload date was not exposed and only the collection date is known; views and ranking are not inferred.",
    }


def fetch_scripthaul_uploads(
    sources: list[dict],
    api_key: str,
    timeout: int = 20,
) -> tuple[list[dict], list[dict]]:
    rows, errors = [], []
    for source in sources:
        name = str(source.get("name", "")).strip()
        channel_id = str(source.get("channel_id", "")).strip()
        studio_channel = str(source.get("studio_channel", "")).strip()
        if not name or not CHANNEL_ID.fullmatch(channel_id):
            errors.append({"name": name or "unnamed", "reason": "a display name and valid channel ID are required"})
            continue
        url = "https://api.scripthaul.com/v1/channels/latest?" + urlencode({"channel": channel_id})
        request = Request(url, headers={
            "Authorization": "Bearer " + api_key,
            "User-Agent": "GatisjonaksStudioBot/1.0",
        })
        try:
            with urlopen(request, timeout=timeout) as response:
                payload = json.loads(response.read().decode("utf-8"))
        except (OSError, URLError, TimeoutError, json.JSONDecodeError) as exc:
            errors.append({"name": name, "reason": "ScriptHaul source error: " + str(exc)[:220]})
            continue
        for video in payload.get("videos", []):
            title = str(video.get("title", "")).strip()
            video_id = str(video.get("video_id", "")).strip()
            published = str(video.get("published_at", "")).strip()
            source_url = str(video.get("url") or "").strip()
            if not source_url and video_id:
                source_url = "https://www.youtube.com/watch?" + urlencode({"v": video_id})
            try:
                observed = date.fromisoformat(published[:10]).isoformat()
            except ValueError:
                continue
            if not title or not source_url.startswith("https://"):
                continue
            row = {
                "name": name,
                "platform": "YouTube",
                "observation": "New public video: " + title,
                "source_url": source_url,
                "observed_at": observed,
            }
            if studio_channel:
                row["studio_channel"] = studio_channel
            rows.append(row)
        if len(rows) == before_count:
            errors.append({"name": name, "reason": "yt-dlp entries contained no usable video IDs and titles"})
    return rows, errors



def fetch_ytdlp_uploads(sources: list[dict], timeout: int = 20, today: date | None = None) -> tuple[list[dict], list[dict]]:
    """Collect public uploads through the free yt-dlp extractor, without an API key."""
    rows, errors = [], []
    observed_today = today or datetime.now(timezone.utc).date()
    for source in sources:
        if not isinstance(source, dict):
            errors.append({"name": "unnamed", "reason": "source entry must be an object"})
            continue
        name = str(source.get("name", "")).strip()
        channel_id = str(source.get("channel_id", "")).strip()
        handle = str(source.get("handle", "")).strip()
        studio_channel = str(source.get("studio_channel", "")).strip()
        if not name or (not CHANNEL_ID.fullmatch(channel_id) and not HANDLE.fullmatch(handle)):
            errors.append({"name": name or "unnamed", "reason": "a display name and valid public channel ID or handle are required"})
            continue
        url = f"https://www.youtube.com/channel/{channel_id}/videos" if channel_id else f"https://www.youtube.com/{handle if handle.startswith('@') else '@' + handle}/videos"
        command = [
            sys.executable, "-m", "yt_dlp", "--flat-playlist", "--playlist-end", "5",
            "--dump-single-json", "--no-warnings", "--skip-download",
            "--socket-timeout", str(timeout), url,
        ]
        try:
            result = subprocess.run(command, capture_output=True, text=True, timeout=timeout + 15, check=False)
        except (OSError, subprocess.TimeoutExpired) as exc:
            errors.append({"name": name, "reason": "yt-dlp fallback failed: " + str(exc)[:220]})
            continue
        if result.returncode != 0:
            errors.append({"name": name, "reason": "yt-dlp fallback failed: " + (result.stderr or "non-zero exit status")[:220]})
            continue
        try:
            payload = json.loads(result.stdout)
        except json.JSONDecodeError:
            errors.append({"name": name, "reason": "yt-dlp returned invalid JSON"})
            continue
        entries = payload.get("entries", []) if isinstance(payload, dict) else []
        if not isinstance(entries, list) or not entries:
            errors.append({"name": name, "reason": "yt-dlp response contained no public upload entries"})
            continue
        before_count = len(rows)
        for entry in entries:
            if not isinstance(entry, dict):
                continue
            title = str(entry.get("title") or "").strip()
            video_id = str(entry.get("id") or "").strip()
            upload_date = str(entry.get("upload_date") or "").strip()
            date_basis = "published"
            try:
                if re.fullmatch(r"\d{8}", upload_date):
                    observed = date.fromisoformat(f"{upload_date[:4]}-{upload_date[4:6]}-{upload_date[6:8]}")
                else:
                    timestamp = entry.get("timestamp")
                    if isinstance(timestamp, (int, float)):
                        observed = datetime.fromtimestamp(timestamp, timezone.utc).date()
                    else:
                        observed = observed_today
                        date_basis = "observed"
            except (ValueError, OverflowError, OSError):
                observed = observed_today
                date_basis = "observed"
            if not title or not re.fullmatch(r"[A-Za-z0-9_-]{6,20}", video_id):
                continue
            row = {
                "name": name,
                "platform": "YouTube",
                "observation": ("Latest public video in channel feed: " if date_basis == "published" else "Latest public video observed in channel feed; upload date unavailable: ") + title,
                "source_url": "https://www.youtube.com/watch?" + urlencode({"v": video_id}),
                "observed_at": observed.isoformat(),
                "date_basis": date_basis,
            }
            if studio_channel:
                row["studio_channel"] = studio_channel
            rows.append(row)
    return rows, errors


def fetch_youtube_uploads(sources: list[dict], timeout: int = 20, api_key: str | None = None) -> tuple[list[dict], list[dict]]:
    if api_key:
        return fetch_scripthaul_uploads(sources, api_key, timeout)
    rows, errors = [], []
    for source in sources:
        name = str(source.get("name", "")).strip()
        channel_id = str(source.get("channel_id", "")).strip()
        handle = str(source.get("handle", "")).strip()
        studio_channel = str(source.get("studio_channel", "")).strip()
        if not name:
            errors.append({"name": "unnamed", "reason": "a display name is required"})
            continue
        if not channel_id and handle:
            try:
                channel_id = resolve_youtube_channel_id(handle, timeout=timeout)
            except (OSError, URLError, TimeoutError, ValueError) as exc:
                errors.append({"name": name, "reason": "could not resolve channel handle: " + str(exc)[:200]})
                continue
        if not CHANNEL_ID.fullmatch(channel_id):
            errors.append({"name": name, "reason": "a valid 24-character YouTube channel ID or resolvable handle is required"})
            continue
        url = "https://www.youtube.com/feeds/videos.xml?" + urlencode({"channel_id": channel_id})
        request = Request(url, headers={"User-Agent": "GatisjonaksStudioBot/1.0"})
        try:
            with urlopen(request, timeout=timeout) as response:
                root = ET.fromstring(response.read())
        except (OSError, URLError, TimeoutError, ET.ParseError) as exc:
            fallback_rows, fallback_errors = fetch_ytdlp_uploads([source], timeout=timeout)
            if fallback_rows:
                rows.extend(fallback_rows)
            else:
                reason = str(exc)[:160]
                if fallback_errors:
                    reason += "; " + str(fallback_errors[0].get("reason", "yt-dlp fallback unavailable"))[:160]
                errors.append({"name": name, "reason": reason})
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
            row = {
                "name": name,
                "platform": "YouTube",
                "observation": "New public video: " + title,
                "source_url": "https://www.youtube.com/watch?" + urlencode({"v": video_id}),
                "observed_at": observed,
            }
            if studio_channel:
                row["studio_channel"] = studio_channel
            rows.append(row)
    return rows, errors


def main() -> int:
    parser = argparse.ArgumentParser(description="Monitor public benchmark YouTube channels or audit supplied observations")
    parser.add_argument("--live", action="store_true", help="Fetch uploads for configured public YouTube handles or channel IDs")
    parser.add_argument("--input", help="Optional JSON file containing a competitors array")
    parser.add_argument("--output", help="Optional JSON report path")
    parser.add_argument("--allow-source-errors", action="store_true", help="Return success when external feeds are unavailable, while recording each source error")
    args = parser.parse_args()
    try:
        source = Path(args.input).expanduser() if args.input else SIGNALS
        data = json.loads(source.read_text(encoding="utf-8")) if source.exists() else {"competitors": []}
        sources = data.get("competitors", [])
        if not isinstance(sources, list):
            raise ValueError("JSON input must contain a competitors array")
        if args.live:
            api_key = os.environ.get("SCRIPTHAUL_API_KEY", "").strip()
            rows, source_errors = fetch_youtube_uploads(sources, api_key=api_key)
        else:
            rows, source_errors = sources, []
        report = audit_competitor_observations(rows)
        report["configured_sources"] = len(sources)
        report["source_errors"] = source_errors
        report["source_provider"] = "ScriptHaul free API" if args.live and api_key else ("YouTube public RSS with free yt-dlp fallback" if args.live else "supplied observations")
    except (OSError, UnicodeError, json.JSONDecodeError, ValueError) as exc:
        parser.error(f"Competitor monitoring failed: {exc}")
    rendered = json.dumps(report, ensure_ascii=False, indent=2)
    if args.output:
        destination = Path(args.output).expanduser()
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_text(rendered + "\n", encoding="utf-8")
    print(rendered)
    return 1 if report["rejected"] or (report["source_errors"] and not args.allow_source_errors) else 0


if __name__ == "__main__":
    raise SystemExit(main())
