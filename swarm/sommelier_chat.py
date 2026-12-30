"""Master Sommelier chat: explains the Swarm Control Center and the project.

The chat is read-only. It may propose whitelisted navigation actions (open a tab
or select a pending proposal in the Advisor), which the dashboard renders as
explicit buttons. It never approves, rejects or executes anything. For mentor
questions it answers from the curated project knowledge map plus a read-only
live environment snapshot.
"""

from __future__ import annotations

import json
import re
from collections import Counter
from datetime import datetime
from pathlib import Path
from typing import Any, Callable, Dict, Iterable, List, Optional, Tuple

from swarm.advisor import ask_free_llm
from swarm.approvals import load_approvals
from swarm.i18n import DEFAULT_LANGUAGE, LANGUAGES, normalize_language, t
from swarm.project_knowledge import (
    build_environment_summary,
    load_project_knowledge,
)


def system_prompt(language: str = DEFAULT_LANGUAGE) -> str:
    """Liefert den Sommelier-System-Prompt in der gewählten Sprache."""
    return t("sommelier.system_prompt", language)


def page_map(language: str = DEFAULT_LANGUAGE) -> str:
    """Liefert die Sommelier-Seitenkarte in der gewählten Sprache."""
    return t("sommelier.page_map", language)


# Rückwärtskompatible Modul-Aliase (deutsch, Default-Sprache).
SYSTEM_PROMPT = system_prompt(DEFAULT_LANGUAGE)
PAGE_MAP = page_map(DEFAULT_LANGUAGE)

def base_quick_questions(language: str = DEFAULT_LANGUAGE) -> List[Dict[str, str]]:
    """Schnellfragen in der gewählten Sprache."""
    return [
        {
            "id": "approval_workflow",
            "icon": "📋",
            "label": t("sommelier.quick.approval_workflow.label", language),
            "prompt": t("sommelier.quick.approval_workflow.prompt", language),
        },
        {
            "id": "automation",
            "icon": "⚙️",
            "label": t("sommelier.quick.automation.label", language),
            "prompt": t("sommelier.quick.automation.prompt", language),
        },
        {
            "id": "rls_migration",
            "icon": "🛡️",
            "label": t("sommelier.quick.rls_migration.label", language),
            "prompt": t("sommelier.quick.rls_migration.prompt", language),
        },
        {
            "id": "logs",
            "icon": "📜",
            "label": t("sommelier.quick.logs.label", language),
            "prompt": t("sommelier.quick.logs.prompt", language),
        },
        {
            "id": "tech_architecture",
            "icon": "🏗️",
            "label": t("sommelier.quick.tech_architecture.label", language),
            "prompt": t("sommelier.quick.tech_architecture.prompt", language),
        },
        {
            "id": "projects_integrations",
            "icon": "🧩",
            "label": t("sommelier.quick.projects_integrations.label", language),
            "prompt": t("sommelier.quick.projects_integrations.prompt", language),
        },
        {
            "id": "dashboards_sommelier",
            "icon": "🗺️",
            "label": t("sommelier.quick.dashboards_sommelier.label", language),
            "prompt": t("sommelier.quick.dashboards_sommelier.prompt", language),
        },
    ]


# Rückwärtskompatibler Modul-Alias (deutsch, Default-Sprache).
BASE_QUICK_QUESTIONS: List[Dict[str, str]] = base_quick_questions(DEFAULT_LANGUAGE)


