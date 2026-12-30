"""Decision feedback: use human approvals/rejections to filter new proposals."""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any, Dict, List, Tuple

from swarm.approvals import load_approvals, proposal_key

_STOPWORDS = {
    "the", "and", "for", "with", "from", "this", "that", "und", "oder",
    "der", "die", "das", "ein", "eine", "einen", "dem", "den", "des",
    "fuer", "für", "mit", "von", "zur", "zum", "auf", "bei", "ist", "sind",
    "table", "tables",
}
_BLOCKING_STATUSES = {"rejected", "failed", "executed"}
_REJECTED_STATUSES = {"rejected", "failed"}


def _normalize_title(title: str) -> str:
    text = str(title or "").lower()
    text = re.sub(r"^\[[^\]]+\]\s*", "", text)
    text = re.sub(r"'[^']*'", " ", text)
    text = re.sub(r'"[^"]*"', " ", text)
    return text


def _tokens(text: str) -> List[str]:
    return [
        token
        for token in re.findall(r"[a-z0-9_]+", text)
        if len(token) >= 3 and token not in _STOPWORDS
    ]


def title_similarity(left: str, right: str) -> float:
    """Token overlap of normalized titles; different leading actions are never similar."""
    left_tokens = _tokens(_normalize_title(left))
    right_tokens = _tokens(_normalize_title(right))
    if not left_tokens or not right_tokens:
        return 0.0
    if left_tokens[0] != right_tokens[0]:
        return 0.0
    left_set, right_set = set(left_tokens), set(right_tokens)
    return round(len(left_set & right_set) / min(len(left_set), len(right_set)), 4)


def recent_decisions(approvals_path: Path, limit: int = 8) -> List[Dict[str, Any]]:
    """Most recent human decisions with feedback (newest first, no secrets)."""
    store = load_approvals(approvals_path)
    decided: List[Dict[str, Any]] = []
    for entry in (store.get("items") or {}).values():
        if not isinstance(entry, dict):
            continue
        if entry.get("status") not in {"rejected", "approved", "failed", "executed"}:
            continue
        decided.append(
            {
                "id": entry.get("id"),
                "title": entry.get("title", ""),
                "status": entry.get("status"),
                "decision": entry.get("status"),
                "feedback": entry.get("feedback"),
                "pattern_type": entry.get("pattern_type", ""),
                "decided_at": entry.get("decided_at") or entry.get("executed_at") or entry.get("updated_at") or "",
            }
        )
    decided.sort(key=lambda item: str(item.get("decided_at") or ""), reverse=True)
    return decided[:limit]


def apply_decision_feedback(
    proposals: List[Any],
    store_items: Dict[str, Any],
) -> Tuple[List[Any], List[Dict[str, Any]], List[Dict[str, Any]]]:
    """Filter/dampen proposals using prior human decisions.

    - Exact rejected/failed/executed proposals are suppressed.
    - Similar rejected/failed proposals (same action family) halve expected ROI,
      force human approval and attach the rejection feedback.
    """
    rejected_entries = [
        entry
        for entry in (store_items or {}).values()
        if isinstance(entry, dict) and entry.get("status") in _REJECTED_STATUSES
    ]
    kept: List[Any] = []
    suppressed: List[Dict[str, Any]] = []
    dampened: List[Dict[str, Any]] = []

    for proposal in proposals:
        key = proposal_key(proposal.title)
        exact = store_items.get(key) if isinstance(store_items, dict) else None
        if isinstance(exact, dict) and exact.get("status") in _BLOCKING_STATUSES:
            suppressed.append(
                {
                    "id": key,
                    "title": proposal.title,
                    "reason": f"exact:{exact.get('status')}",
                    "feedback": exact.get("feedback"),
                }
            )
            print(
                f"   ⏭️  Suppressed by decision feedback ({exact.get('status')}): "
                f"{proposal.title[:60]}"
            )
            continue

        best: Tuple[float, Dict[str, Any]] | None = None
        for entry in rejected_entries:
            similarity = title_similarity(proposal.title, str(entry.get("title") or ""))
            if similarity >= 0.8 and (best is None or similarity > best[0]):
                best = (similarity, entry)
        if best is not None:
            similarity, entry = best
            proposal.expected_roi = round(float(proposal.expected_roi or 0) * 0.5, 2)
            proposal.human_approval_required = True
            note = (
                f"\n\n⚠️ Ähnlicher Vorschlag wurde abgelehnt (Ähnlichkeit {similarity:.2f}): "
                f"{entry.get('title')}"
            )
            if entry.get("feedback"):
                note += f" — Feedback: {entry.get('feedback')}"
            note += " Der Vorschlag wurde gedämpft (ROI halbiert)."
            proposal.description = (proposal.description or "") + note
            dampened.append(
                {
                    "id": key,
                    "title": proposal.title,
                    "similarity": similarity,
                    "rejected_title": entry.get("title"),
                    "feedback": entry.get("feedback"),
                    "factor": 0.5,
                }
            )
            print(
                f"   ⚠️ Dampened by decision feedback (similarity {similarity:.2f}): "
                f"{proposal.title[:60]}"
            )
        kept.append(proposal)

    return kept, suppressed, dampened
