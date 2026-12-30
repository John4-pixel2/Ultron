#!/usr/bin/env python3
"""FounderOS-inspirierte v2-Konsole (Streamlit, read-only + Budget setzen).

Start:
    venv_ai_core/bin/streamlit run scripts/v2_app.py \
        --server.address 127.0.0.1 --server.port 8505

Zeigt Home, Freigaben, Skills, Nutzung, Verbindungen und Projektwissen aus
lokalen Daten. Freigaben werden hier nur gelesen, nie entschieden; Secrets
werden nie angezeigt.
"""

from __future__ import annotations

import sys
from pathlib import Path

import streamlit as st

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from swarm.v2.connections import CONNECTIONS  # noqa: E402
from swarm.v2.home import build_home_overview  # noqa: E402
from swarm.v2.skills import discover_skills  # noqa: E402
from swarm.v2.usage import UsageLedger  # noqa: E402
from swarm.v3.integrations import build_agents_overview  # noqa: E402

TEXTS = {
    "de": {
        "title": "🍷 Project OS v2",
        "subtitle": "Ruhiger Überblick: was wartet, was läuft, was kostet, was fehlt.",
        "nav": "Navigation",
        "lang": "Sprache",
        "refresh": "Daten neu laden",
        "nav_home": "Home",
        "nav_approvals": "Freigaben",
        "nav_skills": "Skills",
        "nav_usage": "Nutzung",
        "nav_connections": "Verbindungen",
        "nav_agents": "Agenten & Dialog",
        "nav_brain": "Projektwissen",
        "agents_hint": "Read-only: Dienste, Agenten, letzte Mentor-/Ultron-Dialoge und QnA-Evals.",
        "dialog": "Letzte Dialoge",
        "no_dialog": "Keine Dialogeinträge gefunden.",
        "evals": "QnA-Evals",
        "evals_none": "Keine Eval-Ergebnisse vorhanden.",
        "score": "Score",
        "passed_cases": "Bestanden",
        "eval_when": "Zeitpunkt",
        "source": "Quelle",
        "question": "Frage",
        "offline_fallback": "Offline-Fallback",
        "llm_answer": "LLM-Antwort",
        "not_checked": "nicht geprüft",
        "time": "Zeit",
        "pending": "Offene Freigaben",
        "last_run": "Letzter Swarm-Lauf",
        "usage_cost": "Kosten (30 Tage)",
        "connections_live": "Live-Verbindungen",
        "skills_count": "Skills",
        "waiting": "Wartet auf dich",
        "no_waiting": "Keine offenen Freigaben.",
        "checklist": "Checkliste",
        "connections": "Verbindungen",
        "agents": "Agenten",
        "no_agents": "Keine Agenten registriert.",
        "approvals_title": "Freigaben (nur Lesen)",
        "approvals_hint": "Entscheidungen laufen über das bestehende Dashboard (Port 8501) bzw. das HUD-Confirm-Gate.",
        "status": "Status",
        "title_col": "Titel",
        "pattern": "Muster",
        "created": "Erstellt",
        "effort": "Aufwand (h)",
        "skills_title": "Skill-Registry",
        "skills_hint": "Gelesen aus .agents/skills und paperclip/skills (versionierte SKILL.md).",
        "no_skills": "Keine SKILL.md gefunden.",
        "version": "Version",
        "author": "Autor",
        "path": "Pfad",
        "description": "Beschreibung",
        "usage_title": "Nutzung & Budget",
        "budget": "Monatsbudget (USD)",
        "budget_save": "Budget speichern",
        "budget_clear": "Budget löschen",
        "budget_not_set": "Kein Budget gesetzt",
        "budget_ok": "im Budget",
        "budget_warn": "nahe Limit (≥ 80 %)",
        "budget_exceeded": "Limit überschritten",
        "budget_status": "Budgetstatus",
        "calls": "Aufrufe",
        "tokens": "Tokens",
        "cost": "Kosten (USD)",
        "by_model": "Nach Modell",
        "by_agent": "Nach Agent",
        "recent": "Letzte Einträge",
        "no_usage": "Noch keine Nutzungsdaten erfasst.",
        "connections_title": "Verbindungen",
        "connections_hint": "Nur echte Proben gelten als live. Key-Namen werden gezeigt, nie Werte.",
        "service": "Dienst",
        "kind": "Art",
        "keys": "Erwartete Keys",
        "setup": "Setup",
        "connections_needed": "Einrichtung nötig",
        "brain_title": "Projektwissen",
        "brain_missing": "docs/PROJECT_KNOWLEDGE.md nicht gefunden.",
        "live": "live",
        "key_saved": "Key gespeichert",
        "offline": "nicht erreichbar",
        "error": "Fehler",
        "not_set_up": "nicht eingerichtet",
    },
    "en": {
        "title": "🍷 Project OS v2",
        "subtitle": "Calm overview: what waits, what ran, what costs, what is missing.",
        "nav": "Navigation",
        "lang": "Language",
        "refresh": "Reload data",
        "nav_home": "Home",
        "nav_approvals": "Approvals",
        "nav_skills": "Skills",
        "nav_usage": "Usage",
        "nav_connections": "Connections",
        "nav_agents": "Agents & chat",
        "nav_brain": "Project knowledge",
        "agents_hint": "Read-only: services, agents, recent mentor/Ultron dialogs and QnA evals.",
        "dialog": "Recent dialogs",
        "no_dialog": "No dialog entries found.",
        "evals": "QnA evals",
        "evals_none": "No eval results available.",
        "score": "Score",
        "passed_cases": "Passed",
        "eval_when": "Timestamp",
        "source": "Source",
        "question": "Question",
        "offline_fallback": "offline fallback",
        "llm_answer": "LLM answer",
        "not_checked": "not checked",
        "time": "Time",
        "pending": "Open approvals",
        "last_run": "Last swarm run",
        "usage_cost": "Cost (30 days)",
        "connections_live": "Live connections",
        "skills_count": "Skills",
        "waiting": "Waiting on you",
        "no_waiting": "No open approvals.",
        "checklist": "Checklist",
        "connections": "Connections",
        "agents": "Agents",
        "no_agents": "No agents registered.",
        "approvals_title": "Approvals (read-only)",
        "approvals_hint": "Decisions happen in the existing dashboard (port 8501) or the HUD confirm gate.",
        "status": "Status",
        "title_col": "Title",
        "pattern": "Pattern",
        "created": "Created",
        "effort": "Effort (h)",
        "skills_title": "Skill registry",
        "skills_hint": "Read from .agents/skills and paperclip/skills (versioned SKILL.md).",
        "no_skills": "No SKILL.md found.",
        "version": "Version",
        "author": "Author",
        "path": "Path",
        "description": "Description",
        "usage_title": "Usage & budget",
        "budget": "Monthly budget (USD)",
        "budget_save": "Save budget",
        "budget_clear": "Clear budget",
        "budget_not_set": "No budget set",
        "budget_ok": "within budget",
        "budget_warn": "near limit (≥ 80 %)",
        "budget_exceeded": "limit exceeded",
        "budget_status": "Budget status",
        "calls": "Calls",
        "tokens": "Tokens",
        "cost": "Cost (USD)",
        "by_model": "By model",
        "by_agent": "By agent",
        "recent": "Recent entries",
        "no_usage": "No usage recorded yet.",
        "connections_title": "Connections",
        "connections_hint": "Only real probes count as live. Key names are shown, never values.",
        "service": "Service",
        "kind": "Kind",
        "keys": "Expected keys",
        "setup": "Setup",
        "connections_needed": "Setup needed",
        "brain_title": "Project knowledge",
        "brain_missing": "docs/PROJECT_KNOWLEDGE.md not found.",
        "live": "live",
        "key_saved": "key saved",
        "offline": "unreachable",
        "error": "error",
        "not_set_up": "not set up",
    },
}