def build_quick_prompts(
    pending_items: Optional[Iterable[Dict[str, Any]]] = None,
    latest: Optional[Dict[str, Any]] = None,
    language: str = DEFAULT_LANGUAGE,
) -> List[Dict[str, str]]:
    """Build context-aware quick questions for the Sommelier welcome panel."""
    pending = list(pending_items or [])
    latest = latest or {}
    suggestions: List[Dict[str, str]] = []

    if pending:
        suggestions.append(
            {
                "id": "pending_overview",
                "icon": "📋",
                "label": t(
                    "sommelier.quick.pending_overview.label", language, n=len(pending)
                ),
                "prompt": t("sommelier.quick.pending_overview.prompt", language),
            }
        )

    status = str(latest.get("status") or "").strip()
    if status and status != "completed":
        suggestions.append(
            {
                "id": "failed_run",
                "icon": "⚠️",
                "label": t("sommelier.quick.failed_run.label", language),
                "prompt": t("sommelier.quick.failed_run.prompt", language),
            }
        )
    elif status:
        suggestions.append(
            {
                "id": "last_run",
                "icon": "🤖",
                "label": t("sommelier.quick.last_run.label", language),
                "prompt": t("sommelier.quick.last_run.prompt", language),
            }
        )

    suggestions.extend(base_quick_questions(language))
    return suggestions


TAB_ALIASES = {
    "uebersicht": "uebersicht",
    "übersicht": "uebersicht",
    "overview": "uebersicht",
    "start": "uebersicht",
    "dashboard": "uebersicht",
    "home": "uebersicht",
    "freigaben": "freigaben",
    "freigabe": "freigaben",
    "approvals": "freigaben",
    "approval": "freigaben",
    "queue": "freigaben",
    "advisor": "advisor",
    "berater": "advisor",
    "review": "advisor",
    "verlauf": "verlauf",
    "logs": "verlauf",
    "log": "verlauf",
    "history": "verlauf",
    "historie": "verlauf",
}

ACTION_RE = re.compile(r"\[\[ACTION:(\{.*?\})\]\]", re.DOTALL)


def _read_json(path: Path) -> Optional[Dict[str, Any]]:
    try:
        return json.loads(Path(path).read_text(encoding="utf-8"))
    except Exception:
        return None


def normalize_tab(value: Any) -> Optional[str]:
    if not isinstance(value, str):
        return None
    return TAB_ALIASES.get(value.strip().lower())


def parse_action(content: str) -> Tuple[str, Optional[Dict[str, Any]]]:
    """Strip ACTION directives from assistant text and return the last valid one."""
    if not content:
        return "", None
    action: Optional[Dict[str, Any]] = None
    for match in ACTION_RE.finditer(content):
        try:
            candidate = json.loads(match.group(1))
        except Exception:
            continue
        if isinstance(candidate, dict):
            action = candidate
    cleaned = ACTION_RE.sub("", content).strip()
    return cleaned, action


def validate_action(
    action: Optional[Dict[str, Any]], store: Dict[str, Any]
) -> Optional[Dict[str, Any]]:
    """Whitelist page actions: only navigation and selecting a pending proposal."""
    if not isinstance(action, dict):
        return None
    action_type = str(action.get("type", "")).strip().lower()
    if action_type in {"goto", "open_tab", "navigate", "tab"}:
        raw_tab = action.get("tab") or action.get("target") or action.get("name")
        tab = normalize_tab(raw_tab)
        if tab:
            return {"type": "goto", "tab": tab}
        return None
    if action_type in {"select_proposal", "open_proposal", "proposal"}:
        proposal_id = str(action.get("proposal_id") or action.get("id") or "").strip()
        entry = (store.get("items") or {}).get(proposal_id)
        if not entry or entry.get("status") != "pending":
            return None
        return {
            "type": "select_proposal",
            "proposal_id": proposal_id,
            "title": entry.get("title", ""),
        }
    return None


