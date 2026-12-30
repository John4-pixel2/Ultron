#!/usr/bin/env python3
"""🍷 Swarm Control Center — lokales Streamlit-Dashboard.

Start:
    venv_ai_core/bin/streamlit run scripts/swarm_dashboard.py \
        --server.address 127.0.0.1 --server.port 8501
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
from collections import Counter
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any, Dict, List, Optional

import requests
import streamlit as st
from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from swarm.advisor import (  # noqa: E402
    build_advisor_context,
    run_advisor,
)
from swarm.approvals import (  # noqa: E402
    decide_approval,
    load_approvals,
)
from swarm.i18n import (  # noqa: E402
    DEFAULT_LANGUAGE,
    LANGUAGES,
    normalize_language,
    t,
)
from swarm.registry import load_registry_snapshot  # noqa: E402
from swarm.sommelier_chat import (  # noqa: E402
    build_quick_prompts,
    run_sommelier_chat,
)
from swarm.stigmergy import active_markers  # noqa: E402
from scripts.masterschool.overview import (  # noqa: E402
    build_overview as build_masterschool_overview,
)

LATEST_PATH = PROJECT_ROOT / "logs" / "swarm" / "latest.json"
LOG_DIR = PROJECT_ROOT / "logs" / "swarm"
APPROVALS_PATH = PROJECT_ROOT / "data" / "swarm_approvals.json"
ADVISOR_HISTORY_PATH = LOG_DIR / "advisor_history.jsonl"
QNA_EVAL_DIR = PROJECT_ROOT / "logs" / "evals"
QNA_PROMPT_LATEST = QNA_EVAL_DIR / "qna_prompt_latest.json"
QNA_LIVE_LATEST = QNA_EVAL_DIR / "qna_live_latest.json"
OUTCOMES_PATH = PROJECT_ROOT / "data" / "swarm_outcomes.json"
PROJECT_LIBRARY_PATH = PROJECT_ROOT / "operator_ultron" / "core" / "project_library.json"
RUNNER = PROJECT_ROOT / "scripts" / "run_swarm_cycle.py"
RUN_INTERVAL_SECONDS = 3600

st.set_page_config(
    page_title="🍷 Swarm Control Center",
    page_icon="🍷",
    layout="wide",
    initial_sidebar_state="collapsed",
)

st.markdown(
    """
    <style>
    .stApp {
        background: radial-gradient(circle at top left, #1b1035 0%, #0b1020 45%, #070a12 100%);
        color: #f4f1ff;
    }
    .hero {
        padding: 1.4rem 1.6rem;
        border-radius: 18px;
        background: linear-gradient(135deg, rgba(124, 58, 237, .35), rgba(6, 182, 212, .18));
        border: 1px solid rgba(167, 139, 250, .35);
        box-shadow: 0 10px 35px rgba(0, 0, 0, .35);
        margin-bottom: 1rem;
    }
    .hero h1 { margin: 0; font-size: 2rem; }
    .hero p { margin: .35rem 0 0 0; color: #c4b5fd; }
    .glass {
        padding: 1rem 1.2rem;
        border-radius: 14px;
        background: rgba(255, 255, 255, .045);
        border: 1px solid rgba(255, 255, 255, .10);
        margin-bottom: .8rem;
    }
    .pill {
        display: inline-block;
        padding: .18rem .6rem;
        border-radius: 999px;
        font-size: .8rem;
        font-weight: 700;
        margin-right: .35rem;
    }
    .pill-ok { background: rgba(34, 197, 94, .18); color: #86efac; border: 1px solid rgba(34,197,94,.45); }
    .pill-warn { background: rgba(245, 158, 11, .18); color: #fcd34d; border: 1px solid rgba(245,158,11,.45); }
    .pill-err { background: rgba(239, 68, 68, .18); color: #fca5a5; border: 1px solid rgba(239,68,68,.45); }
    .advisory {
        padding: 1rem 1.2rem;
        border-radius: 14px;
        background: linear-gradient(135deg, rgba(6, 182, 212, .12), rgba(124, 58, 237, .12));
        border-left: 4px solid #22d3ee;
        white-space: pre-wrap;
    }
    div[data-testid="stMetric"] {
        background: rgba(255,255,255,.045);
        border: 1px solid rgba(255,255,255,.10);
        border-radius: 14px;
        padding: .7rem 1rem;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

load_dotenv(PROJECT_ROOT / ".env")


def _lang() -> str:
    """Aktive UI-Sprache aus der Streamlit-Session (Default: Deutsch)."""
    return normalize_language(st.session_state.get("ui_language", DEFAULT_LANGUAGE))


def _load_json(path: Path) -> Optional[Dict[str, Any]]:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return None


def _run_cycle(dry_run: bool) -> subprocess.CompletedProcess:
    args = [
        sys.executable,
        str(RUNNER),
        "--max-improvements",
        "0" if dry_run else "1",
        "--timeout",
        "120",
    ]
    return subprocess.run(
        args,
        cwd=str(PROJECT_ROOT),
        capture_output=True,
        text=True,
        timeout=150,
    )


# launchctl print costs ~30–80 ms median (p95 up to ~285 ms) per spawn; the
# dashboard calls this twice on every rerun. Cache briefly so interactions
# don't wait on two subprocesses each time.
@st.cache_data(ttl=20, show_spinner=False)
def _launchd_state(label: str) -> Dict[str, Any]:
    try:
        result = subprocess.run(
            ["launchctl", "print", f"gui/{os.getuid()}/{label}"],
            capture_output=True,
            text=True,
            timeout=3,
        )
        text = result.stdout + result.stderr
        state = "unbekannt"
        last_exit = "?"
        interval = "?"
        for line in text.splitlines():
            stripped = line.strip()
            if stripped.startswith("state ="):
                state = stripped.split("=", 1)[1].strip()
            elif stripped.startswith("last exit code ="):
                last_exit = stripped.split("=", 1)[1].strip()
            elif stripped.startswith("run interval ="):
                interval = stripped.split("=", 1)[1].strip()
        return {
            "loaded": result.returncode == 0,
            "state": state,
            "last_exit": last_exit,
            "run_interval": interval,
        }
    except Exception as error:
        return {"loaded": False, "error": str(error)}


def _free_llm_health() -> Dict[str, Any]:
    url = os.getenv("FREE_LLM_API_URL", "http://127.0.0.1:3001/v1")
    root = url.rstrip("/")
    if root.endswith("/v1"):
        root = root[:-3]
    try:
        response = requests.get(f"{root}/api/ping", timeout=3)
        info: Dict[str, Any] = {
            "reachable": response.status_code == 200,
            "status_code": response.status_code,
            "url": f"{root}/api/ping",
            # chat_working wird aus der Session übernommen (siehe _render_sommelier_tab)
            # ein separater Chat-Test-Request würde den FreeLLM unnötig belasten.
        }
        api_key = os.getenv("FREE_LLM_API_KEY", "")
        if api_key:
            try:
                models_resp = requests.get(
                    f"{root}/v1/models",
                    headers={"Authorization": f"Bearer {api_key}"},
                    timeout=3,
                )
                if models_resp.status_code == 200:
                    data = models_resp.json()
                    info["model_count"] = len(
                        data if isinstance(data, list) else data.get("data", [])
                    )
            except Exception:
                pass
        return info
    except Exception as error:
        return {"reachable": False, "url": f"{root}/api/ping", "error": str(error)}


def _free_llm_pool_health() -> Dict[str, Any]:
    """Read-only Pool-Überblick aus der FreeLLMAPI-SQLite (keine Secrets)."""
    db = PROJECT_ROOT / "freellmapi" / "server" / "data" / "freeapi.db"
    if not db.exists():
        return {}
    try:
        import sqlite3

        now_ms = int(datetime.now().timestamp() * 1000)
        con = sqlite3.connect(f"file:{db}?mode=ro", uri=True, timeout=2)
        try:
            info: Dict[str, Any] = {
                "enabled_models": con.execute(
                    "SELECT COUNT(*) FROM models WHERE enabled=1"
                ).fetchone()[0],
                "cooldowns_active": con.execute(
                    "SELECT COUNT(*) FROM rate_limit_cooldowns WHERE expires_at_ms > ?",
                    (now_ms,),
                ).fetchone()[0],
            }
            rows = dict(
                con.execute(
                    "SELECT status, COUNT(*) FROM requests "
                    "WHERE created_at >= datetime('now','-15 minutes') GROUP BY status"
                ).fetchall()
            )
            info["ok_15m"] = rows.get("success", 0)
            info["err_15m"] = rows.get("error", 0)
            last = con.execute(
                "SELECT status, created_at FROM requests ORDER BY id DESC LIMIT 1"
            ).fetchone()
            if last:
                info["last_status"] = last[0]
                info["last_at"] = last[1]
            return info
        finally:
            con.close()
    except Exception:
        return {}


def _ultron_gateway_url() -> str:
    return os.getenv("ULTRON_GATEWAY_URL", "http://127.0.0.1:8010").rstrip("/")


def _ultron_gateway_health() -> Dict[str, Any]:
    url = _ultron_gateway_url()
    try:
        response = requests.get(f"{url}/health", timeout=1.5)
        return {"reachable": response.status_code == 200, "url": url}
    except Exception:
        return {"reachable": False, "url": url}


def _recent_mentor_questions(limit: int = 6) -> List[Dict[str, Any]]:
    """Letzte Fragen aus Mentor-Chat und Ultron-Gateway (read-only, für die Sidebar)."""
    entries: List[Dict[str, Any]] = []
    language = _lang()
    sources = (
        (
            PROJECT_ROOT / "logs" / "swarm" / "sommelier_chat.jsonl",
            t("sidebar.source_mentor_chat", language),
        ),
        (
            PROJECT_ROOT / "logs" / "ultron" / "gateway_chat.jsonl",
            t("sidebar.source_ultron_gateway", language),
        ),
    )
    for path, label in sources:
        try:
            lines = path.read_text(encoding="utf-8").splitlines()[-limit:]
        except OSError:
            continue
        for line in lines:
            try:
                rec = json.loads(line)
            except Exception:
                continue
            if str(rec.get("client") or "").startswith("qna-eval"):
                continue
            entries.append({
                "zeit": str(rec.get("timestamp") or ""),
                "quelle": label,
                "frage": str(rec.get("question") or "")[:160],
                "antwort": str(rec.get("answer") or "")[:220],
            })
    entries.sort(key=lambda e: e["zeit"], reverse=True)
    return entries[:limit]


def _free_llm_models() -> Optional[List[Dict[str, Any]]]:
    """
    Versucht, den FreeLLM-Modellkatalog zu lesen (read-only, keine Secrets im Log).
    Erfordert Auth (/api/models mit requireAuth) — bei 401 oder nicht erreichbarem
    Dienst liefert None und das Panel zeigt stattdessen die lokalen Quellen an.
    """
    url = os.getenv("FREE_LLM_API_URL", "http://127.0.0.1:3001/v1")
    root = url.rstrip("/")
    if root.endswith("/v1"):
        root = root[:-3]
    try:
        response = requests.get(f"{root}/api/models", timeout=5)
        if response.status_code == 200:
            data = response.json()
            return data if isinstance(data, list) else data.get("data", [])
        return None
    except Exception:
        return None


def _registered_providers() -> List[str]:
    """
    Liest die registrierten FreeLLM-Provider aus dem Quellcode
    (freellmapi/server/src/providers/index.ts) — rein referenziell, keine Änderung.
    """
    providers_path = PROJECT_ROOT / "freellmapi" / "server" / "src" / "providers" / "index.ts"
    try:
        text = providers_path.read_text(encoding="utf-8", errors="replace")
    except Exception:
        return []
    import re

    # platform: 'name'  oder  platform: "name"
    names = re.findall(r"platform:\s*['\"]([^'\"]+)['\"]", text)
    # Dedupliziert, Reihenfolge erhalten
    seen: set[str] = set()
    result: List[str] = []
    for name in names:
        if name not in seen:
            seen.add(name)
            result.append(name)
    return result


def _agent_model_summary() -> List[Dict[str, Any]]:
    """
    Liest config/agent_model_mapping.json und liefert eine kompakte Zusammenfassung
    pro Agent: Name, primäres Modell, Provider, Anzahl Fallbacks, Task-Typen.
    """
    mapping_path = PROJECT_ROOT / "config" / "agent_model_mapping.json"
    try:
        mapping = json.loads(mapping_path.read_text(encoding="utf-8"))
    except Exception:
        return []

    agents = mapping.get("agent_model_mapping", {}) or {}
    summary: List[Dict[str, Any]] = []
    for agent_name, cfg in agents.items():
        primary = cfg.get("primary_model", "–")
        fallbacks = cfg.get("fallback_models", []) or []
        task_types = cfg.get("task_types", []) or []
        provider = cfg.get("provider", "auto")
        summary.append(
            {
                "agent": agent_name,
                "primary_model": primary,
                "provider": provider,
                "fallback_count": len(fallbacks),
                "task_types": ", ".join(task_types),
            }
        )
    summary.sort(key=lambda x: x["agent"])
    return summary


def _parse_iso(value: Optional[str]) -> Optional[datetime]:
    if not value:
        return None
    try:
        return datetime.fromisoformat(value)
    except Exception:
        return None


def _format_age(value: Optional[str]) -> str:
    language = _lang()
    dt = _parse_iso(value)
    if dt is None:
        return "–"
    if dt.tzinfo is None:
        dt = dt.astimezone()
    delta = datetime.now().astimezone() - dt
    seconds = max(0, int(delta.total_seconds()))
    if seconds < 60:
        return t("age.seconds", language, n=seconds)
    if seconds < 3600:
        return t("age.minutes", language, n=seconds // 60)
    return t(
        "age.hours",
        language,
        h=seconds // 3600,
        m=(seconds % 3600) // 60,
    )


def _status_pill(label: str, ok: Optional[bool]) -> str:
    css = "pill-ok" if ok else ("pill-err" if ok is False else "pill-warn")
    return f'<span class="pill {css}">{label}</span>'


def _badge(status: str) -> str:
    mapping = {
        "pending": ("badge.pending", "pill-warn"),
        "approved": ("badge.approved", "pill-ok"),
        "rejected": ("badge.rejected", "pill-err"),
        "executed": ("badge.executed", "pill-ok"),
        "failed": ("badge.failed", "pill-err"),
    }
    key, css = mapping.get(status, (None, "pill-warn"))
    label = t(key, _lang()) if key else status
    return f'<span class="pill {css}">{label}</span>'


def _resolve_target(rel_path: str) -> Optional[Path]:
    """Resolve a project-relative path and refuse traversal outside the repo."""
    if not rel_path:
        return None
    root = PROJECT_ROOT.resolve()
    try:
        target = (root / rel_path).resolve()
        target.relative_to(root)
    except Exception:
        return None
    return target


def _code_language(file_path: str) -> str:
    suffix = Path(file_path or "").suffix.lower()
    return {
        ".py": "python",
        ".sql": "sql",
        ".json": "json",
        ".sh": "bash",
        ".bash": "bash",
        ".md": "markdown",
        ".ts": "typescript",
        ".tsx": "tsx",
        ".yml": "yaml",
        ".yaml": "yaml",
        ".toml": "toml",
    }.get(suffix, "text")


def _change_preview(change: Dict[str, Any]) -> Dict[str, Any]:
    """Describe what would happen to the target file without writing anything."""
    language = _lang()
    rel_path = change.get("file_path", "")
    action = change.get("action", "")
    target = _resolve_target(rel_path)
    exists = bool(target and target.exists() and target.is_file())
    existing = ""
    if exists and target is not None:
        try:
            existing = target.read_text(encoding="utf-8", errors="replace")[:2500]
        except Exception as error:
            existing = t("preview.read_error", language, error=error)
    if action == "add" and exists:
        verdict = t("preview.verdict_add_exists", language)
    elif action == "add":
        verdict = t("preview.verdict_add_new", language)
    elif action == "modify" and exists:
        verdict = t("preview.verdict_modify_exists", language)
    elif action == "modify":
        verdict = t("preview.verdict_modify_missing", language)
    else:
        verdict = t("preview.verdict_action", language, action=action or "–")
    return {
        "file_path": rel_path or t("preview.no_path", language),
        "action": action or "–",
        "exists": exists,
        "verdict": verdict,
        "existing": existing,
        "proposed": change.get("code_preview", ""),
        "language": _code_language(rel_path),
    }


def _render_eval_comparison(eval_data: dict) -> None:
    language = _lang()
    comparison = eval_data.get("comparison") or {}
    delta = comparison.get("delta_pct")
    if delta is not None:
        prev = comparison.get("previous_score_pct")
        st.caption(
            t(
                "qna.delta_caption",
                language,
                delta=delta,
                prev=prev,
                ts=comparison.get("previous_timestamp", "–"),
            )
        )
    if comparison.get("regression"):
        regressed = ", ".join(map(str, comparison.get("regressed_cases") or []))
        st.warning(
            t("qna.regression_warning", language)
            + (f": {regressed}" if regressed else t("qna.regression_none", language))
        )
    trend = eval_data.get("trend") or []
    if len(trend) >= 2:
        series = {
            t("qna.chart_coverage", language): {
                str(point.get("timestamp") or index)[-19:]: point.get("score_pct", 0)
                for index, point in enumerate(trend)
            }
        }
        st.line_chart(series, height=140)


def _render_outcome_tracking(outcomes_state: dict, latest_record: dict) -> None:
    language = _lang()
    st.markdown(t("outcome.title", language))
    items = outcomes_state.get("items") or {}
    cycle_info = latest_record.get("cycle", {}) or {}
    feedback = cycle_info.get("decision_feedback") or {}
    feedback_parts = []
    if feedback.get("suppressed"):
        feedback_parts.append(
            t("outcome.suppressed", language, n=len(feedback["suppressed"]))
        )
    if feedback.get("dampened"):
        feedback_parts.append(t("outcome.dampened", language, n=len(feedback["dampened"])))
    if feedback.get("priorities"):
        feedback_parts.append(
            t("outcome.priorities", language, n=len(feedback["priorities"]))
        )
    st.caption(
        t("outcome.caption", language)
        + (
            t("outcome.last_run_suffix", language, parts=", ".join(feedback_parts))
            if feedback_parts
            else ""
        )
    )
    if not items:
        st.info(t("outcome.no_items", language))
        return
    summaries = []
    regressed = []
    for entry in items.values():
        if not isinstance(entry, dict):
            continue
        checks = entry.get("checks") or {}
        row = {
            t("outcome.col_proposal", language): entry.get("title", ""),
            t("outcome.col_executed", language): entry.get("executed_at", ""),
            t("outcome.col_latest", language): entry.get("latest_outcome", "pending"),
            "24h": (checks.get("24h") or {}).get("outcome", "–"),
            "7d": (checks.get("7d") or {}).get("outcome", "–"),
            t("outcome.col_deltas", language): ", ".join(
                f"{key}={value}"
                for key, value in ((entry.get("checks") or {}).get("24h") or {})
                .get("deltas", {})
                .items()
            ),
        }
        summaries.append(row)
        if entry.get("latest_outcome") == "regressed":
            regressed.append(str(entry.get("title") or entry.get("id") or ""))
    st.dataframe(summaries, width="stretch", hide_index=True)
    if regressed:
        st.warning(
            t("outcome.regressed", language, names=", ".join(regressed))
        )


def _render_emergence_layer(latest_record: dict) -> None:
    language = _lang()
    st.markdown(t("emergence.title", language))
    st.caption(t("emergence.caption", language))
    registry = load_registry_snapshot(PROJECT_ROOT) or {}
    agents = registry.get("agents") or []
    markers = active_markers(PROJECT_ROOT)
    col_registry, col_markers = st.columns(2)
    with col_registry:
        st.markdown(f"#### {t('emergence.registry_title', language)}")
        if agents:
            st.caption(
                t(
                    "emergence.registry_caption",
                    language,
                    n=len(agents),
                    at=registry.get("generated_at", "–"),
                )
            )
            with st.expander(t("emergence.registry_toggle", language)):
                rows = [
                    {
                        t("emergence.col_id", language): agent.get("id", ""),
                        t("emergence.col_role", language): agent.get("role", ""),
                        t("emergence.col_layer", language): agent.get("layer", ""),
                        t("emergence.col_capabilities", language): ", ".join(
                            map(str, agent.get("capabilities") or [])
                        ),
                        t("emergence.col_approval", language): (
                            "✅" if agent.get("requires_approval") else "–"
                        ),
                    }
                    for agent in agents
                ]
                st.dataframe(rows, width="stretch", hide_index=True)
        else:
            st.info(t("emergence.no_registry", language))
    with col_markers:
        st.markdown(f"#### {t('emergence.markers_title', language)}")
        if markers:
            st.caption(
                t("emergence.markers_caption", language, n=len(markers))
            )
            rows = []
            for marker in markers[:20]:
                value = marker.get("value") or {}
                signal = value.get("outcome") or value.get("score", "–")
                rows.append(
                    {
                        t("emergence.col_kind", language): marker.get("kind", ""),
                        t("emergence.col_key", language): marker.get("key", ""),
                        t("emergence.col_strength", language): round(
                            float(marker.get("strength") or 0), 2
                        ),
                        t("emergence.col_value", language): signal,
                        t("emergence.col_source", language): marker.get("source", ""),
                        t("emergence.col_updated", language): marker.get("updated_at", ""),
                    }
                )
            st.dataframe(rows, width="stretch", hide_index=True)
        else:
            st.info(t("emergence.no_markers", language))


def _load_service_catalog() -> List[Dict[str, Any]]:
    """Read the curated port/service catalog (read-only, no secrets)."""
    try:
        data = json.loads(PROJECT_LIBRARY_PATH.read_text(encoding="utf-8"))
    except Exception:
        return []
    entries = data.get("entries") if isinstance(data, dict) else None
    if not isinstance(entries, list):
        return []
    return [
        entry
        for entry in entries
        if isinstance(entry, dict) and str(entry.get("id") or "").strip()
    ]


def _probe_service(url: str, timeout: float = 0.5) -> bool:
    try:
        response = requests.get(url, timeout=timeout)
        return 200 <= response.status_code < 400
    except Exception:
        return False


def _render_service_catalog() -> None:
    language = _lang()
    entries = _load_service_catalog()
    st.markdown(t("services.title", language))
    st.caption(t("services.caption", language))
    if not entries:
        st.info(t("services.empty", language))
        return
    rows: List[Dict[str, Any]] = []
    linkable: List[Dict[str, Any]] = []
    for entry in entries:
        urls = entry.get("urls") if isinstance(entry.get("urls"), dict) else {}
        primary = str(entry.get("url") or next((v for v in urls.values() if v), "") or "")
        kind = str(entry.get("kind") or "")
        probe_url = str(urls.get("health") or primary or "")
        if kind in ("web", "service") and probe_url.startswith(("http://", "https://")):
            online = _probe_service(probe_url)
            status = t("services.online" if online else "services.offline", language)
        else:
            status = t("services.neutral", language)
        if primary.startswith(("http://", "https://")):
            linkable.append({**entry, "_primary_url": primary})
        rows.append(
            {
                t("services.col_name", language): entry.get("name") or entry.get("id"),
                t("services.col_kind", language): kind or "–",
                t("services.col_status", language): status,
                t("services.col_url", language): primary or "–",
                t("services.col_description", language): entry.get("description") or "",
            }
        )
    st.dataframe(rows, width="stretch", hide_index=True)
    if linkable:
        cols = st.columns(min(4, len(linkable)))
        for index, entry in enumerate(linkable):
            with cols[index % len(cols)]:
                st.link_button(
                    str(entry.get("name") or entry.get("id")),
                    entry["_primary_url"],
                )


# ---------------------------------------------------------------------------
# Sidebar / Status
# ---------------------------------------------------------------------------
latest = _load_json(LATEST_PATH) or {}
qna_prompt = _load_json(QNA_PROMPT_LATEST) or {}
qna_live = _load_json(QNA_LIVE_LATEST) or {}
outcomes_state = _load_json(OUTCOMES_PATH) or {}
approvals_store = load_approvals(APPROVALS_PATH)
masterschool_overview = build_masterschool_overview()
approval_items = approvals_store.get("items", {})
counts = Counter(item.get("status", "pending") for item in approval_items.values())
pending_items = [
    item for item in approval_items.values() if item.get("status") == "pending"
]
free_llm = _free_llm_health()
ultron_gw = _ultron_gateway_health()
swarm_launchd = _launchd_state("com.sommelier.swarm")
freellm_launchd = _launchd_state("com.sommelier.freellm")

st.session_state.setdefault("ui_language", DEFAULT_LANGUAGE)
with st.sidebar:
    current_language = _lang()
    st.markdown(f"## {t('sidebar.control_title', current_language)}")
    language = current_language
    # Chat-Verfügbarkeit aus Session merken (basierend auf letztem run_sommelier_chat)
    chat_working = bool(st.session_state.get("sommelier_chat_working", False))
    chat_tested = bool(st.session_state.get("sommelier_chat_tested", False))
    if free_llm.get("reachable") and chat_working:
        freellm_status_label = t("sidebar.freellm_online_chat", language)
        freellm_status_ok = True
    elif free_llm.get("reachable") and chat_tested:
        freellm_status_label = t("sidebar.freellm_chat_failed", language)
        freellm_status_ok = False
    elif free_llm.get("reachable"):
        freellm_status_label = t("sidebar.freellm_chat_untested", language)
        freellm_status_ok = None  # ungewiss
    else:
        freellm_status_label = t("sidebar.freellm_offline", language)
        freellm_status_ok = False
    st.markdown(
        _status_pill(freellm_status_label, freellm_status_ok)
        + _status_pill(
            t("sidebar.swarm_state", language, state=swarm_launchd.get("state", "?")),
            swarm_launchd.get("loaded") and swarm_launchd.get("last_exit") in {"0", "(never exited)"},
        )
        + _status_pill(
            t("sidebar.freellm_service", language, state=freellm_launchd.get("state", "?")),
            freellm_launchd.get("state") == "running",
        )
        + _status_pill(
            t(
                "sidebar.ultron_gateway_pill",
                language,
                state=t(
                    "sidebar.online" if ultron_gw.get("reachable") else "sidebar.offline",
                    language,
                ),
            ),
            ultron_gw.get("reachable"),
        ),
        unsafe_allow_html=True,
    )
    st.markdown(
        f"[{t('sidebar.open_ultron', language)}]({ultron_gw['url']}/)"
    )
    st.markdown(
        f"[{t('sidebar.open_operator_chat', language)}]({ultron_gw['url']}/chat)"
    )
    with st.expander(t("sidebar.recent_questions", language)):
        _recent_entries = _recent_mentor_questions()
        if _recent_entries:
            for _e in _recent_entries:
                st.caption(f"{_e['zeit']} · {_e['quelle']}")
                st.markdown(t("sidebar.q_label", language, text=_e["frage"]))
                st.caption(t("sidebar.a_label", language, text=_e["antwort"]))
        else:
            st.caption(t("sidebar.no_questions", language))
    st.caption(
        t("sidebar.swarm_interval", language, interval=swarm_launchd.get("run_interval", "?"))
    )
    st.caption(t("sidebar.last_exit", language, exit=swarm_launchd.get("last_exit", "?")))
    st.divider()
    if st.button(t("sidebar.reload_data", language), width="stretch"):
        st.rerun()
    st.divider()
    st.caption(t("sidebar.approvals_hint", language))

# ---------------------------------------------------------------------------
# Header
# ---------------------------------------------------------------------------
lang_spacer, lang_switch_col = st.columns([8, 2])
with lang_switch_col:
    selected_language = st.segmented_control(
        t("sidebar.language", language),
        options=list(LANGUAGES.keys()),
        format_func=lambda code: "Deutsch" if code == "de" else "English",
        selection_mode="single",
        required=True,
        key="ui_language",
        width="stretch",
    )
    if selected_language:
        language = normalize_language(selected_language)
st.markdown(
    f"""
    <div class="hero">
        <h1>{t('header.title', language)}</h1>
        <p>{t('header.subtitle', language)}</p>
    </div>
    """,
    unsafe_allow_html=True,
)

cycle = latest.get("cycle", {}) or {}
opportunities = latest.get("opportunities_top", []) or []
advisory = latest.get("llm_advisory", {}) or {}
started_at = latest.get("started_at")
next_run_text = "–"
started_dt = _parse_iso(started_at)
if started_dt is not None:
    if started_dt.tzinfo is None:
        started_dt = started_dt.astimezone()
    next_due = started_dt + timedelta(seconds=RUN_INTERVAL_SECONDS)
    next_run_text = next_due.strftime("%d.%m.%Y %H:%M")

m1, m2, m3, m4, m5 = st.columns(5)
if not free_llm.get("reachable"):
    _freellm_metric = t("metric.freellm_offline", language)
elif st.session_state.get("sommelier_chat_working", False):
    _freellm_metric = t("metric.freellm_online", language)
elif st.session_state.get("sommelier_chat_tested", False):
    _freellm_metric = t("metric.freellm_chat_error", language)
else:
    _freellm_metric = t("metric.freellm_ping_untested", language)
m1.metric(t("metric.freellm", language), _freellm_metric)
m2.metric(
    t("metric.last_run", language),
    latest.get("status", t("metric.no_run", language)),
    _format_age(started_at) if started_at else None,
)
m3.metric(t("metric.opportunities", language), cycle.get("opportunities_found", 0))
m4.metric(t("metric.implemented", language), cycle.get("improvements_made", 0))
m5.metric(
    t("metric.open_approvals", language),
    len(pending_items),
    t("metric.approved", language, n=counts.get("approved", 0)),
)

TAB_LABELS = {
    "uebersicht": t("tabs.overview", language),
    "freigaben": t("tabs.approvals", language, n=len(pending_items)),
    "advisor": t("tabs.advisor", language),
    "sommelier": t("tabs.sommelier", language),
    "masterschool": t("tabs.masterschool", language),
    "verlauf": t("tabs.history", language),
}
requested_tab = st.session_state.pop("sommelier_goto_tab", None)
tab_default = requested_tab if requested_tab in TAB_LABELS.values() else None
tab_overview, tab_approvals, tab_advisor, tab_sommelier, tab_masterschool, tab_history = st.tabs(
    list(TAB_LABELS.values()),
    default=tab_default,
)

# ---------------------------------------------------------------------------
# Overview
# ---------------------------------------------------------------------------
with tab_overview:
    col_a, col_b = st.columns([1.35, 1])
    with col_a:
        st.markdown(f"### {t('overview.last_run_title', language)}")
        st.markdown(
            f"""
            <div class="glass">
                <b>{t('overview.status', language)}:</b> {latest.get('status', '–')} &nbsp;·&nbsp;
                <b>{t('overview.duration', language)}:</b> {latest.get('duration_seconds', '–')} s<br>
                <b>{t('overview.started', language)}:</b> {started_at or '–'}<br>
                <b>{t('overview.next_run', language)}:</b> {next_run_text}<br>
                <b>{t('overview.improvements', language)}:</b> {cycle.get('improvements_made', 0)}
                &nbsp;·&nbsp; <b>{t('overview.open_approvals', language)}:</b> {len(pending_items)}
            </div>
            """,
            unsafe_allow_html=True,
        )
        if advisory.get("success"):
            st.markdown(f"### {t('overview.advisory_title', language)}")
            st.markdown(
                f'<div class="advisory">{advisory.get("content", "")}</div>',
                unsafe_allow_html=True,
            )
            st.caption(
                t(
                    "overview.provider_tokens",
                    language,
                    provider=advisory.get("provider", "–"),
                    tokens=advisory.get("usage", {}).get("total_tokens", "–"),
                )
            )
        elif advisory:
            st.info(
                t(
                    "overview.advisory_none",
                    language,
                    reason=str(
                        advisory.get("error")
                        or advisory.get("reason")
                        or "übersprungen"
                    ),
                )
            )
    with col_b:
        st.markdown(f"### {t('overview.actions_title', language)}")
        with st.container(border=True):
            st.write(f"**{t('overview.dryrun_desc', language)}**")
            if st.button(t("overview.dryrun_button", language), width="stretch"):
                with st.spinner(t("overview.dryrun_spinner", language)):
                    result = _run_cycle(dry_run=True)
                st.success(t("overview.dryrun_done", language, code=result.returncode))
                with st.expander(t("overview.dryrun_output", language)):
                    st.code((result.stdout + "\n" + result.stderr)[-6000:])
                if result.returncode == 0:
                    st.rerun()
        with st.container(border=True):
            st.write(f"**{t('overview.live_desc', language)}**")
            if st.button(t("overview.live_button", language), width="stretch"):
                with st.spinner(t("overview.live_spinner", language)):
                    result = _run_cycle(dry_run=False)
                st.success(t("overview.live_done", language, code=result.returncode))
                with st.expander(t("overview.live_output", language)):
                    st.code((result.stdout + "\n" + result.stderr)[-6000:])
                if result.returncode == 0:
                    st.rerun()
        st.caption(t("overview.launchd_hint", language))

    st.markdown(t("qna.title", language))
    st.caption(t("qna.caption", language))
    eval_col_prompt, eval_col_live = st.columns(2)
    with eval_col_prompt:
        with st.container(border=True):
            st.markdown(t("qna.prompt_title", language))
            if qna_prompt:
                st.metric(
                    t("qna.coverage", language),
                    f"{qna_prompt.get('score_pct', 0)} %",
                    t(
                        "qna.cases",
                        language,
                        passed=qna_prompt.get("passed_cases", 0),
                        total=qna_prompt.get("total_cases", 0),
                    ),
                )
                st.caption(
                    t(
                        "qna.meta",
                        language,
                        timestamp=qna_prompt.get("timestamp", "–"),
                        duration=qna_prompt.get("duration_ms", "–"),
                        mode=qna_prompt.get("mode", "prompt-only"),
                    )
                )
                if qna_prompt.get("low_coverage"):
                    low_names = ", ".join(map(str, qna_prompt.get("low_cases") or [])) or t("qna.threshold_missed", language)
                    st.warning(t("qna.low_gap", language, names=low_names))
                else:
                    st.success(t("qna.all_prompt_covered", language))
                _render_eval_comparison(qna_prompt)
                prompt_cases = qna_prompt.get("cases") or []
                if prompt_cases:
                    with st.expander(t("qna.prompt_cases_toggle", language)):
                        st.dataframe(
                            [
                                {
                                    t("qna.col_case", language): case.get("id", ""),
                                    t("qna.col_passed", language): case.get("passed", False),
                                    t("qna.col_score", language): case.get("score", 0),
                                    t("qna.col_gaps", language): ", ".join(case.get("failed_checks") or []),
                                }
                                for case in prompt_cases
                            ],
                            width="stretch",
                            hide_index=True,
                        )
            else:
                st.info(t("qna.no_prompt", language))
                st.caption(
                    "`operator_ultron/.venv/bin/python operator_ultron/scripts/qna_eval.py --prompt-only`"
                )
    with eval_col_live:
        with st.container(border=True):
            st.markdown(t("qna.live_title", language))
            if qna_live:
                st.metric(
                    t("qna.coverage", language),
                    f"{qna_live.get('score_pct', 0)} %",
                    t(
                        "qna.cases",
                        language,
                        passed=qna_live.get("passed_cases", 0),
                        total=qna_live.get("total_cases", 0),
                    ),
                )
                st.caption(
                    t(
                        "qna.meta",
                        language,
                        timestamp=qna_live.get("timestamp", "–"),
                        duration=qna_live.get("duration_ms", "–"),
                        mode=qna_live.get("mode", "live"),
                    )
                )
                if qna_live.get("low_coverage"):
                    low_names = ", ".join(map(str, qna_live.get("low_cases") or [])) or t("qna.threshold_missed", language)
                    st.warning(t("qna.low_gap", language, names=low_names))
                else:
                    st.success(t("qna.all_live_passed", language))
                _render_eval_comparison(qna_live)
                live_cases = qna_live.get("cases") or []
                if live_cases:
                    with st.expander(t("qna.live_cases_toggle", language)):
                        st.dataframe(
                            [
                                {
                                    t("qna.col_case", language): case.get("id", ""),
                                    t("qna.col_passed", language): case.get("passed", False),
                                    t("qna.col_score", language): case.get("score", 0),
                                    t("qna.col_latency", language): case.get("latency_ms", 0),
                                    t("qna.col_gaps", language): ", ".join(case.get("failed_checks") or []),
                                }
                                for case in live_cases
                            ],
                            width="stretch",
                            hide_index=True,
                        )
            else:
                st.info(t("qna.no_live", language))
                st.caption(
                    "`operator_ultron/.venv/bin/python operator_ultron/scripts/qna_eval.py --live --cleanup-logs`"
                )

    _render_outcome_tracking(outcomes_state, latest)
    _render_emergence_layer(latest)
    _render_service_catalog()

    st.markdown(f"### {t('overview.opportunities_title', language)}")
    if opportunities:
        rows = [
            {
                t("opp.col_type", language): item.get("type", ""),
                t("opp.col_description", language): item.get("description", ""),
                t("opp.col_confidence", language): round(float(item.get("confidence", 0)), 2),
                t("opp.col_time_saved", language): round(
                    float(item.get("estimated_time_saved_minutes", 0)), 1
                ),
            }
            for item in opportunities
        ]
        st.dataframe(rows, width="stretch", hide_index=True)
    else:
        st.info(t("overview.no_opportunities", language))

    st.markdown(f"### {t('overview.capacity_title', language)}")
    st.caption(t("overview.capacity_caption", language))

    free_llm_models = _free_llm_models()
    registered = _registered_providers()
    agent_summary = _agent_model_summary()

    cap_col1, cap_col2 = st.columns([1, 1.3])

    with cap_col1:
        st.markdown(f"#### {t('overview.providers_title', language)}")
        if registered:
            pills = []
            for p in registered:
                css = "pill-ok" if free_llm.get("reachable") else "pill-warn"
                pills.append(f'<span class="pill {css}">{p}</span>')
            st.markdown(" ".join(pills), unsafe_allow_html=True)
            st.caption(t("overview.provider_count", language, n=len(registered)))
        else:
            st.info(t("overview.no_providers", language))

        if free_llm_models is not None:
            st.markdown(f"#### {t('overview.models_title', language)}")
            by_platform: Dict[str, List[Dict[str, Any]]] = {}
            for m in free_llm_models:
                plat = m.get("platform", "unbekannt")
                by_platform.setdefault(plat, []).append(m)
            for plat, models in sorted(by_platform.items()):
                enabled = sum(1 for m in models if m.get("enabled"))
                st.markdown(
                    "**"
                    + t(
                        "overview.model_platform",
                        language,
                        platform=plat,
                        count=len(models),
                        enabled=enabled,
                    )
                    + "**"
                )
        elif free_llm.get("reachable"):
            st.info(t("overview.freellm_models_unavailable", language))
        else:
            st.info(t("overview.models_offline", language))

        pool_info = _free_llm_pool_health()
        if pool_info and free_llm.get("reachable"):
            st.markdown(t("overview.pool_title", language))
            st.caption(
                t(
                    "overview.pool_caption",
                    language,
                    models=free_llm.get("model_count", "?"),
                    enabled=pool_info.get("enabled_models", 0),
                    cooldowns=pool_info.get("cooldowns_active", 0),
                    ok=pool_info.get("ok_15m", 0),
                    err=pool_info.get("err_15m", 0),
                    status=pool_info.get("last_status", "–"),
                    at=pool_info.get("last_at", "–"),
                )
            )

    with cap_col2:
        st.markdown(f"#### {t('overview.agent_mapping_title', language)}")
        if agent_summary:
            rows = [
                {
                    t("overview.col_agent", language): a["agent"],
                    t("overview.col_primary_model", language): a["primary_model"],
                    t("overview.col_provider", language): a["provider"],
                    t("overview.col_fallbacks", language): a["fallback_count"],
                    t("overview.col_task_types", language): a["task_types"],
                }
                for a in agent_summary
            ]
            st.dataframe(rows, width="stretch", hide_index=True)
            st.caption(
                t("overview.agent_mapping_caption", language, n=len(agent_summary))
            )
        else:
            st.info(t("overview.no_mapping", language))

    # Hinweis zu DeepSeek / Grok-Groq
    st.markdown(t("overview.specialties_title", language))
    info_rows = [
        {
            t("overview.specialties_theme", language): t("overview.specialties_deepseek_topic", language),
            t("overview.specialties_desc", language): t("overview.specialties_deepseek_desc", language),
        },
        {
            t("overview.specialties_theme", language): t("overview.specialties_grok_topic", language),
            t("overview.specialties_desc", language): t("overview.specialties_grok_desc", language),
        },
        {
            t("overview.specialties_theme", language): t("overview.specialties_collision_topic", language),
            t("overview.specialties_desc", language): t("overview.specialties_collision_desc", language),
        },
    ]
    st.dataframe(info_rows, width="stretch", hide_index=True)

# ---------------------------------------------------------------------------
# Approvals
# ---------------------------------------------------------------------------
with tab_approvals:
    st.markdown(f"### {t('approvals.title', language)}")
    st.caption(t("approvals.caption", language))
    if not pending_items:
        st.success(t("approvals.no_pending", language))
    for item in sorted(pending_items, key=lambda x: x.get("created_at", ""), reverse=True):
        with st.container(border=True):
            head_l, head_r = st.columns([4, 1])
            with head_l:
                st.markdown(f"#### {item.get('title', 'Unnamed')}")
                st.caption(
                    t(
                        "approvals.id",
                        language,
                        id=item.get("id", "–"),
                        created_at=item.get("created_at", "–"),
                    )
                )
            with head_r:
                st.markdown(_badge(item.get("status", "pending")), unsafe_allow_html=True)
            is_eval_proposal = (
                item.get("kind") == "qna_coverage" or item.get("source") == "qna_eval"
            )
            if item.get("pattern_description"):
                st.write(t("approvals.pattern", language, pattern=item["pattern_description"]))
            is_mentor_code = item.get("kind") == "mentor_code"
            if is_eval_proposal:
                st.info(t("approvals.eval_info", language))
                if item.get("description"):
                    st.markdown(item["description"])
            if is_mentor_code:
                st.info(t("approvals.mentor_info", language))
                if item.get("description"):
                    st.markdown(item["description"])
            expander_label = (
                t("approvals.expander_details", language) if is_eval_proposal
                else (
                    t("approvals.expander_code", language)
                    if is_mentor_code
                    else t("approvals.expander_files", language)
                )
            )
            with st.expander(expander_label):
                if item.get("description") and not (is_eval_proposal or is_mentor_code):
                    st.markdown(item["description"])
                if is_mentor_code:
                    st.caption(
                        t(
                            "approvals.mentor_meta",
                            language,
                            language=item.get("language") or "–",
                            file=item.get("file_path") or "offen",
                        )
                    )
                    if item.get("code"):
                        st.code(str(item["code"]), language=_code_language(item.get("file_path", "")))
                changes = [] if is_mentor_code else item.get("changes", [])
                if changes:
                    st.markdown(t("approvals.changes_title", language))
                    st.dataframe(
                        [
                            {
                                t("approvals.col_file", language): c.get("file_path", ""),
                                t("approvals.col_action", language): c.get("action", ""),
                                t("approvals.col_description", language): c.get("description", ""),
                            }
                            for c in changes
                        ],
                        width="stretch",
                        hide_index=True,
                    )
                    for change in changes:
                        preview = change.get("code_preview")
                        if preview:
                            st.code(
                                preview,
                                language=_code_language(change.get("file_path", "")),
                            )
                if item.get("tests"):
                    st.markdown(t("approvals.tests", language, tests=", ".join(map(str, item["tests"]))))
                if item.get("rollback_plan"):
                    st.markdown(t("approvals.rollback", language, rollback=item["rollback_plan"]))
            feedback = st.text_input(
                t("approvals.feedback", language), key=f"feedback_{item.get('id')}"
            )
            b1, b2, b3 = st.columns(3)
            approve_label = (
                t("approvals.approve_ok", language)
                if is_eval_proposal
                else t("approvals.approve", language)
            )
            run_label = (
                t("approvals.approve_run_ok", language)
                if is_eval_proposal
                else t("approvals.approve_run", language)
            )
            if b1.button(approve_label, key=f"approve_{item.get('id')}", width="stretch"):
                decide_approval(
                    APPROVALS_PATH,
                    item["id"],
                    "approved",
                    feedback=feedback or None,
                )
                st.rerun()
            if not is_mentor_code and b2.button(
                run_label,
                key=f"approve_run_{item.get('id')}",
                width="stretch",
            ):
                decide_approval(
                    APPROVALS_PATH,
                    item["id"],
                    "approved",
                    feedback=feedback or None,
                )
                with st.spinner(t("approvals.executing_spinner", language)):
                    result = _run_cycle(dry_run=False)
                st.success(t("approvals.executed", language, code=result.returncode))
                with st.expander(t("overview.live_output", language)):
                    st.code((result.stdout + "\n" + result.stderr)[-6000:])
                st.rerun()
            if b3.button(t("approvals.reject", language), key=f"reject_{item.get('id')}", width="stretch"):
                decide_approval(
                    APPROVALS_PATH,
                    item["id"],
                    "rejected",
                    feedback=feedback or None,
                )
                st.rerun()

    decided = [
        item for item in approval_items.values() if item.get("status") != "pending"
    ]
    if decided:
        with st.expander(t("approvals.decision_history", language, n=len(decided))):
            st.dataframe(
                [
                    {
                        t("approvals.col_title", language): item.get("title", ""),
                        t("approvals.col_status", language): item.get("status", ""),
                        t("approvals.col_decided_by", language): item.get("decided_by") or "",
                        t("approvals.col_decided_at", language): item.get("decided_at") or "",
                        t("approvals.col_feedback", language): item.get("feedback") or "",
                        t("approvals.col_executed_at", language): item.get("executed_at") or "",
                    }
                    for item in sorted(
                        decided, key=lambda x: x.get("updated_at", ""), reverse=True
                    )
                ],
                width="stretch",
                hide_index=True,
            )

# ---------------------------------------------------------------------------
# Advisor
# ---------------------------------------------------------------------------
with tab_advisor:
    st.markdown(f"### {t('advisor.title', language)}")
    st.caption(t("advisor.caption", language))
    if not free_llm.get("reachable"):
        st.warning(t("advisor.unreachable", language))

    ordered_items = sorted(
        approval_items.values(),
        key=lambda x: x.get("updated_at") or x.get("created_at") or "",
        reverse=True,
    )
    ordered_items = sorted(
        ordered_items, key=lambda x: x.get("status") != "pending"
    )
    show_decided = st.toggle(
        t("advisor.show_decided", language),
        value=False,
        key="advisor_show_decided",
    )
    visible_items = ordered_items if show_decided else [
        item for item in ordered_items if item.get("status") == "pending"
    ]

    if not visible_items:
        if ordered_items:
            st.info(t("approvals.no_open", language))
        else:
            st.info(t("approvals.no_queue", language))
    else:
        id_to_item = {item["id"]: item for item in visible_items}
        if st.session_state.get("advisor_proposal_id") not in id_to_item:
            st.session_state.pop("advisor_proposal_id", None)

        def _format_proposal(proposal_id: str) -> str:
            item = id_to_item[proposal_id]
            title = item.get("title", "Unnamed")
            if len(title) > 72:
                title = title[:69] + "…"
            return f"[{item.get('status', 'pending')}] {title}"

        selected_id = st.selectbox(
            t("advisor.select", language),
            list(id_to_item.keys()),
            format_func=_format_proposal,
            key="advisor_proposal_id",
        )
        selected = id_to_item[selected_id]
        st.markdown(
            _badge(selected.get("status", "pending")), unsafe_allow_html=True
        )
        if selected.get("pattern_description"):
            st.write(
                t("advisor.pattern", language, pattern=selected["pattern_description"])
            )

        changes = selected.get("changes", []) or []
        with st.expander(
            t("advisor.change_preview_title", language),
            expanded=True,
        ):
            if not changes:
                st.caption(t("advisor.no_changes", language))
            for change in changes:
                preview = _change_preview(change)
                st.markdown(f"**`{preview['file_path']}`** — {preview['verdict']}")
                col_existing, col_proposed = st.columns(2)
                with col_existing:
                    st.caption(t("advisor.current_project", language))
                    if preview["exists"]:
                        st.code(
                            preview["existing"] or t("preview.empty", language),
                            language=preview["language"],
                        )
                    else:
                        st.caption(t("advisor.file_exists_not", language))
                with col_proposed:
                    st.caption(t("advisor.proposed_by", language))
                    st.code(
                        preview["proposed"] or t("preview.no_code", language),
                        language=preview["language"],
                    )

        st.markdown(t("advisor.action_choose", language))
        c1, c2, c3 = st.columns(3)
        run_mode: Optional[str] = None
        if c1.button(t("advisor.evaluate", language), key="advisor_eval", width="stretch"):
            run_mode = "evaluate"
        if c2.button(t("advisor.alternatives", language), key="advisor_alt", width="stretch"):
            run_mode = "alternative"
        if c3.button(t("advisor.preview", language), key="advisor_preview", width="stretch"):
            run_mode = "preview"

        question = st.text_area(
            t("advisor.custom_question", language),
            key="advisor_question",
            placeholder=t("advisor.custom_placeholder", language),
        )
        if st.button(t("advisor.send", language), key="advisor_custom", width="stretch"):
            if question.strip():
                run_mode = "custom"
            else:
                st.warning(t("advisor.enter_question", language))

        if run_mode:
            with st.spinner(t("advisor.analyzing_spinner", language)):
                try:
                    record = run_advisor(
                        PROJECT_ROOT,
                        selected,
                        mode=run_mode,
                        question=question.strip() if run_mode == "custom" else None,
                        language=language,
                    )
                except Exception as error:
                    record = {
                        "success": False,
                        "mode": run_mode,
                        "error": f"{type(error).__name__}: {error}",
                    }
            st.session_state.setdefault("advisor_results", {})[selected_id] = record

        record = st.session_state.get("advisor_results", {}).get(selected_id)
        if record:
            st.markdown(t("advisor.response_title", language))
            if record.get("success"):
                usage = record.get("usage") or {}
                st.caption(
                    t(
                        "advisor.meta",
                        language,
                        mode=record.get("mode", "–"),
                        timestamp=record.get("timestamp", "–"),
                        model=record.get("model") or "–",
                        tokens=usage.get("total_tokens", "–"),
                    )
                )
                with st.container(border=True):
                    st.markdown(record.get("content") or "(leer)")
                st.caption(t("advisor.readonly_hint", language))
            else:
                st.error(
                    t(
                        "advisor.error",
                        language,
                        error=record.get("error") or "–",
                    )
                )

        with st.expander(t("advisor.context_title", language)):
            try:
                context = build_advisor_context(PROJECT_ROOT, selected)
                st.caption(t("advisor.context_chars", language, n=len(context)))
                st.code(context, language="text")
            except Exception as error:
                st.caption(t("advisor.context_load_error", language, error=error))

    if ADVISOR_HISTORY_PATH.exists():
        history_records = []
        for line in ADVISOR_HISTORY_PATH.read_text(
            encoding="utf-8", errors="replace"
        ).splitlines()[-50:]:
            try:
                history_records.append(json.loads(line))
            except Exception:
                continue
        if history_records:
            with st.expander(
                t("advisor.history_title", language, n=len(history_records))
            ):
                st.dataframe(
                    [
                        {
                            t("advisor.col_time", language): rec.get("timestamp", ""),
                            t("advisor.col_proposal", language): rec.get("proposal_id", ""),
                            t("advisor.col_mode", language): rec.get("mode", ""),
                            t("advisor.col_ok", language): "✅" if rec.get("success") else "❌",
                            t("advisor.col_answer", language): (rec.get("content") or rec.get("error") or "")[
                                :160
                            ],
                        }
                        for rec in reversed(history_records)
                    ],
                    width="stretch",
                    hide_index=True,
                )

# ---------------------------------------------------------------------------
# Sommelier Chat (page guide + whitelisted page actions)
# ---------------------------------------------------------------------------
with tab_sommelier:
    st.markdown(f"### {t('sommelier.title', language)}")
    st.caption(t("sommelier.caption", language))

    # Keep chat history per language so switching DE/EN never shows stale
    # answers in the previous language.
    messages_key = f"sommelier_messages_{language}"
    pending_key = f"sommelier_pending_prompt_{language}"
    messages = st.session_state.setdefault(messages_key, [])
    incoming_prompt = st.session_state.pop(pending_key, None)

    with st.container(border=True):
        st.markdown(t("sommelier.welcome_title", language))
        st.markdown(t("sommelier.welcome_body", language))
        status_html = (
            _status_pill(
                t(
                    "sommelier.pill_freellm_online"
                    if free_llm.get("reachable")
                    else "sommelier.pill_freellm_offline",
                    language,
                ),
                bool(free_llm.get("reachable")),
            )
            + _status_pill(
                t("sommelier.pill_open_approvals", language, n=len(pending_items)),
                None,
            )
            + _status_pill(
                t(
                    "sommelier.pill_last_run",
                    language,
                    status=latest.get("status", t("metric.no_run", language)),
                ),
                latest.get("status") == "completed",
            )
            + _status_pill(
                t("sommelier.pill_executed", language, n=counts.get("executed", 0)),
                True,
            )
        )
        st.markdown(status_html, unsafe_allow_html=True)

        step1, step2, step3 = st.columns(3)
        with step1:
            st.markdown(t("sommelier.step1", language))
        with step2:
            st.markdown(t("sommelier.step2", language))
        with step3:
            st.markdown(t("sommelier.step3", language))
        st.caption(t("sommelier.nav_hint", language))

    st.markdown(t("sommelier.nav_title", language))
    nav_cols = st.columns(4)
    quick_nav = [
        ("uebersicht", t("tabs.overview", language)),
        ("freigaben", t("tabs.nav_approvals", language)),
        ("advisor", t("tabs.advisor", language)),
        ("verlauf", t("tabs.history", language)),
    ]
    for col, (tab_key, label) in zip(nav_cols, quick_nav):
        if col.button(
            label,
            key=f"sommelier_nav_{tab_key}",
            width="stretch",
        ):
            st.session_state["sommelier_goto_tab"] = TAB_LABELS[tab_key]
            st.rerun()

    if pending_items:
        first_pending = pending_items[0]
        first_title = str(first_pending.get("title", first_pending.get("id", "")))
        if len(first_title) > 70:
            first_title = first_title[:67] + "…"
        if st.button(
            t("sommelier.open_first_pending", language, title=first_title),
            key="sommelier_open_first_pending",
            width="stretch",
        ):
            st.session_state["sommelier_goto_tab"] = TAB_LABELS["advisor"]
            st.session_state["advisor_proposal_id"] = first_pending.get("id")
            st.rerun()

    quick_prompts = build_quick_prompts(pending_items, latest, language=language)
    if not free_llm.get("reachable"):
        st.info(t("sommelier.freellm_unreachable", language))
    with st.expander(
        t("sommelier.quick_title", language),
        expanded=not messages,
    ):
        q_cols = st.columns(2)
        for q_index, question in enumerate(quick_prompts):
            target_col = q_cols[q_index % 2]
            if target_col.button(
                f"{question.get('icon', '💬')} {question.get('label', '')}",
                key=f"sommelier_quick_{question.get('id', q_index)}",
                width="stretch",
            ):
                incoming_prompt = question.get("prompt")

    if incoming_prompt:
        history_before = list(messages)
        messages.append({"role": "user", "content": incoming_prompt})
        with st.spinner(t("sommelier.thinking_spinner", language)):
            record = run_sommelier_chat(
                PROJECT_ROOT,
                incoming_prompt,
                history=history_before,
                language=language,
            )
            answer = record.get("answer") or t("sommelier.no_answer", language)
        # Chat-Verfügbarkeit merken: True nur wenn FreeLLM selbst geantwortet hat
        # (nicht der lokale Offline-Fallback)
        st.session_state["sommelier_chat_working"] = bool(
            record.get("success") and not record.get("offline")
        )
        st.session_state["sommelier_chat_tested"] = True
        messages.append(
            {
                "role": "assistant",
                "content": answer,
                "action": record.get("action"),
                "meta": {
                    "success": record.get("success"),
                    "model": record.get("model"),
                    "timestamp": record.get("timestamp"),
                    "error": record.get("error"),
                    "offline": record.get("offline", False),
                },
            }
        )

    if messages:
        if st.button(t("sommelier.clear_chat", language), key="sommelier_clear_chat"):
            st.session_state[messages_key] = []
            st.rerun()

    for index, message in enumerate(messages):
        role = message.get("role", "assistant")
        with st.chat_message(role):
            st.markdown(message.get("content", ""))
            if role != "assistant":
                continue
            action = message.get("action")
            if not isinstance(action, dict):
                continue
            action_type = action.get("type")
            if action_type == "goto":
                target_key = action.get("tab")
                target_label = TAB_LABELS.get(target_key)
                if target_label and st.button(
                    t("sommelier.goto_button", language, label=target_label),
                    key=f"sommelier_action_goto_{index}",
                    width="stretch",
                ):
                    st.session_state["sommelier_goto_tab"] = target_label
                    st.rerun()
            elif action_type == "select_proposal":
                proposal_id = action.get("proposal_id")
                entry = approval_items.get(proposal_id) if proposal_id else None
                if entry and entry.get("status") == "pending":
                    title = entry.get("title", proposal_id)
                    if len(title) > 60:
                        title = title[:57] + "…"
                    if st.button(
                        t("sommelier.proposal_button", language, title=title),
                        key=f"sommelier_action_proposal_{index}",
                        width="stretch",
                    ):
                        st.session_state["sommelier_goto_tab"] = TAB_LABELS[
                            "advisor"
                        ]
                        st.session_state["advisor_proposal_id"] = proposal_id
                        st.rerun()
                else:
                    st.caption(t("sommelier.no_longer_open", language))

    chat_prompt = st.chat_input(
        t("sommelier.chat_input", language),
        key="sommelier_chat_input",
    )
    if chat_prompt:
        st.session_state[f"sommelier_pending_prompt_{language}"] = chat_prompt
        st.rerun()

# ---------------------------------------------------------------------------
# Masterschool (read-only local overview)
# ---------------------------------------------------------------------------
with tab_masterschool:
    overview = masterschool_overview
    goals = overview.get("goals")
    ms_session = overview.get("session") or {}
    st.markdown(f"### {t('masterschool.title', language)}")
    st.caption(t("masterschool.commands_caption", language))

    st.markdown(f"**{t('masterschool.session_title', language)}**")
    session = ms_session
    if not session.get("exists"):
        st.warning(t("masterschool.session_missing", language))
    elif session.get("fresh"):
        st.success(t("masterschool.session_fresh", language, days=session.get("max_age_days", 7)))
    else:
        st.warning(
            t(
                "masterschool.session_stale",
                language,
                hours=session.get("age_hours", "?"),
                days=session.get("max_age_days", 7),
            )
        )

    if not goals:
        st.info(t("masterschool.no_data", language))
    else:
        age_hours = overview.get("progress_age_hours")
        if age_hours is not None and age_hours > 24:
            st.warning(t("masterschool.stale_warning", language, hours=age_hours))
        m1, m2, m3, m4 = st.columns(4)
        m1.metric(t("masterschool.metric_program", language), goals.get("program", "?"))
        m2.metric(t("masterschool.metric_progress", language), f"{goals.get('percent', 0)}%")
        m3.metric(
            t("masterschool.metric_done", language),
            f"{goals.get('lessons_done', 0)}/{goals.get('lessons_total', 0)}",
        )
        updated = goals.get("fetched_at") or "–"
        m4.metric(t("masterschool.metric_updated", language), updated[:16] if updated != "–" else "–")

        st.markdown(f"#### {t('masterschool.goal_title', language)}")
        next_step = goals.get("next_step")
        if next_step:
            st.markdown(
                f"**{t('masterschool.next_title', language)}**"
            )
            st.info(
                f"{t('masterschool.next_unit', language, unit=next_step.get('unit_title', '?'))}  \n"
                f"{t('masterschool.next_sprint', language, sprint=next_step.get('sprint_title', '?'))}  \n"
                + t(
                    "masterschool.next_remaining",
                    language,
                    remaining=next_step.get("remaining", 0),
                    total=next_step.get("lessons_total", 0),
                    percent=next_step.get("percent", 0),
                )
            )
        else:
            st.success(t("masterschool.next_none", language))

        st.markdown(f"#### {t('masterschool.units_title', language)}")
        unit_rows = []
        for unit in goals.get("units") or []:
            status = unit.get("status", "open")
            unit_rows.append({
                t("masterschool.col_unit", language): f"{unit.get('title')} (SE{unit.get('shortId')})",
                t("masterschool.col_status", language): t(f"masterschool.status_{status}", language),
                t("masterschool.col_progress", language): f"{unit.get('percent', 0)}%",
                t("masterschool.col_lessons", language): f"{unit.get('lessons_done', 0)}/{unit.get('lessons_total', 0)}",
                t("masterschool.col_remaining", language): unit.get("remaining", 0),
            })
        if unit_rows:
            st.dataframe(unit_rows, width="stretch", hide_index=True)
        for unit in goals.get("units") or []:
            with st.expander(f"{unit.get('title')} — {unit.get('percent', 0)}%"):
                sprint_rows = []
                for sprint in unit.get("sprints") or []:
                    status = sprint.get("status", "open")
                    sprint_rows.append({
                        t("masterschool.col_sprint", language): sprint.get("title"),
                        t("masterschool.col_status", language): t(f"masterschool.status_{status}", language),
                        t("masterschool.col_lessons", language): f"{sprint.get('lessons_done', 0)}/{sprint.get('lessons_total', 0)}",
                        t("masterschool.col_progress", language): f"{sprint.get('percent', 0)}%",
                        t("masterschool.col_remaining", language): sprint.get("remaining", 0),
                    })
                if sprint_rows:
                    st.dataframe(sprint_rows, width="stretch", hide_index=True)

        st.markdown(f"#### {t('masterschool.activity_title', language)}")
        col_act, col_cmd = st.columns([1.3, 1])
        with col_act:
            activity = overview.get("activity") or []
            total_logged = overview.get("activity_total", len(activity))
            st.write(t("masterschool.activity_lessons", language, n=total_logged))
            if activity:
                latest = activity[0]
                st.caption(
                    t(
                        "masterschool.activity_latest",
                        language,
                        time=latest.get("timestamp") or "–",
                        unit=latest.get("unit", "?"),
                        percent=round(float(latest.get("progress") or 0) * 100, 1),
                    )
                )
                st.dataframe(
                    [
                        {
                            "Zeit" if language == "de" else "Time": row.get("timestamp"),
                            t("masterschool.col_unit", language): row.get("unit"),
                            t("masterschool.col_progress", language): f"{round(float(row.get('progress') or 0) * 100, 1)}%",
                            t("masterschool.col_verified", language): "✓" if row.get("verified") or row.get("completed") else "–",
                        }
                        for row in activity
                    ],
                    width="stretch",
                    hide_index=True,
                )
            else:
                st.caption(t("masterschool.activity_none", language))
            insights = overview.get("insights") or {}
            st.caption(
                t(
                    "masterschool.insights",
                    language,
                    n=insights.get("count", 0),
                    latest=insights.get("latest") or "–",
                )
            )
        with col_cmd:
            st.markdown(f"**{t('masterschool.commands_title', language)}**")
            st.code(
                "operator_ultron/.venv/bin/python -m scripts.masterschool.auth --check\n"
                "operator_ultron/.venv/bin/python -m scripts.masterschool.progress\n"
                "operator_ultron/.venv/bin/python -m scripts.masterschool.lesson --next\n"
                "operator_ultron/.venv/bin/python -m scripts.masterschool.lesson --solve",
                language="bash",
            )

    st.markdown("---")
    st.markdown(f"#### {t('masterschool.vision_title', language)}")
    st.caption(t("masterschool.vision_caption", language))
    vision_path = st.text_input(
        t("masterschool.vision_path", language),
        key="masterschool_vision_path",
    )
    uploaded = st.file_uploader(
        t("masterschool.vision_upload", language),
        type=["png", "jpg", "jpeg", "webp", "bmp", "tif", "tiff"],
        key="masterschool_vision_upload",
    )
    if st.button(t("masterschool.vision_button", language), key="masterschool_vision_run"):
        target = None
        temp_path = None
        if uploaded is not None:
            suffix = Path(uploaded.name).suffix or ".png"
            with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
                tmp.write(uploaded.getvalue())
                temp_path = Path(tmp.name)
            target = temp_path
        elif vision_path.strip():
            target = Path(vision_path.strip()).expanduser()
        if target is None:
            st.info(t("masterschool.vision_no_input", language))
        else:
            try:
                from src.ai.vision_audit import audit_screenshot, format_audit_for_prompt
                with st.spinner(t("masterschool.vision_button", language)):
                    audit = audit_screenshot(target, lang=language)
                if audit.get("error") and not audit.get("facts"):
                    st.error(t("masterschool.vision_error", language, error=audit.get("error")))
                else:
                    st.success(
                        t(
                            "masterschool.vision_state",
                            language,
                            state=audit.get("state", "unknown"),
                            confidence=f"{float(audit.get('confidence') or 0):.2f}",
                        )
                    )
                    evidence = ", ".join(str(e) for e in (audit.get("evidence") or []))
                    if evidence:
                        st.caption(t("masterschool.vision_facts", language, evidence=evidence))
                    st.code(audit.get("summary") or format_audit_for_prompt(audit, lang=language), language="text")
                    storage = audit.get("storage") or {}
                    storage_map = {
                        "local-only (caller path, no copy)": t("masterschool.vision_storage_local", language),
                        "in-memory only (max. 16 entries)": t("masterschool.vision_storage_memory", language),
                        "never written": t("masterschool.vision_storage_never", language),
                    }
                    st.caption(
                        t(
                            "masterschool.vision_storage",
                            language,
                            storage=t(
                                "masterschool.vision_storage_format",
                                language,
                                screenshots=storage_map.get(storage.get("screenshots"), storage.get("screenshots", "?")),
                                supabase=storage_map.get(storage.get("supabase"), storage.get("supabase", "?")),
                                vector=storage_map.get(storage.get("vector_memory"), storage.get("vector_memory", "?")),
                            ),
                        )
                    )
                    ocr = ((audit.get("facts") or {}).get("ocr_excerpt") or "").strip()
                    if ocr:
                        with st.expander(t("masterschool.vision_ocr", language)):
                            st.text(ocr[:2000])
            except Exception as exc:
                st.error(t("masterschool.vision_error", language, error=f"{type(exc).__name__}: {exc}"))
            finally:
                if temp_path is not None:
                    temp_path.unlink(missing_ok=True)

# ---------------------------------------------------------------------------
# History & logs
# ---------------------------------------------------------------------------
with tab_history:
    st.markdown(t("history.title", language))
    cycle_files = sorted(LOG_DIR.glob("cycle_*.json"), reverse=True)[:50]
    history_rows = []
    for file in cycle_files:
        data = _load_json(file)
        if not data:
            continue
        c = data.get("cycle", {}) or {}
        adv = data.get("llm_advisory", {}) or {}
        history_rows.append(
            {
                t("history.col_started", language): data.get("started_at", file.stem),
                t("history.col_status", language): data.get("status", ""),
                t("history.col_opportunities", language): c.get("opportunities_found", 0),
                t("history.col_implemented", language): c.get("improvements_made", 0),
                t("history.col_duration", language): data.get("duration_seconds", 0),
                t("history.col_freellm", language): "✅" if (data.get("freellm_health") or {}).get("reachable") else "❌",
                t("history.col_advisory", language): "✅" if adv.get("success") else "–",
            }
        )
    if history_rows:
        st.dataframe(history_rows, width="stretch", hide_index=True)
    else:
        st.info(t("history.no_logs", language))

    st.markdown(t("history.logs_title", language))
    for title, path in [
        ("Swarm stdout", LOG_DIR / "launchd.out.log"),
        ("Swarm stderr", LOG_DIR / "launchd.err.log"),
        (
            "FreeLLM stderr",
            PROJECT_ROOT / "logs" / "freellm" / "launchd.err.log",
        ),
    ]:
        with st.expander(title):
            if path.exists():
                content = path.read_text(encoding="utf-8", errors="replace")
                st.code(content[-8000:] if content else t("preview.empty", language), language="text")
            else:
                st.caption(t("history.log_missing", language))