st.set_page_config(page_title="Project OS v2", page_icon="🍷", layout="wide")
st.markdown(
    """
    <style>
    .stApp { background: radial-gradient(circle at top left, #1b1035 0%, #0b1020 45%, #070a12 100%); color: #f4f1ff; }
    .v2-hero { padding: 1.2rem 1.5rem; border-radius: 18px;
        background: linear-gradient(135deg, rgba(124,58,237,.35), rgba(6,182,212,.18));
        border: 1px solid rgba(167,139,250,.35); margin-bottom: 1rem; }
    .v2-hero h1 { margin: 0; font-size: 1.8rem; }
    .v2-hero p { margin: .3rem 0 0 0; color: #c4b5fd; }
    div[data-testid="stMetric"] { background: rgba(255,255,255,.045);
        border: 1px solid rgba(255,255,255,.10); border-radius: 14px; padding: .7rem 1rem; }
    </style>
    """,
    unsafe_allow_html=True,
)

if "v2_lang" not in st.session_state:
    st.session_state["v2_lang"] = "de"
with st.sidebar:
    st.session_state["v2_lang"] = st.segmented_control(
        "Sprache / Language",
        options=["de", "en"],
        format_func=lambda code: "Deutsch" if code == "de" else "English",
        selection_mode="single",
        required=True,
        key="v2_lang_select",
    ) or st.session_state["v2_lang"]
    lang = st.session_state["v2_lang"]
    T = TEXTS[lang]

    page_labels = {
        "home": T["nav_home"],
        "approvals": T["nav_approvals"],
        "skills": T["nav_skills"],
        "usage": T["nav_usage"],
        "connections": T["nav_connections"],
        "agents": T["nav_agents"],
        "brain": T["nav_brain"],
    }
    page = st.radio(T["nav"], list(page_labels.keys()), format_func=lambda key: page_labels[key])
    if st.button(T["refresh"], width="stretch"):
        st.rerun()