def build_state_summary(project_root: Path, language: str = DEFAULT_LANGUAGE) -> str:
    project_root = Path(project_root)
    lines: List[str] = []

    latest = _read_json(project_root / "logs" / "swarm" / "latest.json") or {}
    cycle = latest.get("cycle") or {}
    unknown_status = "unknown" if normalize_language(language) == "en" else "unbekannt"
    lines.append(
        t(
            "sommelier.state.last_run",
            language,
            status=latest.get("status", unknown_status),
            started=latest.get("started_at", "–"),
            opportunities=cycle.get("opportunities_found", "–"),
            improvements=cycle.get("improvements_made", "–"),
            duration=latest.get("duration_seconds", "–"),
        )
    )
    health = latest.get("freellm_health") or {}
    lines.append(
        t(
            "sommelier.state.freellm",
            language,
            reachable=t(
                "sommelier.state.freellm_reachable"
                if health.get("reachable")
                else "sommelier.state.freellm_unreachable",
                language,
            ),
        )
    )

    store = load_approvals(project_root / "data" / "swarm_approvals.json")
    items = store.get("items", {}) or {}
    counts = Counter(entry.get("status", "pending") for entry in items.values())
    lines.append(
        t(
            "sommelier.state.approvals",
            language,
            pending=counts.get("pending", 0),
            approved=counts.get("approved", 0),
            rejected=counts.get("rejected", 0),
            executed=counts.get("executed", 0),
            failed=counts.get("failed", 0),
        )
    )

    pending = [e for e in items.values() if e.get("status") == "pending"]
    if pending:
        lines.append(t("sommelier.state.pending_header", language))
        for item in pending[:12]:
            changes = item.get("changes") or []
            targets = ", ".join(c.get("file_path", "") for c in changes[:2])
            lines.append(
                t(
                    "sommelier.state.pending_item",
                    language,
                    id=item.get("id"),
                    title=str(item.get("title", ""))[:100],
                    files=(
                        t("sommelier.state.pending_file", language, files=targets)
                        if targets
                        else ""
                    ),
                )
            )
    else:
        lines.append(t("sommelier.state.pending_none", language))

    recent = [
        e for e in items.values() if e.get("status") in {"executed", "failed"}
    ]
    if recent:
        recent = sorted(
            recent, key=lambda e: e.get("executed_at") or "", reverse=True
        )[:5]
        lines.append(t("sommelier.state.recent_header", language))
        for item in recent:
            lines.append(
                t(
                    "sommelier.state.recent_item",
                    language,
                    status=item.get("status"),
                    title=str(item.get("title", ""))[:90],
                    at=item.get("executed_at", "–"),
                )
            )

    migrations_dir = project_root / "supabase" / "migrations"
    sql_files = (
        sorted(p.name for p in migrations_dir.glob("*.sql"))
        if migrations_dir.exists()
        else []
    )
    lines.append(
        t(
            "sommelier.state.migrations",
            language,
            files=(
                ", ".join(sql_files[:15]) if sql_files else t("sommelier.state.migrations_none", language)
            ),
        )
    )
    return "\n".join(lines)


def _format_history(
    history: Optional[Iterable[Dict[str, Any]]], language: str = DEFAULT_LANGUAGE
) -> str:
    if not history:
        return t("sommelier.history.no_history", language)
    lines: List[str] = []
    for entry in list(history)[-8:]:
        role = (
            t("sommelier.history.user", language)
            if entry.get("role") == "user"
            else t("sommelier.history.assistant", language)
        )
        content = str(entry.get("content", "")).strip()
        if not content:
            continue
        lines.append(f"{role}: {content[:1200]}")
    return "\n".join(lines) if lines else t("sommelier.history.no_history", language)


def build_sommelier_prompts(
    project_root: Path,
    question: str,
    history: Optional[Iterable[Dict[str, Any]]] = None,
    port_probe: Optional[Callable[[int], bool]] = None,
    language: str = DEFAULT_LANGUAGE,
) -> Tuple[str, str]:
    knowledge = load_project_knowledge(project_root, language=language)
    system_prompt_text = f"{system_prompt(language)}\n\n{page_map(language)}\n\n{knowledge}"
    state = build_state_summary(project_root, language=language)
    environment = build_environment_summary(
        project_root, port_probe=port_probe, language=language
    )
    history_text = _format_history(history, language=language)
    user_prompt = (
        f"### {t('sommelier.state.system_state', language)}\n{state}\n\n"
        f"### {t('sommelier.state.environment_status', language)}\n{environment}\n\n"
        f"### {t('sommelier.state.chat_history', language)}\n{history_text}\n\n"
        f"### {t('sommelier.state.user_question', language)}\n{question}"
    )
    return system_prompt_text, user_prompt


