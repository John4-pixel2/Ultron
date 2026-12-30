#!/usr/bin/env python3
"""Run one Self-Improving Swarm cycle and persist a structured result.

Designed for launchd / cron:
- uses a non-blocking lock to prevent overlapping cycles
- checks the local FreeLLM proxy health first
- runs one bounded improvement cycle (default: max 1 improvement)
- optionally asks FreeLLM for a short advisory summary
- writes JSON logs to logs/swarm/
"""

from __future__ import annotations

import argparse
import asyncio
import fcntl
import json
import os
import subprocess
import sys
import time
from dataclasses import asdict
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Dict, Optional

import aiohttp
from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from swarm.approvals import (
    get_approved_ids,
    load_approvals,
    mark_executed,
    proposal_key,
    upsert_pending_proposals,
)
from swarm.decision_feedback import recent_decisions
from swarm.outcomes import evaluate_due_outcomes, register_execution
from swarm.unified_orchestrator import UnifiedOrchestrator
from src.ai.unified_llm_client import LLMProvider, UnifiedLLMClient


def _utc_now() -> str:
    return datetime.now().astimezone().isoformat()


def _run_supabase_sync() -> dict:
    """Spiegelt Freigaben/Chats/Wissensbasis nach Supabase; Fehler brechen den Cycle nicht."""
    script = PROJECT_ROOT / "scripts" / "supabase_sync.py"
    try:
        proc = subprocess.run(
            [sys.executable, str(script)],
            capture_output=True, text=True, timeout=90, cwd=str(PROJECT_ROOT),
        )
        lines = (proc.stdout or proc.stderr or "").strip().splitlines()
        return {
            "status": "ok" if proc.returncode == 0 else "error",
            "returncode": proc.returncode,
            "output": (lines[-1] if lines else "")[:300],
        }
    except Exception as exc:
        return {"status": "error", "error": f"{type(exc).__name__}: {exc}"[:300]}


def _run_qna_eval() -> dict:
    """Deterministische Prompt-Abdeckungsprüfung (kein LLM); Fehler brechen den Cycle nicht."""
    script = PROJECT_ROOT / "operator_ultron" / "scripts" / "qna_eval.py"
    if not script.exists():
        return {"status": "skipped", "reason": "qna_eval.py fehlt"}
    python = PROJECT_ROOT / "operator_ultron" / ".venv" / "bin" / "python"
    if not python.exists():
        python = Path(sys.executable)
    try:
        proc = subprocess.run(
            [str(python), str(script), "--prompt-only", "--json"],
            capture_output=True,
            text=True,
            timeout=60,
            cwd=str(PROJECT_ROOT),
        )
    except Exception as exc:
        return {"status": "error", "error": f"{type(exc).__name__}: {exc}"[:300]}
    lines = (proc.stdout or "").strip().splitlines()
    payload: dict = {}
    if lines:
        try:
            payload = json.loads(lines[-1])
        except Exception:
            payload = {"output": lines[-1][:300]}
    payload["status"] = "ok" if proc.returncode == 0 else "error"
    payload["returncode"] = proc.returncode
    if proc.returncode != 0 and not payload.get("error"):
        err_lines = (proc.stderr or "").strip().splitlines()
        if err_lines:
            payload["error"] = err_lines[-1][:300]
    return payload


