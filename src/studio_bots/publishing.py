from __future__ import annotations

from pathlib import Path


def evaluate_publish_readiness(
    item: dict,
    *,
    asset_exists: bool,
    qa_passed: bool,
    account_verified: bool,
    asset_root: Path | None = None,
) -> dict:
    blockers = []
    required = ("id", "channel", "title", "caption", "status")
    missing = [field for field in required if not str(item.get(field, "")).strip()]
    if missing:
        blockers.append("missing fields: " + ", ".join(missing))
    if item.get("status") not in {"qa_passed", "ready_to_publish"}:
        blockers.append("queue status must be qa_passed or ready_to_publish")

    asset_value = str(item.get("asset_path", "")).strip()
    if not asset_value or not asset_exists:
        blockers.append("real production asset is not verified")
    elif Path(asset_value).is_absolute() or ".." in Path(asset_value).parts:
        blockers.append("asset_path must be a safe repository-relative path")
    elif asset_root is not None:
        root = asset_root.resolve()
        resolved = (root / asset_value).resolve()
        if not resolved.is_relative_to(root) or not resolved.is_file() or resolved.stat().st_size == 0:
            blockers.append("asset file is missing, empty or outside the approved asset root")

    evidence = item.get("qa_evidence")
    if not qa_passed or not isinstance(evidence, list) or not {"visual", "audio"}.issubset(
        {str(value).strip().lower() for value in evidence}
    ):
        blockers.append("passed QA plus visual and audio evidence are required")

    if not account_verified or not str(item.get("account_verification_ref", "")).strip():
        blockers.append("verified destination account requires an evidence reference")
    if item.get("publish_approved") is not True or not str(item.get("approval_ref", "")).strip():
        blockers.append("explicit owner approval requires an approval reference")

    return {
        "content_id": item.get("id"),
        "ready_for_manual_publish": not blockers,
        "blockers": blockers,
        "auto_publish": False,
        "publication_performed": False,
        "note": "This is a readiness gate only. It never uploads or publishes content.",
    }