# ---------------------------------------------------------------------------
# Lokaler Fallback (ohne FreeLLM) für Mentor-Fragen
# ---------------------------------------------------------------------------

_TOPIC_SECTIONS: Dict[str, List[str]] = {
    "techstack": [
        "Techstack & Technologien",
        "Agent Factory",
        "Zero Pain",
        "FreeLLM",
        "Supabase",
        "RLS",
        "Schema-Drift",
        "schema drift",
        "Row Level Security",
        "Groq",
        "Qwen",
    ],
    "architecture": [
        "Architektur",
        "AQUAL",
        "Agent Factory",
        "Zero Pain",
        "Self-Improving Swarm",
        "Self-Improving-Swarm",
        "24/7",
    ],
    "integrations": [
        "Verbindungen & Integrationen",
        "FreeLLM",
        "Supabase",
        "RLS",
        "Schema-Drift",
        "schema drift",
        "Row Level Security",
        "GitHub",
        "Telegram",
        "launchd",
        "Weaviate",
        "Redis",
    ],
    "projects": [
        "Projekte",
        "Banking",
        "GitHub Harvester",
        "Knowledge Harvester",
        "YouTube",
        "NoteGPT",
        "Research Lab",
        "Masterschool",
    ],
    "dashboards": [
        "Dashboards & Zustände",
        "Dashboard",
        "dashboards",
        "Aktives Dashboard",
        "Weitere Dashboards",
        "Port",
        "8501",
        "8502",
        "8503",
        "8504",
        "3001",
    ],
    "sommelier_location": [
        "Wo der Master Sommelier lebt",
        "Master Sommelier",
        "sommelier_chat.py",
        "project_knowledge.py",
        "PROJECT_KNOWLEDGE.md",
        "swarm_dashboard.py",
    ],
}

# English counterparts for the curated English knowledge document. Matching
# checks both maps so mixed-language questions still find the right sections.
_TOPIC_SECTIONS_EN: Dict[str, List[str]] = {
    "techstack": [
        "Techstack",
        "Tech stack",
        "technologies",
        "Agent Factory",
        "Zero Pain",
        "FreeLLM",
        "Supabase",
        "RLS",
        "Schema-Drift",
        "schema drift",
        "Row Level Security",
        "Groq",
        "Qwen",
    ],
    "architecture": [
        "Architecture",
        "AQUAL",
        "Agent Factory",
        "Zero Pain",
        "Self-Improving Swarm",
        "24/7",
    ],
    "integrations": [
        "Connections & integrations",
        "Connections",
        "Integrations",
        "FreeLLM",
        "Supabase",
        "RLS",
        "Schema-Drift",
        "schema drift",
        "Row Level Security",
        "GitHub",
        "Telegram",
        "launchd",
        "Weaviate",
        "Redis",
    ],
    "projects": [
        "Projects",
        "Banking",
        "GitHub Harvester",
        "Knowledge Harvester",
        "YouTube",
        "NoteGPT",
        "Research Lab",
        "Masterschool",
    ],
    "dashboards": [
        "Dashboards & states",
        "Dashboards",
        "Dashboard",
        "Active dashboard",
        "Port",
        "8501",
        "8502",
        "8503",
        "8504",
        "3001",
    ],
    "sommelier_location": [
        "Where the Master Sommelier lives",
        "Master Sommelier",
        "sommelier_chat.py",
        "project_knowledge.py",
        "PROJECT_KNOWLEDGE.md",
        "swarm_dashboard.py",
    ],
}