st.markdown(
    f"<div class='v2-hero'><h1>{T['title']}</h1><p>{T['subtitle']}</p></div>",
    unsafe_allow_html=True,
)

STATUS_LABEL_KEYS = {
    "live": "live",
    "key_saved": "key_saved",
    "offline": "offline",
    "error": "error",
    "not_set_up": "not_set_up",
    "not_checked": "not_checked",
}


def _status_label(status: str) -> str:
    return T.get(STATUS_LABEL_KEYS.get(status, ""), status)


def _connections_table(items):
    rows = [
        {
            T["service"]: item["label"],
            T["status"]: _status_label(item["status"]),
            T["kind"]: item["kind"],
            T["keys"]: ", ".join(item.get("env_keys") or []) or "–",
            T["setup"]: item.get("setup_hint") or "",
        }
        for item in items
    ]
    st.dataframe(rows, width="stretch", hide_index=True)


# ---------------------------------------------------------------------------
# Home
# ---------------------------------------------------------------------------
if page == "home":
    overview = build_home_overview(PROJECT_ROOT)
    approvals = overview["approvals"]
    last_run = overview["last_run"]
    usage = overview["usage"]
    conn_counts = overview["connections"]["counts"]

    m1, m2, m3, m4, m5 = st.columns(5)
    m1.metric(T["pending"], approvals["pending_count"])
    m2.metric(T["last_run"], last_run["status"] or "–")
    m3.metric(T["usage_cost"], f"${usage['cost_usd']:.4f}")
    m4.metric(T["connections_live"], conn_counts.get("live", 0))
    m5.metric(T["skills_count"], overview["skills"]["summary"]["count"])

    col_wait, col_check = st.columns([1.2, 1])
    with col_wait:
        st.markdown(f"### {T['waiting']}")
        if approvals["waiting"]:
            for item in approvals["waiting"][:10]:
                st.markdown(f"- **{item['title']}** · {item['created_at'][:16]}")
        else:
            st.info(T["no_waiting"])
    with col_check:
        st.markdown(f"### {T['checklist']}")
        for item in overview["checklist"]:
            mark = "✅" if item["done"] else "⬜"
            st.markdown(f"{mark} {item['label']}")

    st.markdown(f"### {T['connections']}")
    _connections_table(overview["connections"]["items"])

    st.markdown(f"### {T['agents']}")
    if overview["agents"]["agents"]:
        st.dataframe(
            [
                {
                    "Name": a["name"],
                    "Status": a["status"],
                    "Capabilities": ", ".join(a["capabilities"]),
                }
                for a in overview["agents"]["agents"]
            ],
            width="stretch",
            hide_index=True,
        )
    else:
        st.caption(T["no_agents"])

    st.caption(f"{T['last_run']}: {last_run['started_at'] or '–'} · "
               f"Opportunities {last_run['opportunities_found']} · "
               f"Verbesserungen {last_run['improvements_made']}")