def build_eval_proposals(eval_result: Dict[str, Any]) -> list[Dict[str, Any]]:
    """Create simple OK-style approval proposals for low QnA coverage cases."""
    if not eval_result or not eval_result.get("low_coverage"):
        return []
    low_cases = eval_result.get("low_cases") or []
    details = eval_result.get("low_details") or [
        {"id": case_id, "failed_checks": [], "score": None} for case_id in low_cases
    ]
    score_pct = eval_result.get("score_pct", "?")
    mode = eval_result.get("mode", "prompt-only")
    timestamp = eval_result.get("timestamp", "?")
    proposals: list[Dict[str, Any]] = []
    for detail in details:
        case_id = str(detail.get("id") or "unbekannt")
        failed = [str(item) for item in (detail.get("failed_checks") or [])]
        failed_text = ", ".join(f"`{item}`" for item in failed[:6]) or "Abdeckung unter Schwelle"
        title = f"QnA-Abdeckung verbessern: {case_id}"
        description = (
            f"**Aufgefallen:** Die QnA-Eval ({mode}, {timestamp}) liegt bei {score_pct} % — "
            f"Fall `{case_id}` hat Lücken: {failed_text}.\n\n"
            f"**Um die Abdeckung für `{case_id}` zu verbessern, schlage ich vor:**\n"
            "1. Passende Themendatei in `operator_ultron/core/context/` bzw. die Keyword-Auswahl prüfen "
            "und fehlende Fakten ergänzen.\n"
            f"2. Golden-Case `{case_id}` in `operator_ultron/tests/golden_qna.json` gegen den Prompt prüfen "
            "und ggf. anpassen.\n"
            "3. QnA-Eval erneut ausführen: `operator_ultron/.venv/bin/python "
            "operator_ultron/scripts/qna_eval.py --prompt-only`.\n\n"
            "**Sollen wir das so machen? Ein OK genügt — der nächste Swarm-Lauf quittiert die Freigabe.**"
        )
        proposals.append(
            {
                "id": proposal_key(title),
                "title": title,
                "description": description,
                "pattern_description": f"QnA-Eval-Abdeckung {score_pct} % · Lücke bei {case_id}",
                "pattern_type": "qna_coverage",
                "kind": "qna_coverage",
                "source": "qna_eval",
                "changes": [],
                "tests": [f"qna_eval.py --prompt-only (Fall {case_id})"],
                "rollback_plan": "Keine Codeänderung — reine Prüf-/Kontextempfehlung.",
                "estimated_effort_hours": 0.25,
                "expected_roi": 0,
            }
        )
    return proposals


def acknowledge_eval_approvals(approvals_path: Path) -> list[str]:
    """Mark approved qna_coverage proposals as acknowledged (simple OK)."""
    store = load_approvals(approvals_path)
    acknowledged: list[str] = []
    for item_id, entry in store.get("items", {}).items():
        if not isinstance(entry, dict):
            continue
        if entry.get("kind") != "qna_coverage" or entry.get("status") != "approved":
            continue
        mark_executed(
            approvals_path,
            item_id,
            True,
            detail={
                "acknowledged": True,
                "source": "qna_eval",
                "note": "Boss-OK; Empfehlung angenommen (keine automatische Codeänderung).",
            },
        )
        acknowledged.append(item_id)
    return acknowledged


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--time-window-hours",
        type=int,
        default=24,
        help="Observation window in hours (default: 24)",
    )
    parser.add_argument(
        "--max-improvements",
        type=int,
        default=1,
        help="Maximum improvements to deploy per cycle (default: 1)",
    )
    parser.add_argument(
        "--timeout",
        type=int,
        default=600,
        help="Overall cycle timeout in seconds (default: 600)",
    )
    parser.add_argument(
        "--require-freellm",
        action="store_true",
        help="Exit with code 2 when the FreeLLM proxy is not reachable",
    )
    parser.add_argument(
        "--no-advisory",
        action="store_true",
        help="Skip the FreeLLM advisory summary call",
    )
    return parser.parse_args()


async def check_freellm(base_url: str) -> Dict[str, Any]:
    """Check the FreeLLM proxy ping endpoint."""
    root = base_url.rstrip("/")
    if root.endswith("/v1"):
        root = root[:-3]
    ping_url = f"{root}/api/ping"
    try:
        timeout = aiohttp.ClientTimeout(total=5)
        async with aiohttp.ClientSession(timeout=timeout) as session:
            async with session.get(ping_url) as response:
                body = await response.text()
                return {
                    "reachable": response.status == 200,
                    "status_code": response.status,
                    "url": ping_url,
                    "response": body[:500],
                }
    except Exception as error:
        return {
            "reachable": False,
            "url": ping_url,
            "error": str(error),
        }


def recent_advisor_history(limit: int = 5) -> list[Dict[str, Any]]:
    """Compact view of recent advisor runs so the LLM does not repeat itself."""
    path = PROJECT_ROOT / "logs" / "swarm" / "advisor_history.jsonl"
    try:
        lines = path.read_text(encoding="utf-8").splitlines()[-limit:]
    except OSError:
        return []
    history: list[Dict[str, Any]] = []
    for line in lines:
        try:
            rec = json.loads(line)
        except Exception:
            continue
        if not isinstance(rec, dict):
            continue
        history.append(
            {
                "timestamp": rec.get("timestamp"),
                "proposal_id": rec.get("proposal_id"),
                "mode": rec.get("mode"),
                "success": rec.get("success"),
                "content": str(rec.get("content") or "")[:300],
            }
        )
    return history