def _topic_keywords(topic: str) -> List[str]:
    return list(_TOPIC_SECTIONS.get(topic, [])) + list(
        _TOPIC_SECTIONS_EN.get(topic, [])
    )


def _match_topics(question: str, language: str = DEFAULT_LANGUAGE) -> List[str]:
    """Erkennt, welche Projektthemen in der Frage vorkommen (keyword-basiert)."""
    q = (question or "").lower()
    matched: List[str] = []
    for topic in _TOPIC_SECTIONS:
        for kw in _topic_keywords(topic):
            if kw.lower() in q:
                matched.append(topic)
                break
    # Wenn nichts konkret passt und es ein allgemeiner Projekt-/Mentor-Thread ist,
    # liefere eine Übersicht aller Themen. Bare words use word boundaries so
    # "wasser" does not count as "was".
    general_markers = [
        "projekt",
        "project",
        "techstack",
        "tech stack",
        "architektur",
        "architecture",
        "dashboard",
        "sommelier",
        "sommetier",
    ]
    if not matched and (
        any(w in q for w in general_markers)
        or re.search(r"\b(?:wo|was|wer|wie|what|where|who|how|which)\b", q)
    ):
        matched = list(_TOPIC_SECTIONS.keys())
    return matched


def _offline_overview(language: str) -> str:
    """Kurze, geprüfte Projektübersicht für den Offline-Fallback (kein Roh-Dump)."""
    if normalize_language(language) == "en":
        return "\n".join([
            "- **Purpose:** Master Sommelier is the factual/knowledge core (project KB, "
            "`/ask`, `/dialog`); Ultron is the operator and voice (HUD, gateway, speech).",
            "- **Stack:** Python 3.13, FastAPI (`src/api/master_sommelier_api.py`, :8000), "
            "PostgreSQL/Supabase + RLS, Streamlit dashboard (`scripts/swarm_dashboard.py`, "
            ":8501), local FreeLLM proxy (:3001) with Ollama fallback.",
            "- **Swarm:** hourly LaunchAgent `com.sommelier.swarm` "
            "(`scripts/run_swarm_cycle.py`) with human approval gates; "
            "`com.sommelier.freellm` keeps the FreeLLM proxy alive.",
            "- **Scope:** distinguish active services from prototypes/vision; "
            "the LLM never approves or executes changes on its own.",
        ])
    return "\n".join([
        "- **Zweck:** Master Sommelier ist das Fakten-/Wissens-Gehirn (Projekt-KB, "
        "`/ask`, `/dialog`); Ultron ist Operator & Stimme (HUD, Gateway, Sprache).",
        "- **Stack:** Python 3.13, FastAPI (`src/api/master_sommelier_api.py`, :8000), "
        "PostgreSQL/Supabase + RLS, Streamlit-Dashboard (`scripts/swarm_dashboard.py`, "
        ":8501), lokaler FreeLLM-Proxy (:3001) mit Ollama-Fallback.",
        "- **Swarm:** stündlicher LaunchAgent `com.sommelier.swarm` "
        "(`scripts/run_swarm_cycle.py`) mit menschlichen Freigabe-Gates; "
        "`com.sommelier.freellm` hält den FreeLLM-Proxy am Laufen.",
        "- **Einordnung:** aktive Dienste von Prototypen/Vision unterscheiden; "
        "das LLM gibt niemals selbst Freigaben oder führt Änderungen aus.",
    ])