# ---------------------------------------------------------------------------
# Approvals (read-only)
# ---------------------------------------------------------------------------
elif page == "approvals":
    overview = build_home_overview(PROJECT_ROOT, include_probes=False)
    approvals = overview["approvals"]
    st.markdown(f"### {T['approvals_title']}")
    st.caption(T["approvals_hint"])
    if approvals["waiting"]:
        st.dataframe(
            [
                {
                    T["title_col"]: item["title"],
                    T["pattern"]: item["pattern_type"],
                    T["created"]: item["created_at"],
                    T["effort"]: item["effort_hours"],
                }
                for item in approvals["waiting"]
            ],
            width="stretch",
            hide_index=True,
        )
    else:
        st.info(T["no_waiting"])
    if approvals["counts"]:
        st.markdown("**" + T["status"] + "**")
        st.json(approvals["counts"])

# ---------------------------------------------------------------------------
# Skills
# ---------------------------------------------------------------------------
elif page == "skills":
    skills = discover_skills(PROJECT_ROOT)
    st.markdown(f"### {T['skills_title']}")
    st.caption(T["skills_hint"])
    if not skills:
        st.info(T["no_skills"])
    else:
        st.dataframe(
            [
                {
                    "Name": s["name"],
                    T["version"]: s["version"],
                    T["author"]: s["author"],
                    T["path"]: s["path"],
                }
                for s in skills
            ],
            width="stretch",
            hide_index=True,
        )
        for s in skills:
            with st.expander(s["name"]):
                if s["description"]:
                    st.write(s["description"])
                st.caption(f"{s['path']} · {s['size_bytes']} B")

# ---------------------------------------------------------------------------
# Usage
# ---------------------------------------------------------------------------
elif page == "usage":
    ledger = UsageLedger(PROJECT_ROOT)
    usage = ledger.summary(days=30)
    budget = usage["budget"]
    st.markdown(f"### {T['usage_title']}")

    c1, c2, c3, c4 = st.columns(4)
    c1.metric(T["calls"], usage["calls"])
    c2.metric(T["tokens"], usage["tokens_total"])
    c3.metric(T["cost"], f"${usage['cost_usd']:.4f}")
    status_text = T.get(f"budget_{budget['status']}", budget["status"])
    c4.metric(T["budget_status"], status_text)

    with st.form("v2_budget_form"):
        current = budget["monthly_limit_usd"]
        value = st.number_input(
            T["budget"],
            min_value=0.0,
            value=float(current) if current is not None else 0.0,
            step=1.0,
            format="%.2f",
        )
        save_col, clear_col = st.columns(2)
        save = save_col.form_submit_button(T["budget_save"], width="stretch")
        clear = clear_col.form_submit_button(T["budget_clear"], width="stretch")
    if save:
        if value > 0:
            ledger.set_budget(value)
            st.success(f"{T['budget']}: ${value:.2f}")
        else:
            st.warning(T["budget_not_set"])
    if clear:
        ledger.set_budget(None)
        st.info(T["budget_not_set"])

    if usage["calls"] == 0:
        st.caption(T["no_usage"])
    else:
        left, right = st.columns(2)
        with left:
            st.markdown(f"**{T['by_model']}**")
            st.dataframe(
                [{"Modell": key, "Calls": val["calls"], "Tokens": val["tokens_in"] + val["tokens_out"],
                  "USD": val["cost_usd"]} for key, val in usage["by_model"].items()],
                width="stretch",
                hide_index=True,
            )
        with right:
            st.markdown(f"**{T['by_agent']}**")
            st.dataframe(
                [{"Agent": key, "Calls": val["calls"], "Tokens": val["tokens"], "USD": val["cost_usd"]}
                 for key, val in usage["by_agent"].items()],
                width="stretch",
                hide_index=True,
            )
        st.markdown(f"**{T['recent']}**")
        st.dataframe(usage["recent"], width="stretch", hide_index=True)

