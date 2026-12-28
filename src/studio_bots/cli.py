from __future__ import annotations

import argparse
import csv
import json
import shutil
import subprocess
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
QUEUE = ROOT / "data" / "content_queue.json"
CHANNELS = ROOT / "config" / "channels.json"
VALID_STATUSES = {"idea", "script_ready", "asset_ready", "qa_passed", "ready_to_publish", "published"}
REQUIRED = {"id", "channel", "title", "language", "status", "caption", "hashtags", "asset_path", "publish_approved"}


def load_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def audit() -> int:
    channels = set(load_json(CHANNELS)["channels"])
    items = load_json(QUEUE).get("items", [])
    errors, warnings = [], []
    seen = set()
    for i, item in enumerate(items):
        missing = REQUIRED - item.keys()
        if missing:
            errors.append(f"item[{i}]: missing fields {sorted(missing)}")
            continue
        if item["id"] in seen:
            errors.append(f"{item['id']}: duplicate id")
        seen.add(item["id"])
        if item["channel"] not in channels:
            errors.append(f"{item['id']}: unknown channel {item['channel']}")
        if item["status"] not in VALID_STATUSES:
            errors.append(f"{item['id']}: invalid status {item['status']}")
        if item["status"] == "ready_to_publish" and not item["publish_approved"]:
            errors.append(f"{item['id']}: ready_to_publish without explicit approval")
        if item["status"] == "published" and not item.get("published_platforms"):
            warnings.append(f"{item['id']}: marked published but no platform evidence recorded")
        if item["status"] in {"asset_ready", "qa_passed", "ready_to_publish"} and not item["asset_path"]:
            warnings.append(f"{item['id']}: status implies an asset, but asset_path is empty")
    now = datetime.now(timezone.utc).isoformat(timespec="seconds")
    report = ["# Studio daily audit", "", f"Generated: {now}", f"Queue items: {len(items)}", f"Errors: {len(errors)}", f"Warnings: {len(warnings)}", ""]
    report += ["## Errors"] + ([f"- {x}" for x in errors] or ["- None"])
    report += ["", "## Warnings"] + ([f"- {x}" for x in warnings] or ["- None"])
    report += ["", "## Channel counts"]
    for channel in sorted(channels):
        count = sum(x.get("channel") == channel for x in items)
        report.append(f"- {channel}: {count}")
    out = ROOT / "reports" / "daily_audit.md"
    out.parent.mkdir(exist_ok=True)
    out.write_text("\n".join(report) + "\n", encoding="utf-8")
    print("\n".join(report))
    return 1 if errors else 0


def package(item_id: str) -> int:
    items = load_json(QUEUE).get("items", [])
    item = next((x for x in items if x.get("id") == item_id), None)
    if not item:
        print(f"Unknown content id: {item_id}")
        return 2
    lines = [f"# {item['title']}", "", f"Channel: {item['channel']}", f"Series: {item.get('series', '')}", f"Language: {item['language']}", f"Status: {item['status']}", "", "## Caption", item["caption"], "", "## Hashtags", " ".join('#' + h.lstrip('#') for h in item.get("hashtags", [])), "", "## Asset", item.get("asset_path") or "Not attached", "", "## Publishing gate", f"Explicit approval: {item['publish_approved']}", "Auto-publishing is disabled."]
    out = ROOT / "reports" / f"package_{item_id}.md"
    out.parent.mkdir(exist_ok=True)
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(out)
    return 0


def media(path_text: str) -> int:
    path = Path(path_text).expanduser()
    if not path.is_file():
        print(f"FAIL: file not found: {path}")
        return 2
    if path.stat().st_size == 0:
        print("FAIL: empty file")
        return 2
    print(f"OK: {path.name} ({path.stat().st_size} bytes)")
    ffprobe = shutil.which("ffprobe")
    if ffprobe:
        result = subprocess.run([ffprobe, "-v", "error", "-show_entries", "format=duration,size:stream=codec_name,width,height", "-of", "json", str(path)], capture_output=True, text=True, check=False)
        if result.returncode == 0:
            print(result.stdout)
        else:
            print("ffprobe could not parse this media file:", result.stderr.strip())
            return 1
    else:
        print("ffprobe not installed; only file existence and size were checked")
    return 0


def analytics(csv_path: str) -> int:
    path = Path(csv_path).expanduser()
    if not path.is_file():
        print(f"CSV not found: {path}")
        return 2
    totals = {"views": 0, "likes": 0, "comments": 0, "shares": 0}
    rows = 0
    with path.open(newline="", encoding="utf-8-sig") as handle:
        reader = csv.DictReader(handle)
        for row in reader:
            rows += 1
            for key in totals:
                try:
                    totals[key] += int(float(row.get(key, 0) or 0))
                except ValueError:
                    pass
    engagement = (totals["likes"] + totals["comments"] + totals["shares"]) / totals["views"] if totals["views"] else 0
    print(json.dumps({"rows": rows, **totals, "engagement_rate": round(engagement, 4)}, ensure_ascii=False, indent=2))
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Gatisjonaks Studio workflow bots")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("audit")
    sub.add_parser("team", help="Show the 13-module team and verified implementation status")
    p = sub.add_parser("package"); p.add_argument("--id", required=True)
    m = sub.add_parser("media"); m.add_argument("--path", required=True)
    a = sub.add_parser("analytics"); a.add_argument("--csv", required=True)
    sub.add_parser("ops-report", help="Build weekly growth, trend, competitor and publishing brief")
    sub.add_parser("revenue", help="Summarize the revenue and cost ledger")
    sub.add_parser("production-audit", help="Audit production briefs, assets and publishing gates")
    args = parser.parse_args()
    if args.command == "audit": return audit()
    if args.command == "team":
        from studio_bots.team import print_team_status
        return print_team_status()
    if args.command == "package": return package(args.id)
    if args.command == "media": return media(args.path)
    if args.command == "analytics": return analytics(args.csv)
    if args.command == "ops-report":
        from studio_bots.operations import ops_report
        return ops_report()
    if args.command == "revenue":
        from studio_bots.operations import revenue_report
        return revenue_report()
    if args.command == "production-audit":
        from studio_bots.production import production_audit
        return production_audit()
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