def _compact_knowledge_points(
    knowledge: str,
    topics: List[str],
    max_points: int = 6,
    max_chars: int = 900,
) -> List[str]:
    """Extract a handful of short bullet facts for the matched topics.

    Deliberately strips markdown tables/code blocks and caps each line so the
    offline answer stays readable instead of dumping the whole KB (-12k chars).
    """
    if not topics:
        return []
    if len(topics) >= len(_TOPIC_SECTIONS):
        # Broad "what is the project?" question: the overview already covers it.
        return []
    keywords = [kw.lower() for topic in topics for kw in _topic_keywords(topic)]
    capture = False
    section_capture = False
    raw_lines = knowledge.splitlines()
    entries: List[Tuple[str, str]] = []  # (kind, text)
    current_kind: Optional[str] = None
    current_text = ""

    def flush() -> None:
        nonlocal current_kind, current_text
        if current_text and current_kind:
            entries.append((current_kind, current_text.strip()))
        current_kind, current_text = None, ""

    def is_table_sep(s: str) -> bool:
        return bool(s) and set(s) <= set("|-: ")

    for idx, raw in enumerate(raw_lines):
        line = raw.strip()
        if line.startswith("## ") or line.startswith("### "):
            flush()
            heading = line.lstrip("# ").strip()
            hit = any(kw in heading.lower() for kw in keywords)
            if line.startswith("## "):
                section_capture = hit
                capture = hit
            else:
                capture = section_capture or hit
            continue
        if not capture or not line or line.startswith("```"):
            continue
        if is_table_sep(line):
            continue
        if line.startswith("|") and line.endswith("|"):
            nxt = raw_lines[idx + 1].strip() if idx + 1 < len(raw_lines) else ""
            if is_table_sep(nxt):
                continue  # markdown table header row
            flush()
            cells = [c.strip() for c in line.strip("|").split("|")]
            if len(cells) >= 2 and cells[0]:
                entries.append(("row", f"{cells[0]}: {cells[1]}"))
            continue
        m = re.match(r"^(?:[-*]|\d+[.)])\s+(.*)$", line)
        if m:
            flush()
            current_kind, current_text = "bullet", m.group(1)
        elif current_kind == "bullet":
            # Wrapped continuation of the previous bullet.
            current_text = (current_text + " " + line).strip()
        elif len(entries) < 30 and not line.startswith("#"):
            entries.append(("plain", line))
    flush()

    candidates: List[str] = []
    plain: List[str] = []
    for kind, text in entries:
        text = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", text)
        text = re.sub(r"[*`]", "", text)
        text = re.sub(r"\s+", " ", text).strip()
        if not text or set(text) <= set("|-: ") or text.lower() in (
            "bereich", "technologien", "area", "technologies"
        ):
            continue
        (candidates if kind in ("bullet", "row") else plain).append(text)

    picked: List[str] = []
    total = 0
    for text in (candidates or plain):
        if len(text) > 200:
            text = text[:197].rstrip() + "…"
        if text in picked:
            continue
        if total + len(text) > max_chars or len(picked) >= max_points:
            break
        picked.append(text)
        total += len(text)
    return picked


def build_local_answer(
    project_root: Path,
    question: str,
    knowledge: str,
    environment: str,
    language: str = DEFAULT_LANGUAGE,
) -> Dict[str, Any]:
    """Erstellt eine Antwort aus lokalen Quellen, wenn FreeLLM nicht erreichbar ist.

    Kein LLM-Aufruf, keine Schreibzugriffe. Die Antwort ist eine kompakte
    Zusammenfassung aus docs/PROJECT_KNOWLEDGE.md und dem Live-Umgebungsstatus.
    """
    topics = _match_topics(question)
    points = _compact_knowledge_points(knowledge, topics)

    answer_parts: List[str] = []
    answer_parts.append(t("sommelier.fallback.header", language))
    answer_parts.append(t("sommelier.fallback.body", language))
    answer_parts.append("")

    answer_parts.append(t("sommelier.fallback.summary_header", language))
    answer_parts.append(_offline_overview(language))
    answer_parts.append("")

    if points:
        answer_parts.append(t("sommelier.fallback.topics_header", language))
        answer_parts.extend(f"- {p}" for p in points)
        answer_parts.append("")

    answer_parts.append(t("sommelier.fallback.boundary_note", language))
    answer_parts.append("")

    answer_parts.append(t("sommelier.fallback.env_header", language))
    answer_parts.append(environment)
    answer_parts.append("")

    answer_parts.append(t("sommelier.fallback.hint", language))

    return {
        "success": True,
        "answer": "\n".join(answer_parts),
        "action": None,
        "error": None,
        "model": "local-fallback",
        "usage": None,
        "offline": True,
    }


