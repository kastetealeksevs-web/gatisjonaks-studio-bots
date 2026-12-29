from __future__ import annotations


def evaluate_publish_readiness(
    item: dict,
    *,
    asset_exists: bool,
    qa_passed: bool,
    account_verified: bool,
) -> dict:
    blockers = []
    required = ("id", "channel", "title", "caption", "status")
    missing = [field for field in required if not item.get(field)]
    if missing:
        blockers.append("missing fields: " + ", ".join(missing))
    if item.get("status") not in {"qa_passed", "ready_to_publish"}:
        blockers.append("queue status must be qa_passed or ready_to_publish")
    if not item.get("asset_path") or not asset_exists:
        blockers.append("real production asset is not verified")
    if not qa_passed or not item.get("qa_evidence"):
        blockers.append("QA evidence is missing or not passed")
    if not account_verified:
        blockers.append("destination account identity/permission is not verified")
    if item.get("publish_approved") is not True:
        blockers.append("explicit owner publication approval is missing")
    return {
        "content_id": item.get("id"),
        "ready_for_manual_publish": not blockers,
        "blockers": blockers,
        "auto_publish": False,
        "publication_performed": False,
        "note": "This is a readiness gate only. It never uploads or publishes content.",
    }
