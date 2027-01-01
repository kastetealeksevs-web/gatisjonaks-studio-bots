from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
QUEUE = ROOT / "data" / "content_queue.json"
REPORT = ROOT / "reports" / "production_readiness.md"

REQUIRED_BRIEF_GROUPS = {
    "storyboard": ("## scene plan", "## script and storyboard", "## beat-by-beat storyboard", "## creative direction"),
    "visual direction": ("## visual direction", "## creative direction"),
    "caption": ("## caption draft",),
    "publication gate": ("## publication gate", "**publication gate:**"),
}


def _inside_root(root: Path, candidate: Path) -> bool:
    try:
        candidate.resolve().relative_to(root.resolve())
        return True
    except ValueError:
        return False


def inspect_item(item: dict, root: Path = ROOT) -> dict:
    item_id = str(item.get("id", "unknown"))
    status = str(item.get("status", "unknown"))
    issues: list[str] = []
    warnings: list[str] = []
    brief_ref = item.get("production_brief", "")
    brief_path = (root / brief_ref).resolve() if brief_ref else None
    brief_ok = False

    if status == "published":
        if not item.get("published_platforms") or not item.get("verification_note"):
            issues.append("published status lacks platform evidence or verification note")
    elif not brief_ref:
        issues.append("production_brief is missing")
    elif not _inside_root(root, brief_path):
        issues.append("production_brief points outside the repository")
    elif not brief_path.is_file():
        issues.append(f"production brief not found: {brief_ref}")
    else:
        content = brief_path.read_text(encoding="utf-8").lower()
        missing = [
            label for label, alternatives in REQUIRED_BRIEF_GROUPS.items()
            if not any(heading in content for heading in alternatives)
        ]
        if not any(ratio in content for ratio in ("9:16", "16:9")):
            missing.append("aspect ratio (9:16 or 16:9)")
        if missing:
            issues.append("brief missing: " + ", ".join(missing))
        else:
            brief_ok = True

    asset_ref = item.get("asset_path") or ""
    asset_ok = False
    if asset_ref:
        asset_path = (root / asset_ref).resolve()
        if not _inside_root(root, asset_path):
            issues.append("asset_path points outside the repository")
        elif not asset_path.is_file():
            issues.append(f"asset file not found: {asset_ref}")
        elif asset_path.stat().st_size == 0:
            issues.append(f"asset file is empty: {asset_ref}")
        else:
            asset_ok = True
    elif status in {"asset_ready", "qa_passed", "ready_to_publish"}:
        issues.append(f"{status} requires a real asset_path")
    elif status == "script_ready":
        warnings.append("production asset has not been attached yet")

    if status in {"qa_passed", "ready_to_publish"} and not item.get("qa_evidence"):
        issues.append(f"{status} requires qa_evidence")
    if status == "ready_to_publish" and item.get("publish_approved") is not True:
        issues.append("ready_to_publish requires explicit publish_approved=true")

    return {
        "id": item_id,
        "title": item.get("title", ""),
        "channel": item.get("channel", ""),
        "status": status,
        "brief_ok": brief_ok,
        "asset_ok": asset_ok,
        "issues": issues,
        "warnings": warnings,
    }


def audit_items(items: list[dict], root: Path = ROOT) -> dict:
    results = [inspect_item(item, root) for item in items]
    return {
        "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "items": results,
        "item_count": len(results),
        "blocked_count": sum(bool(item["issues"]) for item in results),
        "briefs_complete": sum(item["brief_ok"] for item in results),
        "assets_verified": sum(item["asset_ok"] for item in results),
    }


def production_audit() -> int:
    data = json.loads(QUEUE.read_text(encoding="utf-8"))
    report = audit_items(data.get("items", []))
    lines = [
        "# Production readiness audit", "",
        f"Generated: {report['generated_at']}",
        f"Queue items: {report['item_count']}",
        f"Complete briefs: {report['briefs_complete']}",
        f"Verified assets: {report['assets_verified']}",
        f"Blocked items: {report['blocked_count']}", "",
    ]
    for item in report["items"]:
        lines += [
            f"## {item['title']} ({item['id']})",
            f"- Channel: {item['channel']}",
            f"- Queue status: {item['status']}",
            f"- Brief: {'PASS' if item['brief_ok'] else 'NOT VERIFIED'}",
            f"- Asset: {'PASS' if item['asset_ok'] else 'not attached / not verified'}",
        ]
        lines += [f"- BLOCKER: {issue}" for issue in item["issues"]]
        lines += [f"- Note: {warning}" for warning in item["warnings"]]
        lines.append("")
    lines += [
        "## Gate policy",
        "- A script-ready brief is not a finished video.",
        "- Asset-ready requires a real, non-empty file inside the repository workspace.",
        "- QA/publishing stages require recorded QA evidence.",
        "- Publishing still requires explicit human approval and platform verification.",
        "- No paid generation or auto-publishing is triggered by this audit.",
    ]
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))
    return 1 if report["blocked_count"] else 0