def run_sommelier_chat(
    project_root: Path,
    question: str,
    history: Optional[Iterable[Dict[str, Any]]] = None,
    timeout: int = 45,
    language: str = DEFAULT_LANGUAGE,
) -> Dict[str, Any]:
    """Answer a dashboard question via FreeLLM, with local knowledge fallback.

    Der Timeout von 45 s entspricht dem Advisor-Default und lässt der
    FreeLLM-Fallback-Kette Zeit, bevor der lokale Wissens-Fallback einsetzt.

    Wenn FreeLLM nicht erreichbar ist oder einen Fehler liefert, wird die Antwort
    aus dem lokalen Projektwissen (`docs/PROJECT_KNOWLEDGE.md`) und dem
    read-only Live-Umgebungsstatus zusammengestellt. Es erfolgt nie ein
    Schreibzugriff und keine automatische Freigabe/Ausführung.

    `language` steuert die Antwortsprache ("de" Default, "en" Englisch).
    """
    language = normalize_language(language)
    project_root = Path(project_root)
    record: Dict[str, Any] = {
        "timestamp": datetime.now().isoformat(),
        "question": question,
        "success": False,
        "answer": "",
        "action": None,
        "error": None,
        "model": None,
        "usage": None,
        "offline": False,
    }
    try:
        knowledge = load_project_knowledge(project_root, language=language)
        environment = build_environment_summary(project_root, language=language)
        system_prompt, user_prompt = build_sommelier_prompts(
            project_root, question, history=history, language=language
        )
        result = ask_free_llm(
            system_prompt,
            user_prompt,
            timeout=timeout,
            max_tokens=1600,
            agent="sommelier",
        )
        if result.get("success"):
            raw = result.get("content") or ""
            cleaned, action = parse_action(raw)
            store = load_approvals(project_root / "data" / "swarm_approvals.json")
            record["success"] = True
            record["answer"] = cleaned or raw.strip()
            record["action"] = validate_action(action, store)
            record["model"] = result.get("model")
            record["usage"] = result.get("usage")
        else:
            # FreeLLM Fehler -> lokaler Fallback
            record["error"] = result.get("error") or "Unbekannter FreeLLM-Fehler"
            fallback = build_local_answer(
                project_root, question, knowledge, environment, language=language
            )
            record["success"] = True
            record["answer"] = fallback["answer"]
            record["action"] = None
            record["model"] = fallback["model"]
            record["usage"] = fallback["usage"]
            record["offline"] = True
    except Exception as error:
        record["error"] = f"{type(error).__name__}: {error}"
        try:
            knowledge = load_project_knowledge(project_root, language=language)
            environment = build_environment_summary(project_root, language=language)
            fallback = build_local_answer(
                project_root, question, knowledge, environment, language=language
            )
            record["success"] = True
            record["answer"] = fallback["answer"]
            record["action"] = None
            record["model"] = fallback["model"]
            record["offline"] = True
        except Exception:
            record["answer"] = t("sommelier.fallback.error", language)
    _append_chat_log(project_root, record)
    return record


def _append_chat_log(project_root: Path, record: Dict[str, Any]) -> None:
    try:
        log_dir = Path(project_root) / "logs" / "swarm"
        log_dir.mkdir(parents=True, exist_ok=True)
        with open(log_dir / "sommelier_chat.jsonl", "a", encoding="utf-8") as handle:
            handle.write(
                json.dumps(record, ensure_ascii=False, default=str) + "\n"
            )
    except Exception:
        pass