MENTOR_FEEDBACK_FILENAME = "mentor_feedback_latest.json"
MENTOR_CHAT_LOGS = (
    PROJECT_ROOT / "logs" / "ultron" / "gateway_chat.jsonl",
    PROJECT_ROOT / "logs" / "swarm" / "sommelier_chat.jsonl",
)


def _parse_iso_ts(value: Any) -> Optional[datetime]:
    if not value:
        return None
    try:
        dt = datetime.fromisoformat(str(value).replace("Z", "+00:00"))
    except Exception:
        return None
    if dt.tzinfo is None:
        dt = dt.astimezone()
    return dt.astimezone()


def collect_mentor_feedback(
    limit: int = 8,
    window_hours: int = 24,
    now: Optional[datetime] = None,
) -> Dict[str, Any]:
    """Read recent mentor chat messages so the swarm advisory can act on them."""
    current = (now.astimezone() if now is not None else datetime.now().astimezone())
    cutoff = current - timedelta(hours=window_hours)
    messages: list[Dict[str, Any]] = []
    seen: set[tuple[str, str, str]] = set()
    for path in MENTOR_CHAT_LOGS:
        try:
            lines = path.read_text(encoding="utf-8").splitlines()[-2000:]
        except OSError:
            continue
        for line in lines:
            try:
                rec = json.loads(line)
            except Exception:
                continue
            if not isinstance(rec, dict):
                continue
            client = str(rec.get("client") or "")
            if not client.startswith("mentor:"):
                continue
            ts = _parse_iso_ts(rec.get("timestamp"))
            if ts is None or ts < cutoff or ts > current:
                continue
            question = str(rec.get("question") or "").strip()
            if not question:
                continue
            key = (ts.isoformat(), client, question[:500])
            if key in seen:
                continue
            seen.add(key)
            messages.append(
                {
                    "timestamp": ts.isoformat(timespec="seconds"),
                    "client": client,
                    "mentor": client.split(":", 1)[1],
                    "channel": rec.get("channel"),
                    "question": question[:500],
                }
            )
    messages.sort(key=lambda item: str(item.get("timestamp") or ""), reverse=True)
    return {
        "updated_at": current.isoformat(timespec="seconds"),
        "window_hours": window_hours,
        "total_messages": len(messages),
        "included": messages[:limit],
    }


def write_mentor_feedback(feedback: Dict[str, Any]) -> None:
    path = PROJECT_ROOT / "logs" / "swarm" / MENTOR_FEEDBACK_FILENAME
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(json.dumps(feedback, ensure_ascii=False, indent=2), encoding="utf-8")
    tmp.replace(path)


async def get_freellm_advisory(
    patterns: list[Any],
    timeout_seconds: int = 45,
    decisions: Optional[list[Dict[str, Any]]] = None,
    history: Optional[list[Dict[str, Any]]] = None,
    mentor_feedback: Optional[list[Dict[str, Any]]] = None,
) -> Dict[str, Any]:
    """Ask FreeLLM for a concise summary of the top opportunities."""
    if not patterns:
        return {"success": False, "skipped": True, "reason": "no opportunities"}

    summary = "\n".join(
        f"- [{p.pattern_type.value}] {p.description[:160]} "
        f"(confidence={p.confidence:.2f}, time_saved={p.estimated_time_saved_minutes:.1f}min)"
        for p in patterns[:5]
    )
    system_prompt = (
        "Du bist ein knapper technischer Projektberater. Antworte auf Deutsch "
        "in maximal 4 Stichpunkten: wichtigste Chance, Risiko, naechster konkreter Schritt. "
        "Wiederhole keine bereits abgelehnten Vorschlaege; beziehe Feedback, frühere "
        "Empfehlungen und aktuelle Mentor-Fragen ein."
    )
    decision_text = ""
    if decisions:
        lines = []
        for d in decisions[:8]:
            line = f"- [{d.get('status')}] {d.get('title')}"
            if d.get("feedback"):
                line += f" — Feedback: {d.get('feedback')}"
            lines.append(line)
        decision_text = "\n\nLetzte menschliche Entscheidungen (nicht erneut vorschlagen):\n" + "\n".join(lines)
    history_text = ""
    if history:
        from swarm.advisor import redact_context_text
        lines = [
            f"- {h.get('proposal_id')}: {redact_context_text(h.get('content'))[:160]}"
            for h in history[-3:]
            if h.get("content")
        ]
        if lines:
            history_text = "\n\nFrühere Advisor-Empfehlungen (nicht wiederholen):\n" + "\n".join(lines)
    mentor_text = ""
    if mentor_feedback:
        from swarm.advisor import redact_context_text
        lines = [
            f"- {item.get('timestamp')}: {redact_context_text(item.get('question'))[:240]}"
            for item in mentor_feedback[:5]
            if item.get("question")
        ]
        if lines:
            mentor_text = (
                "\n\nAktuelle Mentor-Fragen/Rückmeldungen (letzte 24 h) — "
                "beziehe sie in Chance/Risiko/nächsten Schritt ein:\n" + "\n".join(lines)
            )
    user_prompt = (
        "Der Self-Improving-Swarm hat diese Automatisierungschancen erkannt:\n"
        f"{summary}{decision_text}{history_text}{mentor_text}\n\nFasse die wichtigsten Punkte zusammen."
    )

    # FreeLLM is configured through the project .env
    llm = UnifiedLLMClient(
        model="auto",
        free_llm_url=os.getenv("FREE_LLM_API_URL"),
        api_key=os.getenv("FREE_LLM_API_KEY"),
        force_provider=LLMProvider.FREE_LLM_API,
        enable_cost_tracking=False,
    )
    if not llm.is_available():
        return {"success": False, "error": "FreeLLM client not available"}

    try:
        result = await asyncio.wait_for(
            llm.get_text_response(system_prompt, user_prompt),
            timeout=timeout_seconds,
        )
        return {
            "success": bool(result.get("success")),
            "provider": result.get("provider"),
            "content": result.get("content"),
            "error": result.get("error"),
            "usage": result.get("usage"),
        }
    except Exception as error:
        return {"success": False, "error": str(error)}