# ---------------------------------------------------------------------------
# Connections
# ---------------------------------------------------------------------------
elif page == "connections":
    overview = build_home_overview(PROJECT_ROOT)
    st.markdown(f"### {T['connections_title']}")
    st.caption(T["connections_hint"])

    current = {c.id: c for c in CONNECTIONS}
    rows = []
    for item in overview["connections"]["items"]:
        spec = current.get(item["id"])
        rows.append(
            {
                T["service"]: item["label"],
                T["status"]: _status_label(item["status"]),
                T["kind"]: item["kind"],
                T["keys"]: ", ".join(item.get("env_keys") or []) or "–",
                "URL": (spec.probe_url if spec and spec.probe_url else "–"),
                T["setup"]: item.get("setup_hint") or "",
            }
        )
    if rows:
        st.dataframe(rows, width="stretch", hide_index=True)
    needed = overview["connections"]["needs_setup"]
    if needed:
        st.markdown(f"**{T['connections_needed']}**")
        for item in needed:
            st.markdown(f"- **{item['label']}** ({_status_label(item['status'])}): {item['setup_hint']}")
    else:
        st.success("Alles live oder eingerichtet.")

# ---------------------------------------------------------------------------
# Agents & Dialog (v3 bridge)
# ---------------------------------------------------------------------------
elif page == "agents":
    overview = build_agents_overview(PROJECT_ROOT)
    st.markdown(f"### {T['nav_agents']}")
    st.caption(T["agents_hint"])

    st.markdown(f"**{T['connections']}**")
    st.dataframe(
        [
            {
                T["service"]: item["label"],
                T["status"]: _status_label(item["status"]),
                "URL": item.get("probe_url") or "–",
            }
            for item in overview["services"]
        ],
        width="stretch",
        hide_index=True,
    )

    st.markdown(f"**{T['agents']}**")
    if overview["agents"]["agents"]:
        st.dataframe(
            [
                {
                    "Name": a["name"],
                    "Status": a["status"],
                    "Capabilities": ", ".join(a["capabilities"]),
                }
                for a in overview["agents"]["agents"]
            ],
            width="stretch",
            hide_index=True,
        )
    else:
        st.caption(T["no_agents"])

    st.markdown(f"**{T['evals']}**")
    eval_rows = []
    for key, label in (("prompt", "Prompt-only"), ("live", "Live")):
        item = overview["evals"].get(key)
        if item:
            eval_rows.append(
                {
                    "Modus": label,
                    T["score"]: f"{item.get('score_pct')} %",
                    T["passed_cases"]: f"{item.get('passed_cases')}/{item.get('total_cases')}",
                    T["eval_when"]: item.get("timestamp") or "–",
                }
            )
    if eval_rows:
        st.dataframe(eval_rows, width="stretch", hide_index=True)
    else:
        st.caption(T["evals_none"])

    st.markdown(f"**{T['dialog']}**")
    if overview["dialogs"]:
        st.dataframe(
            [
                {
                    T["time"]: item["timestamp"][:19],
                    T["source"]: item["source"],
                    T["question"]: item["question"],
                    T["status"]: T["offline_fallback"] if item["offline"] else T["llm_answer"],
                }
                for item in overview["dialogs"]
            ],
            width="stretch",
            hide_index=True,
        )
    else:
        st.caption(T["no_dialog"])

# ---------------------------------------------------------------------------
# Brain / project knowledge
# ---------------------------------------------------------------------------
elif page == "brain":
    st.markdown(f"### {T['brain_title']}")
    knowledge_path = PROJECT_ROOT / "docs" / "PROJECT_KNOWLEDGE.md"
    if knowledge_path.exists():
        st.caption(str(knowledge_path.relative_to(PROJECT_ROOT)))
        st.markdown(knowledge_path.read_text(encoding="utf-8", errors="replace"))
    else:
        st.info(T["brain_missing"])
