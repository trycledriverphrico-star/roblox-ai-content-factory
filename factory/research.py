"""Evidence-first Roblox trend research ledger and opportunity scoring.

This module deliberately ingests supplied source observations; it does not pretend
to scrape platforms or manufacture live trend metrics. Live collectors can feed
the same validated schema in a later milestone.
"""
from __future__ import annotations

from collections import defaultdict
from datetime import datetime
from urllib.parse import urlparse
from typing import Any


SCORE_FIELDS = (
    "audience_signal", "hook_clarity", "visual_novelty",
    "activity_variety", "production_feasibility",
)


class ResearchValidationError(ValueError):
    """Raised when research evidence is incomplete or untrustworthy."""


def _checked_at(value: str) -> datetime:
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except (TypeError, ValueError) as exc:
        raise ResearchValidationError("checked_at must be an ISO-8601 timestamp with timezone.") from exc
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise ResearchValidationError("checked_at must include a timezone offset.")
    return parsed


def validate_observation(item: dict[str, Any]) -> dict[str, Any]:
    """Validate one dated source observation without inventing missing evidence."""
    if not isinstance(item, dict):
        raise ResearchValidationError("Each observation must be an object.")
    required = ("topic", "platform", "source_url", "checked_at", "summary")
    if any(not isinstance(item.get(key), str) or not item[key].strip() for key in required):
        raise ResearchValidationError("Observation requires topic, platform, source_url, checked_at, and summary.")
    parsed = urlparse(item["source_url"])
    if parsed.scheme not in {"https", "http"} or not parsed.netloc:
        raise ResearchValidationError("source_url must be an absolute HTTP(S) URL.")
    checked = _checked_at(item["checked_at"])
    return {
        "topic": item["topic"].strip(),
        "platform": item["platform"].strip().lower(),
        "source_url": item["source_url"].strip(),
        "source_host": parsed.netloc.lower(),
        "checked_at": checked.isoformat(),
        "summary": item["summary"].strip(),
        "excerpt": str(item.get("excerpt") or "").strip(),
    }


def build_research_report(observations: list[dict[str, Any]],
                          candidates: list[dict[str, Any]]) -> dict[str, Any]:
    """Create a dated evidence ledger and rank concepts; weak evidence stays explicit."""
    if not isinstance(observations, list) or not isinstance(candidates, list):
        raise ResearchValidationError("observations and candidates must be lists.")
    ledger = [validate_observation(item) for item in observations]
    by_topic: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for item in ledger:
        by_topic[item["topic"].casefold()].append(item)

    ranked = []
    for candidate in candidates:
        if not isinstance(candidate, dict) or not isinstance(candidate.get("topic"), str):
            raise ResearchValidationError("Each candidate requires a topic.")
        topic = candidate["topic"].strip()
        evidence = by_topic.get(topic.casefold(), [])
        domains = {row["source_host"] for row in evidence}
        if not evidence:
            confidence = "UNVERIFIED"
        elif len(domains) >= 2:
            confidence = "HIGH"
        else:
            confidence = "LOW"
        scores = candidate.get("scores", {})
        if not isinstance(scores, dict) or any(
            isinstance(scores.get(field), bool) or not isinstance(scores.get(field), int)
            or not 0 <= scores[field] <= 5 for field in SCORE_FIELDS
        ):
            raise ResearchValidationError(f"{topic}: scores must contain integer 0-5 values for {', '.join(SCORE_FIELDS)}.")
        originality_risk = str(candidate.get("originality_risk", "UNASSESSED")).upper()
        if originality_risk not in {"LOW", "MEDIUM", "HIGH", "UNASSESSED"}:
            raise ResearchValidationError("originality_risk must be LOW, MEDIUM, HIGH, or UNASSESSED.")
        total = sum(scores[field] for field in SCORE_FIELDS)
        eligible = confidence != "UNVERIFIED" and originality_risk == "LOW"
        ranked.append({
            "topic": topic,
            "scores": {field: scores[field] for field in SCORE_FIELDS},
            "total_score": total,
            "evidence_count": len(evidence),
            "independent_source_count": len(domains),
            "confidence": confidence,
            "originality_risk": originality_risk,
            "eligible_for_creator_review": eligible,
            "evidence_urls": sorted({row["source_url"] for row in evidence}),
        })
    ranked.sort(key=lambda row: (row["eligible_for_creator_review"], row["total_score"]), reverse=True)
    checked_dates = [row["checked_at"] for row in ledger]
    return {
        "schema_version": 1,
        "report_type": "ROBLOX_DEMAND_RESEARCH",
        "evidence_status": "DATED_SOURCE_LEDGER" if ledger else "NO_EVIDENCE",
        "checked_at_latest": max(checked_dates) if checked_dates else None,
        "observations": ledger,
        "ranked_opportunities": ranked,
        "top_three": [row["topic"] for row in ranked if row["eligible_for_creator_review"]][:3],
        "limitations": [
            "This report ranks only supplied observations; it does not scrape live platform data.",
            "No views, search volumes, rankings, or trend claims are fabricated.",
            "Creator review and originality/IP review remain mandatory.",
        ],
    }