async def run_once(args: argparse.Namespace) -> int:
    os.chdir(PROJECT_ROOT)
    load_dotenv(PROJECT_ROOT / ".env")

    log_dir = PROJECT_ROOT / "logs" / "swarm"
    log_dir.mkdir(parents=True, exist_ok=True)
    lock_path = log_dir / "run.lock"
    lock_file = open(lock_path, "w", encoding="utf-8")
    try:
        fcntl.flock(lock_file.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        print("Swarm cycle skipped: another cycle is already running")
        lock_file.close()
        return 0

    started_wall = time.time()
    started_at = _utc_now()
    orchestrator: Optional[UnifiedOrchestrator] = None
    record: Dict[str, Any] = {
        "started_at": started_at,
        "pid": os.getpid(),
        "options": {
            "time_window_hours": args.time_window_hours,
            "max_improvements": args.max_improvements,
            "timeout": args.timeout,
        },
    }

    try:
        free_llm_url = os.getenv("FREE_LLM_API_URL", "http://127.0.0.1:3001/v1")
        record["freellm_health"] = await check_freellm(free_llm_url)
        print(
            "FreeLLM reachable: "
            f"{record['freellm_health'].get('reachable')} ({free_llm_url})"
        )
        if args.require_freellm and not record["freellm_health"].get("reachable"):
            record["status"] = "freellm_unreachable"
            record["error"] = record["freellm_health"].get("error") or "ping failed"
            return_code = 2
        else:
            approvals_path = PROJECT_ROOT / "data" / "swarm_approvals.json"
            approved_ids = get_approved_ids(approvals_path, exclude_kinds={"mentor_code"})
            orchestrator = UnifiedOrchestrator(workspace_path=PROJECT_ROOT)
            swarm = orchestrator.swarm
            cycle = await asyncio.wait_for(
                orchestrator.run_improvement_cycle(
                    time_window_hours=args.time_window_hours,
                    max_improvements=args.max_improvements,
                    approved_proposal_ids=set(approved_ids),
                ),
                timeout=args.timeout,
            )
            record["registry"] = orchestrator.registry_summary()
            run_id = datetime.now().strftime("%Y%m%d_%H%M%S")
            upsert_pending_proposals(
                approvals_path, cycle.pending_approvals, run_id=run_id
            )
            for executed in cycle.executed_approvals:
                mark_executed(
                    approvals_path,
                    executed["id"],
                    bool(executed.get("success")),
                    detail=executed,
                )
                if executed.get("success"):
                    register_execution(PROJECT_ROOT, executed)
            record["cycle"] = asdict(cycle)
            record["approvals"] = {
                "approved_input": approved_ids,
                "pending": len(cycle.pending_approvals),
                "executed": len(cycle.executed_approvals),
            }
            record["status"] = cycle.status
            record["opportunities_top"] = [
                {
                    "type": p.pattern_type.value,
                    "description": p.description,
                    "confidence": p.confidence,
                    "estimated_time_saved_minutes": p.estimated_time_saved_minutes,
                }
                for p in getattr(swarm.observer, "patterns_detected", [])[:5]
            ]
            mentor_feedback = collect_mentor_feedback()
            write_mentor_feedback(mentor_feedback)
            record["mentor_feedback"] = {
                "updated_at": mentor_feedback["updated_at"],
                "window_hours": mentor_feedback["window_hours"],
                "total_messages": mentor_feedback["total_messages"],
                "included": len(mentor_feedback["included"]),
            }
            if not args.no_advisory and record["freellm_health"].get("reachable"):
                record["llm_advisory"] = await get_freellm_advisory(
                    getattr(swarm.observer, "patterns_detected", []),
                    decisions=recent_decisions(approvals_path),
                    history=recent_advisor_history(),
                    mentor_feedback=mentor_feedback["included"],
                )
            else:
                record["llm_advisory"] = {
                    "success": False,
                    "skipped": True,
                    "reason": "disabled or FreeLLM unreachable",
                }
            return_code = 0
    except asyncio.TimeoutError:
        record["status"] = "timeout"
        record["error"] = f"cycle exceeded {args.timeout}s"
        return_code = 1
    except Exception as error:
        record["status"] = "error"
        record["error"] = f"{type(error).__name__}: {error}"
        return_code = 1
    finally:
        approvals_path = PROJECT_ROOT / "data" / "swarm_approvals.json"
        eval_result = _run_qna_eval()
        record["qna_eval"] = {
            key: value
            for key, value in eval_result.items()
            if key
            in {
                "status",
                "mode",
                "timestamp",
                "score",
                "score_pct",
                "passed_cases",
                "total_cases",
                "low_coverage",
                "low_cases",
                "low_details",
                "comparison",
                "judge",
                "duration_ms",
                "out_file",
                "error",
            }
        }
        eval_proposals = build_eval_proposals(eval_result)
        if eval_proposals:
            run_id = datetime.now().strftime("%Y%m%d_%H%M%S")
            upsert_pending_proposals(approvals_path, eval_proposals, run_id=run_id)
            record["qna_eval"]["proposals"] = [item["id"] for item in eval_proposals]
        acknowledged = acknowledge_eval_approvals(approvals_path)
        if acknowledged:
            record["qna_eval"]["acknowledged"] = acknowledged
        try:
            feedback_state = collect_mentor_feedback()
            write_mentor_feedback(feedback_state)
            record.setdefault(
                "mentor_feedback",
                {
                    "updated_at": feedback_state["updated_at"],
                    "window_hours": feedback_state["window_hours"],
                    "total_messages": feedback_state["total_messages"],
                    "included": len(feedback_state["included"]),
                },
            )
        except Exception as exc:  # noqa: BLE001
            record["mentor_feedback"] = {"error": f"{type(exc).__name__}: {exc}"[:300]}
        try:
            outcomes_result = evaluate_due_outcomes(PROJECT_ROOT)
            record["outcomes"] = outcomes_result
            if orchestrator is not None:
                try:
                    record["stigmergy"] = orchestrator.record_outcome_signals(outcomes_result)
                except Exception as exc:  # noqa: BLE001 - Stigmergie bricht Cycle nicht
                    record["stigmergy"] = {"error": f"{type(exc).__name__}: {exc}"[:300]}
        except Exception as exc:  # noqa: BLE001 - Outcome-Check bricht Cycle nicht
            record["outcomes"] = {"error": f"{type(exc).__name__}: {exc}"[:300]}
        record["supabase_sync"] = _run_supabase_sync()
        record["finished_at"] = _utc_now()
        record["duration_seconds"] = round(time.time() - started_wall, 3)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        payload = json.dumps(record, ensure_ascii=False, indent=2, default=str)
        (log_dir / f"cycle_{timestamp}.json").write_text(payload, encoding="utf-8")
        (log_dir / "latest.json").write_text(payload, encoding="utf-8")
        fcntl.flock(lock_file.fileno(), fcntl.LOCK_UN)
        lock_file.close()

    print(
        "Swarm cycle finished: "
        f"status={record.get('status')} "
        f"opportunities={record.get('cycle', {}).get('opportunities_found', 0)} "
        f"improvements={record.get('cycle', {}).get('improvements_made', 0)} "
        f"duration={record.get('duration_seconds')}s"
    )
    return return_code


def main() -> int:
    return asyncio.run(run_once(_parse_args()))


if __name__ == "__main__":
    raise SystemExit(main())
