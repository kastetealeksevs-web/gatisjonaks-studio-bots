from __future__ import annotations

import csv
import json
from collections import Counter
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SIGNALS = ROOT / "data" / "market_signals.json"
REVENUE = ROOT / "data" / "revenue.csv"
QUEUE = ROOT / "data" / "content_queue.json"
CHANNELS = ROOT / "config" / "channels.json"


def load_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def money(value: str | None) -> Decimal:
    try:
        return Decimal(value or "0")
    except (InvalidOperation, TypeError):
        return Decimal("0")


def summarize_revenue_rows(rows: list[dict[str, str]]) -> dict:
    gross = platform_fees = processor_fees = other_costs = Decimal("0")
    payout_states: Counter[str] = Counter()
    for row in rows:
        # income_eur is retained as the legacy gross-income column.
        gross += money(row.get("gross_eur") or row.get("income_eur"))
        platform_fees += money(row.get("platform_fee_eur"))
        processor_fees += money(row.get("processor_fee_eur"))
        other_costs += money(row.get("cost_eur"))
        payout_states[(row.get("payout_status") or "untracked").strip().lower()] += 1
    net = gross - platform_fees - processor_fees - other_costs
    return {
        "entries": len(rows),
        "gross_income_eur": round(float(gross), 2),
        "platform_fees_eur": round(float(platform_fees), 2),
        "processor_fees_eur": round(float(processor_fees), 2),
        "other_costs_eur": round(float(other_costs), 2),
        "net_eur": round(float(net), 2),
        "payout_status_counts": dict(sorted(payout_states.items())),
    }


def ops_report() -> int:
    signals = load_json(SIGNALS) if SIGNALS.exists() else {"trends": [], "competitors": [], "experiments": []}
    queue = load_json(QUEUE).get("items", [])
    channels = load_json(CHANNELS)["channels"]
    lines = [
        "# Gatisjonaks Studio | Weekly Operations Brief", "",
        f"Generated: {datetime.now(timezone.utc).isoformat(timespec='minutes')}",
        "Research mode: user-supplied observations only; no live trend or competitor scraping is claimed.", "",
        "## Channel pulse"
    ]
    for channel in channels:
        items = [x for x in queue if x.get("channel") == channel]
        ready = [x for x in items if x.get("status") in {"qa_passed", "ready_to_publish"}]
        lines.append(f"- **{channel}:** {len(items)} queued item(s), {len(ready)} QA/publish-stage item(s).")
    lines += ["", "## Trend signals to review"]
    trends = signals.get("trends", [])
    if trends:
        for x in trends:
            lines.append(f"- **{x.get('topic','Untitled')}** ({x.get('platform','unknown')}): {x.get('observation','No observation')}")
    else:
        lines.append("- No trend observations supplied yet. Add verified public observations to data/market_signals.json.")
    lines += ["", "## Competitor observations"]
    competitors = signals.get("competitors", [])
    if competitors:
        for x in competitors:
            lines.append(f"- **{x.get('name','Unnamed')}** ({x.get('platform','unknown')}): {x.get('observation','No observation')}")
    else:
        lines.append("- No competitor observations supplied yet. Do not invent competitor metrics.")
    lines += ["", "## Organic growth experiments"]
    experiments = signals.get("experiments", [])
    if experiments:
        for x in experiments:
            lines.append(f"- {x.get('channel','All channels')}: test **{x.get('hypothesis','new format')}**; measure {x.get('success_metric','views and engagement')}.")
    else:
        lines.append("- Add one measurable experiment per channel before the next review.")
    lines += [
        "", "## Publishing gate",
        "- Auto-publishing remains OFF.",
        "- A human must approve the exact asset, caption, destination account and publication time.",
        "- Only queue items with publish_approved=true, a real asset_path and QA evidence can be marked ready_to_publish.",
        "", "## Next actions",
        "1. Add real platform analytics exports to the analytics workflow.",
        "2. Add dated trend and competitor observations with source URLs.",
        "3. Run one small organic experiment per channel and compare results after 7 days.",
        "4. Record eligible platform revenue and payout evidence in data/revenue.csv."
    ]
    out = ROOT / "reports" / "weekly_operations_brief.md"
    out.parent.mkdir(exist_ok=True)
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(out)
    return 0


def revenue_report() -> int:
    if not REVENUE.exists():
        print(f"Revenue ledger missing: {REVENUE}")
        return 2
    with REVENUE.open(newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        required = {"date", "channel", "source", "income_eur", "cost_eur", "note"}
        if not required.issubset(set(reader.fieldnames or [])):
            print("Revenue CSV must contain: " + ", ".join(sorted(required)))
            return 2
        summary = summarize_revenue_rows(list(reader))
    print(json.dumps(summary, indent=2))
    return 0
