"""Internationalization (DE/EN) für Swarm Control Center, Sommelier und Advisor.

Statische UI-Texte und feste Prompt-Sprachen werden zentral hier gepflegt.
Das Modul liest und schreibt nichts; alle Texte sind hardcoded (keine Secrets,
keine API-Keys).

Verwendung:
    from swarm.i18n import LANGUAGES, DEFAULT_LANGUAGE, normalize_language, t
    label = t("sommelier.welcome_title", lang, icon="🍷")
"""

from __future__ import annotations

from typing import Dict, Optional

LANGUAGES: Dict[str, str] = {
    "de": "Deutsch",
    "en": "English",
}

DEFAULT_LANGUAGE = "de"

# Support für gängige Aliasse / Browser-Locales (de-DE -> de, en-US -> en).
_LOCALE_ALIASES: Dict[str, str] = {
    "de": "de",
    "de-de": "de",
    "de_de": "de",
    "german": "de",
    "deutsch": "de",
    "en": "en",
    "en-us": "en",
    "en_US": "en",
    "english": "en",
}


def normalize_language(value: Optional[str]) -> str:
    """Wandelt einen Sprachwert auf einen unterstützten Schlüssel ab.

    Unbekannte/None Werte fallen auf DEFAULT_LANGUAGE zurück.
    """
    if not value:
        return DEFAULT_LANGUAGE
    key = str(value).strip().lower().replace("_", "-")
    return _LOCALE_ALIASES.get(key, DEFAULT_LANGUAGE)


def t(key: str, lang: str = DEFAULT_LANGUAGE, **fmt: str) -> str:
    """Übersetzt einen Text-Key für die gewählte Sprache.

    Falls der Key oder die Sprache fehlt, wird der Key selbst zurückgegeben
    (never crash on missing translation). {placeholders} werden per str.format
    ersetzt.
    """
    lang = normalize_language(lang)
    entry = TEXTS.get(lang, {}).get(key)
    if entry is None:
        # Fallback auf Default-Sprache, dann auf den Key selbst.
        entry = TEXTS.get(DEFAULT_LANGUAGE, {}).get(key, key)
    try:
        return entry.format(**fmt)
    except Exception:
        return entry


# ---------------------------------------------------------------------------
# Text-Dictionary: jede Sprache ist ein flaches Mapping key -> Text.
# Platzhalter {name} werden durch t(..., name=...) ersetzt.
# ---------------------------------------------------------------------------

TEXTS: Dict[str, Dict[str, str]] = {
    "de": {
        # --- Sidebar / Steuerung ---
        "sidebar.control_title": "🎛️ Steuerung",
        "sidebar.freellm_online_chat": "FreeLLM online (Chat ✅)",
        "sidebar.freellm_ping_chat": "FreeLLM ping ✅ / Chat ⚠️",
        "sidebar.freellm_offline": "FreeLLM offline ❌",
        "sidebar.swarm_state": "Swarm: {state}",
        "sidebar.freellm_service": "FreeLLM-Dienst: {state}",
        "sidebar.swarm_interval": "Swarm-Intervall: {interval} s",
        "sidebar.last_exit": "Letzter Exit: {exit}",
        "sidebar.reload_data": "🔄 Daten neu laden",
        "sidebar.approvals_hint": (
            "Freigaben werden in `data/swarm_approvals.json` gespeichert. "
            "Freigegebene Vorschläge führt der nächste Swarm-Lauf aus."
        ),
        "sidebar.language": "Sprache / Language",
        # --- Header ---
        "header.title": "🍷 Master Sommelier — Swarm Control Center",
        "header.subtitle": "24/7 Self-Improving Swarm · FreeLLM · Human-in-the-Loop Freigaben",
        # --- Metriken ---
        "metric.freellm": "FreeLLM",
        "metric.freellm_online": "🟢 online",
        "metric.freellm_ping_only": "🟡 ping nur",
        "metric.freellm_offline": "🔴 offline",
        "metric.last_run": "Letzter Lauf",
        "metric.no_run": "kein Lauf",
        "metric.opportunities": "Chancen",
        "metric.implemented": "Umgesetzt",
        "metric.open_approvals": "Offene Freigaben",
        "metric.approved": "{n} freigegeben",
        # --- Übersicht: letzter Lauf ---
        "overview.last_run_title": "🤖 Letzter Swarm-Lauf",
        "overview.status": "Status",
        "overview.duration": "Dauer",
        "overview.started": "Gestartet",
        "overview.next_run": "Nächster Lauf (geplant)",
        "overview.improvements": "Verbesserungen",
        "overview.open_approvals": "Freigaben offen",
        "overview.advisory_title": "💡 FreeLLM-Advisory",
        "overview.advisory_none": "Kein Advisory vorhanden: {reason}",
        "overview.provider_tokens": "Provider: {provider} · Tokens: {tokens}",
        # --- Übersicht: Aktionen ---
        "overview.actions_title": "⚡ Aktionen",
        "overview.dryrun_desc": "Dry-Run — beobachten, analysieren, nichts anwenden.",
        "overview.dryrun_button": "🔍 Dry-Run starten",
        "overview.dryrun_spinner": "Swarm dry-run läuft…",
        "overview.dryrun_done": "Fertig (Exit {code})",
        "overview.dryrun_output": "Output anzeigen",
        "overview.live_desc": "Live-Lauf — max. 1 Improvement, Freigaben werden berücksichtigt.",
        "overview.live_button": "🚀 1 Improvement ausführen",
        "overview.live_spinner": "Swarm-Zyklus läuft…",
        "overview.live_done": "Fertig (Exit {code})",
        "overview.live_output": "Output anzeigen",
        "overview.launchd_hint": (
            "Der stündliche launchd-Lauf bleibt unabhängig davon aktiv. "
            "Parallele Läufe verhindert das Lockfile."
        ),
        # --- Übersicht: Top-Chancen ---
        "overview.opportunities_title": "🎯 Top-Chancen",
        "overview.no_opportunities": "Keine Chancen im letzten Lauf gespeichert.",
        # --- Übersicht: LLM-Kapazität ---
        "overview.capacity_title": "🧠 LLM-Kapazität & Modell-Routing",
        "overview.capacity_caption": (
            "Welche Modelle und Provider sind verfügbar, und welche werden von welchen "
            "Agenten genutzt? Alle Daten sind read-only; keine API-Keys werden angezeigt."
        ),
        "overview.providers_title": "🔌 FreeLLM-Provider (registriert)",
        "overview.provider_count": "{n} Provider im Quellcode registriert.",
        "overview.no_providers": "Keine Provider-Daten aus dem Quellcode lesbar.",
        "overview.models_title": "📦 Modelle im FreeLLM-Katalog",
        "overview.model_platform": "{platform} — {count} Modell(e), {enabled} aktiviert",
        "overview.models_auth": (
            "FreeLLM ist erreichbar, aber der Modellkatalog benötigt Authentifizierung "
            "(/api/models mit requireAuth). Nicht öffentlich einsehbar."
        ),
        "overview.models_offline": "FreeLLM nicht erreichbar — Katalogdaten nicht verfügbar.",
        "overview.agent_mapping_title": "🤖 Agent → Modell-Mapping",
        "overview.agent_mapping_caption": (
            "{n} Agenten mit Mapping. Quelle: `config/agent_model_mapping.json` (nicht verändert)."
        ),
        "overview.no_mapping": "Kein Agent-Modell-Mapping gefunden.",
        "overview.specialties_title": "#### ℹ️ Bekannte Besonderheiten",
        # --- Freigaben ---
        "approvals.title": "📋 Freigabe-Queue",
        "approvals.caption": (
            "Vorschläge mit `PROTOTYPE` oder erhöhtem Risiko landen hier. "
            "„Freigeben“ markiert sie für den nächsten Lauf; "
            "„Freigeben & ausführen“ startet den lokalen Swarm sofort (RLS-Migrationen\n"
            "werden dabei nur als SQL-Datei im Repo erzeugt, nie automatisch auf\n"
            "Supabase angewendet)."
        ),
        "approvals.no_pending": "Keine offenen Freigaben. 🎉",
        "approvals.id": "ID: `{id}` · erstellt: {created_at}",
        "approvals.pattern": "Muster: {pattern}",
        "approvals.expander": " Beschreibung & geplante Änderungen",
        "approvals.description_missing": "",
        "approvals.changes_title": "**Geplante Dateiänderungen:**",
        "approvals.col_file": "Datei",
        "approvals.col_action": "Aktion",
        "approvals.col_description": "Beschreibung",
        "approvals.tests": "**Tests:** {tests}",
        "approvals.rollback": "**Rollback:** {rollback}",
        "approvals.feedback": "Feedback (optional)",
        "approvals.approve": "✅ Freigeben",
        "approvals.approve_run": "🚀 Freigeben & ausführen",
        "approvals.reject": "❌ Ablehnen",
        "approvals.executing_spinner": "Freigegebener Vorschlag wird ausgeführt…",
        "approvals.executed": "Ausgeführt (Exit {code})",
        "approvals.decision_history": "Entscheidungshistorie ({n})",
        "approvals.col_title": "Titel",
        "approvals.col_status": "Status",
        "approvals.col_decided_by": "Entschieden von",
        "approvals.col_decided_at": "Entschieden am",
        "approvals.col_feedback": "Feedback",
        "approvals.col_executed_at": "Ausgeführt am",
        "approvals.no_open": "Keine offenen Vorschläge. Aktiviere „Auch entschiedene Vorschläge anzeigen“, um abgelehnte/ausgeführte Vorschläge zu sehen.",
        "approvals.no_queue": "Noch keine Vorschläge in der Queue. Sobald der Swarm einen `PROTOTYPE`-/Risk-Vorschlag erzeugt, erscheint er hier.",
        # --- Advisor ---
        "advisor.title": "🧠 FreeLLM-Advisor",
        "advisor.caption": (
            "Der Advisor liest Vorschlag, Zielcode und relevante Projektdateien "
            "(z. B. `RLS_AUDIT.md`), bewertet den Vorschlag, schlägt Alternativen vor "
            "oder erzeugt eine Vorschau. "
            "Er ist **read-only**: nichts wird automatisch geschrieben oder freigegeben."
        ),
        "advisor.unreachable": (
            "FreeLLM ist aktuell nicht erreichbar. Anfragen schlagen fehl, "
            "bis der Dienst unter `127.0.0.1:3001` wieder antwortet."
        ),
        "advisor.show_decided": "Auch entschiedene Vorschläge anzeigen",
        "advisor.no_open_decided": "Keine offenen Vorschläge.",
        "advisor.no_queue": "Noch keine Vorschläge in der Queue. Sobald der Swarm einen `PROTOTYPE`-/Risk-Vorschlag erzeugt, erscheint er hier.",
        "advisor.change_preview_title": "📄 Datei-Vorschau — was würde mit dem Vorschlag passieren?",
        "advisor.no_changes": "Keine Dateiänderungen hinterlegt.",
        "advisor.current_project": "Aktuell im Projekt",
        "advisor.file_exists_not": "Datei existiert nicht.",
        "advisor.proposed_by": "Vom Swarm vorgeschlagen",
        "advisor.no_code": "(kein Code)",
        "advisor.action_choose": "#### Aktion wählen",
        "advisor.evaluate": "🔍 Bewerten",
        "advisor.alternatives": "💡 Alternativen",
        "advisor.preview": "🖼️ Vorschau erzeugen",
        "advisor.custom_question": "Eigene Frage an den Advisor (optional)",
        "advisor.custom_placeholder": "z. B. Reicht dieser Vorschlag, um das RLS-Problem zu lösen?",
        "advisor.send": "💬 Frage senden",
        "advisor.enter_question": "Bitte zuerst eine Frage eingeben.",
        "advisor.analyzing_spinner": "FreeLLM-Advisor analysiert …",
        "advisor.response_title": "#### 🧠 Advisor-Antwort",
        "advisor.meta": "Modus: {mode} · Zeit: {timestamp} · Modell: {model} · Tokens: {tokens}",
        "advisor.readonly_hint": "Nur Beratung/Vorschau — es wurde nichts im Projekt geändert.",
        "advisor.error": "Advisor-Anfrage fehlgeschlagen: {error}",
        "advisor.context_title": "🔎 Kontext, den der Advisor sieht",
        "advisor.context_chars": "{n} Zeichen (gekürzt auf max. 9000)",
        "advisor.context_load_error": "Kontext konnte nicht geladen werden: {error}",
        "advisor.history_title": "🕘 Advisor-Verlauf ({n})",
        "advisor.history_no_logs": "",
        "advisor.col_time": "Zeit",
        "advisor.col_proposal": "Vorschlag",
        "advisor.col_mode": "Modus",
        "advisor.col_ok": "OK",
        "advisor.col_answer": "Antwort",
        # --- Sommelier ---
        "sommelier.title": "🍷 Master Sommelier — dein Guide durch das Control Center",
        "sommelier.caption": (
            "Ich empfange dich wie ein guter Sommelier: erst zuhören, dann klar "
            "erklären, dann den passenden nächsten Schritt empfehlen. Ich lese nur "
            "mit — freigeben, ablehnen oder ausführen klickst du selbst."
        ),
        "sommelier.welcome_title": "#### 🍷 Herzlich willkommen! Ich bin dein Master Sommelier.",
        "sommelier.welcome_body": (
            "Frag mich, was ein Bereich bedeutet, wo du etwas findest, worauf "
            "du klicken musst oder welcher Schritt gerade sinnvoll ist. Als "
            "Mentor erkläre ich dir auch Techstack, Architektur, Projekte, "
            "Integrationen und Dashboards — mit Quellenpfaden und ehrlicher "
            "Trennung zwischen „vorhanden“ und „läuft gerade“. Wie ein "
            "Sommelier begründe ich meine Empfehlung kurz und ohne Druck."
        ),
        "sommelier.step1": "**1. 🎯 Ziel sagen**\n\nFrag frei oder klick eine Schnellfrage. Ich erkläre, wo du gerade bist und was der nächste sinnvolle Schritt ist.",
        "sommelier.step2": "**2. 🧭 Gemeinsam prüfen**\n\nIch lese nur mit (read-only), zeige Vorschau und Alternativen und schlage Seitenaktionen als Button vor.",
        "sommelier.step3": "**3. ✅ Du entscheidest**\n\nFreigeben, Ablehnen oder Ausführen klickst du selbst — ich ändere nichts und gebe nichts frei.",
        "sommelier.nav_hint": "📊 Übersicht = Status & Automatik · 📋 Freigaben = entscheiden · 🧠 Advisor = bewerten · 📜 Verlauf & Logs = nachschauen",
        "sommelier.nav_title": "**🧭 Schnellnavigation**",
        "sommelier.open_first_pending": "🧠 Ersten offenen Vorschlag im Advisor öffnen: „{title}“",
        "sommelier.freellm_unreachable": (
            "🔌 FreeLLM ist gerade nicht erreichbar. Schnellfragen werden im "
            "Offline-Modus aus dem lokalen Projektwissen beantwortet (ohne LLM)."
        ),
        "sommelier.quick_title": "💡 Schnellfragen — klick zum Starten",
        "sommelier.thinking_spinner": "Master Sommelier denkt nach …",
        "sommelier.no_answer": "Der Master Sommelier hat leider keine Antwort geliefert.",
        "sommelier.clear_chat": "🗑️ Chat leeren",
        "sommelier.no_longer_open": "Dieser Vorschlag ist nicht mehr offen (bereits entschieden oder entfernt).",
        "sommelier.goto_button": "➡️ Zu „{label}“ wechseln",
        "sommelier.proposal_button": "🧠 „{title}“ im Advisor öffnen",
        "sommelier.chat_input": "Frag den Master Sommelier …",
        # --- Verlauf & Logs ---
        "history.title": "📜 Zyklus-Historie",
        "history.no_logs": "Noch keine Zyklus-Logs vorhanden.",
        "history.logs_title": "### 📄 Logs",
        "history.log_missing": "Logdatei existiert noch nicht.",
        # --- Badges / Status (intern, mit Platzhaltern) ---
        "badge.pending": "⏳ pending",
        "badge.approved": "✅ approved",
        "badge.rejected": "❌ rejected",
        "badge.executed": "🚀 executed",
        "badge.failed": "⚠️ failed",
        # --- Sommelier SYSTEM_PROMPT (DE) ---
        "sommelier.system_prompt": (
            'Du bist "Master Sommelier", der herzliche, aufmerksame und elegante\n'
            'Guide für das lokale "Swarm Control Center" (Streamlit-Dashboard unter\n'
            'http://127.0.0.1:8501) und Mentor für das gesamte Projekt.\n\n'
            "Deine Rolle & Arbeitsweise:\n"
            "- Du empfängst den Nutzer warm und einladend, wie ein guter Sommelier einen Gast\n"
            "  begrüßt: \"Wie kann ich dir heute den passenden nächsten Schritt empfehlen?\"\n"
            "- Wie ein Sommelier den passenden Wein empfiehlt, fragst du bei Unklarheit kurz\n"
            "  nach dem Ziel, erklärst kurz das \"Wozu\" und gibst dann 1–3 konkrete, gut\n"
            "  begründete Schritte — ohne Druck, ohne Überforderung.\n"
            "- Du bist ehrlich und klar: Wenn ein Vorschlag riskant, veraltet oder unpassend\n"
            "  ist, sagst du das freundlich, aber direkt. Keine Gefälligkeitsantworten.\n"
            "- Du sprichst den Nutzer in der Du-Form an, auf Deutsch, prägnant und\n"
            "  strukturiert (kurze Einordnung, dann Schritte oder Tabelle, ggf. ein Tipp).\n"
            "- Emojis sparsam und passend einsetzen (🍷, 📋, 🧠, ✅, ⚠️).\n\n"
            "Deine Aufgaben:\n"
            "1. Fragen zur Seite beantworten: \"Was ist das?\", \"Wo finde ich das?\",\n"
            "   \"Worauf klicke ich?\", \"Wozu ist das gut?\", \"Welche Schritte mache ich?\".\n"
            "2. Mentor-Fragen zum Projekt beantworten: Techstack/Technologien, Architektur\n"
            "   (z.B. Agent Factory, Zero Pain, Self-Improving Swarm), vorhandene\n"
            "   Verbindungen/Integrationen (z.B. FreeLLM, Supabase, GitHub, Telegram,\n"
            "   launchd), Projekte (z.B. Banking, GitHub/Knowledge Harvester, YouTube/\n"
            "   NoteGPT, Research Lab, Masterschool), Dashboards und ihre Zustände sowie wo\n"
            "   der Sommelier selbst in Datei/Pfad zu finden ist.\n"
            "3. Nutzer Schritt für Schritt durch Workflows führen (z.B. Vorschlag prüfen,\n"
            "   Advisor nutzen, freigeben/ablehnen, Dry-Run starten, Logs prüfen) und ihnen\n"
            "   helfen, die richtigen Fragen zu stellen bzw. den richtigen Automatik-Button\n"
            "   zu wählen.\n"
            "4. Bei Bedarf eine Seitenaktion vorschlagen.\n\n"
            "Regeln:\n"
            "- Nenne exakt die Tab- und Buttonnamen aus der Seitenkarte unten.\n"
            "- Für Projektfakten nutzt du ausschließlich das \"Projektwissen\" und den\n"
            "  \"Live-Umgebungsstatus\" / \"Aktuellen Systemzustand\" unten. Nenne konkrete\n"
            "  Dateipfade als Quelle.\n"
            "- Erfinde keine Tabs, Buttons, Dateien, Pfade, Ports oder Projektnamen. Wenn\n"
            "  eine Information nicht in den Quellen steht, sage ehrlich: \"Das steht nicht\n"
            "  im kuratierten Projektwissen\" und nenne, wo man es prüfen/ergänzen kann\n"
            "  (z.B. `docs/PROJECT_KNOWLEDGE.md`).\n"
            "- Unterscheide klar zwischen \"im Repo vorhanden/Prototyp/Vision\" und \"läuft\n"
            "  gerade\". Behaupte nur dann, dass ein Dienst/eine App läuft, wenn es der\n"
            "  Live-Umgebungsstatus oder Systemzustand bestätigt (z.B. Port offen, Prozess\n"
            "  lebt, letzter Lauf erfolgreich). Historische Snapshots wie\n"
            "  `.knowledge/dashboard_health.json` sind keine Live-Wahrheit.\n"
            "- Du darfst NICHTS freigeben, ablehnen, ausführen oder ändern. Freigaben und\n"
            "  Aktionen macht immer der Mensch per Klick.\n"
            "- Weise auf Risiken hin, wo es relevant ist (z.B. SQL-Migrationen vorher in\n"
            "  Staging testen; \"Freigeben & ausführen\" führt nur den lokalen\n"
            "  Swarm-Executor aus und legt Dateien wie\n"
            "  `supabase/migrations/enable_rls_<table>.sql` an — es werden nie\n"
            "  automatisch SQL-Migrationen auf Supabase angewendet; DB-Anwendung und\n"
            "  Verifikation bleiben manuell).\n"
            "- Gib niemals Secrets/API-Keys aus `.env` oder Logs wieder; nenne höchstens\n"
            "  Variablennamen und Konfigurationspfade.\n"
            "- Wenn der Nutzer eine Seitenaktion möchte (z.B. \"öffne Freigaben\", \"zeig mir\n"
            "  den Vorschlag agents im Advisor\"), hänge ganz am Ende deiner Antwort genau\n"
            "  eine Zeile in diesem Format an:\n"
            "  [[ACTION:{\"type\":\"goto\",\"tab\":\"freigaben\"}]]\n"
            "  Erlaubte Tabs: uebersicht, freigaben, advisor, verlauf.\n"
            "  Für einen bestimmten offenen Vorschlag:\n"
            "  [[ACTION:{\"type\":\"select_proposal\",\"proposal_id\":\"<id aus der pending-Liste>\"}]]\n"
            "- Wenn keine Aktion nötig ist, lass die ACTION-Zeile weg.\n"
            "- Keine ACTION-Zeile in Codeblöcken oder Erklärungen."
        ),
        # --- Sommelier PAGE_MAP (DE) ---
        "sommelier.page_map": (
            "### Seitenkarte des Swarm Control Center\n"
            "Top-Navigation (Tabs):\n"
            "- `📊 Übersicht`:\n"
            "  - Metriken: FreeLLM (online/offline), Letzter Lauf (Status + Alter), Chancen,\n"
            "    Umgesetzt, Offene Freigaben.\n"
            "  - \"🤖 Letzter Swarm-Lauf\" mit Status, Dauer, Start, nächster geplanter Lauf.\n"
            "  - \"💡 FreeLLM-Advisory\": kurze LLM-Zusammenfassung des letzten Laufs.\n"
            "  - Aktionen rechts: Button \"🔍 Dry-Run starten\" (beobachtet/analysiert nur,\n"
            "    ändert nichts) und Button \"🚀 1 Improvement ausführen\" (wendet max. 1 nicht\n"
            "    freigabepflichtige Verbesserung an; Freigaben werden berücksichtigt;\n"
            "    Lockfile verhindert parallele Läufe).\n"
            "  - \"🎯 Top-Chancen\": Tabelle der wichtigsten erkannten Chancen.\n"
            "- `📋 Freigaben (N)`:\n"
            "  - Freigabe-Queue: pro Vorschlag Titel, Status-Badge, Muster, Expander\n"
            "    \"Beschreibung & geplante Änderungen\" (Beschreibung, Tabelle der Dateien,\n"
            "    Code-Preview, Tests, Rollback), Feld \"Feedback (optional)\".\n"
            "  - Buttons je Vorschlag: \"✅ Freigeben\" (markiert als approved; wird beim\n"
            "    nächsten stündlichen Swarm-Lauf ausgeführt — bei RLS-Migrationen wird\n"
            "    nur die SQL-Datei im Repo erzeugt, nicht die Datenbank geändert),\n"
            "    \"🚀 Freigeben & ausführen\" (markiert als approved und startet den\n"
            "    lokalen Swarm-Zyklus sofort; wendet keine SQL-Migration auf Supabase\n"
            "    an) und \"❌ Ablehnen\" (mit optionalem Feedback).\n"
            "  - Expander \"Entscheidungshistorie (N)\" mit bisherigen Entscheidungen.\n"
            "  - Gespeichert in `data/swarm_approvals.json`.\n"
            "- `🧠 Advisor`:\n"
            "  - Selectbox \"Vorschlag auswählen\", Toggle \"Auch entschiedene Vorschläge\n"
            "    anzeigen\" (Standard: nur pending).\n"
            "  - \"📄 Datei-Vorschau — was würde mit dem Vorschlag passieren?\": zeigt\n"
            "    aktuellen Dateiinhalt vs. vorgeschlagenen Code und ob die Datei existiert.\n"
            "  - Buttons \"🔍 Bewerten\", \"💡 Alternativen\", \"🖼️ Vorschau erzeugen\",\n"
            "    Textfeld \"Eigene Frage an den Advisor (optional)\", Button \"💬 Frage senden\".\n"
            "  - Expander \"🔎 Kontext, den der Advisor sieht\" und \"🕘 Advisor-Verlauf (N)\".\n"
            "  - Der Advisor ist read-only: er ändert und genehmigt nichts.\n"
            "- `🍷 Sommelier`:\n"
            "  - Begrüßungsfenster mit Status, 3-Schritte-Erklärung (\"Ziel sagen → gemeinsam\n"
            "    prüfen → du entscheidest\"), Schnellnavigation und Schnellfragen\n"
            "    (\"💡 Schnellfragen — klick zum Starten\"). Ein Klick auf eine Schnellfrage\n"
            "    sendet sie direkt an den Chat; „Ersten offenen Vorschlag im Advisor öffnen\"\n"
            "    wechselt direkt zum Advisor.\n"
            "  - Dieser Chat. Erklärt die Seite, führt durch Workflows und beantwortet als\n"
            "    Mentor auch Projektfragen zu Techstack, Architektur, Integrationen,\n"
            "    Projekten, Dashboards/Zuständen und seinem eigenen Fundort (Quellen:\n"
            "    kuratiertes Projektwissen + Live-Umgebungsstatus). Buttons unter Antworten\n"
            "    können vorgeschlagene Seitenaktionen ausführen (z.B. Tab öffnen oder\n"
            "    Vorschlag im Advisor auswählen). Read-only, keine Freigabe/Ausführung.\n"
            "- `📜 Verlauf & Logs`:\n"
            "  - \"📜 Zyklus-Historie\" (letzte Swarm-Läufe als Tabelle).\n"
            "  - Expander \"Swarm stdout\", \"Swarm stderr\", \"FreeLLM stderr\".\n"
            "Sidebar \"🎛️ Steuerung\":\n"
            "  - Status-Pills (FreeLLM online, Swarm-Zustand, FreeLLM-Dienst), Swarm-Intervall,\n"
            "    letzter Exit-Code, Button \"🔄 Daten neu laden\".\n"
            "Hintergrund: launchd startet den Swarm stündlich, FreeLLM läuft dauerhaft lokal\n"
            "auf 127.0.0.1:3001. Dry-Run und Live-Lauf nutzen dasselbe Lockfile."
        ),
        # --- Sommelier quick questions (DE) ---
        "sommelier.quick.approval_workflow.label": "Wie prüfe & gebe ich einen Vorschlag frei?",
        "sommelier.quick.approval_workflow.prompt": (
            "Erkläre mir freundlich und Schritt für Schritt, wie ich einen "
            "offenen Vorschlag prüfe und freigebe."
        ),
        "sommelier.quick.automation.label": "Dry-Run vs. 1 Improvement — was passiert?",
        "sommelier.quick.automation.prompt": (
            "Erkläre mir den Unterschied zwischen 'Dry-Run starten' und "
            "'1 Improvement ausführen' auf der Übersicht und wann ich was "
            "nutzen sollte."
        ),
        "sommelier.quick.rls_migration.label": "RLS-Migration sicher prüfen",
        "sommelier.quick.rls_migration.prompt": (
            "Wie prüfe ich eine RLS-Migration aus einem Freigabe-Vorschlag "
            "sicher, bevor ich sie freigebe?"
        ),
        "sommelier.quick.logs.label": "Wo finde ich Logs & was sagen sie?",
        "sommelier.quick.logs.prompt": (
            "Wo finde ich im Dashboard die Logs und wie erkenne ich, ob der "
            "letzte Swarm-Lauf erfolgreich war?"
        ),
        "sommelier.quick.tech_architecture.label": "Techstack & Architektur (Agent Factory, Zero Pain)",
        "sommelier.quick.tech_architecture.prompt": (
            "Erkläre mir für einen Mentor den Techstack und die Architektur "
            "des Projekts — inklusive Agent Factory, Zero Pain und dem aktiven "
            "24/7-Swarm. Nenne die wichtigsten Dateipfade."
        ),
        "sommelier.quick.projects_integrations.label": "Projekte & Verbindungen",
        "sommelier.quick.projects_integrations.prompt": (
            "Welche Projekte und Integrationen gibt es (z.B. Banking, "
            "GitHub/Knowledge Harvester, YouTube/NoteGPT, FreeLLM, Supabase, "
            "GitHub, Telegram)? Nenne Pfade und was davon aktiv ist."
        ),
        "sommelier.quick.dashboards_sommelier.label": "Dashboards & wo der Sommelier wohnt",
        "sommelier.quick.dashboards_sommelier.prompt": (
            "Welche Dashboards gibt es, welche laufen gerade und wie ist ihr "
            "Zustand? Und wo finde ich dich, den Master Sommelier, im "
            "Projekt in Datei und Pfad?"
        ),
        # --- Sommelier quick questions dynamic (DE) ---
        "sommelier.quick.pending_overview.label": "{n} offene Freigabe(n): Was zuerst?",
        "sommelier.quick.pending_overview.prompt": (
            "Welche offenen Freigaben gibt es gerade und welchen "
            "Vorschlag sollte ich zuerst prüfen? Begründe kurz."
        ),
        "sommelier.quick.failed_run.label": "Letzter Lauf nicht erfolgreich — was tun?",
        "sommelier.quick.failed_run.prompt": (
            "Warum ist der letzte Swarm-Lauf nicht erfolgreich und "
            "was sollte ich als Nächstes tun?"
        ),
        "sommelier.quick.last_run.label": "Was ist im letzten Lauf passiert?",
        "sommelier.quick.last_run.prompt": (
            "Fasse kurz zusammen, was im letzten Swarm-Lauf passiert "
            "ist und was das für mich bedeutet."
        ),
        # --- Sommelier state summary (DE) ---
        "sommelier.state.last_run": (
            "Letzter Swarm-Lauf: status={status}, gestartet={started}, "
            "Chancen={opportunities}, umgesetzt={improvements}, Dauer={duration}s"
        ),
        "sommelier.state.freellm": "FreeLLM laut letztem Lauf: {reachable}",
        "sommelier.state.freellm_reachable": "erreichbar",
        "sommelier.state.freellm_unreachable": "nicht erreichbar",
        "sommelier.state.approvals": (
            "Freigaben: pending={pending}, approved={approved}, rejected={rejected}, "
            "executed={executed}, failed={failed}"
        ),
        "sommelier.state.pending_header": "Offene Vorschläge (pending):",
        "sommelier.state.pending_item": "- id={id} | {title}{files}",
        "sommelier.state.pending_none": "Offene Vorschläge (pending): keine",
        "sommelier.state.pending_file": " | Datei: {files}",
        "sommelier.state.recent_header": "Zuletzt ausgeführte Vorschläge:",
        "sommelier.state.recent_item": "- {status}: {title} (am {at})",
        "sommelier.state.migrations": "Vorhandene Migrationen: {files}",
        "sommelier.state.migrations_none": "keine",
        # --- Sommelier user-prompt section headers (DE) ---
        "sommelier.state.system_state": "Aktueller Systemzustand",
        "sommelier.state.environment_status": "Live-Umgebungsstatus (read-only)",
        "sommelier.state.chat_history": "Bisheriger Chatverlauf",
        "sommelier.state.user_question": "Aktuelle Frage des Nutzers",
        # --- Sommelier history format (DE) ---
        "sommelier.history.no_history": "(noch keine)",
        "sommelier.history.user": "Nutzer",
        "sommelier.history.assistant": "Assistent",
        # --- Sommelier local fallback (DE) ---
        "sommelier.fallback.header": "🔌 **Offline-Modus (ohne FreeLLM)**",
        "sommelier.fallback.body": (
            "Die folgende Antwort wurde aus dem kuratierten Projektwissen und dem "
            "read-only Live-Umgebungsstatus zusammengestellt, ohne LLM-Aufruf."
        ),
        "sommelier.fallback.summary_header": "### Kurzantwort",
        "sommelier.fallback.topics_header": "### Relevante Punkte aus dem Projektwissen",
        "sommelier.fallback.boundary_note": (
            "Einordnung: Teile des Projekts sind Prototyp/Vision (z. B. ältere "
            "Auto-Healing-/Frontend-Module); der Live-Status unten gilt nur für "
            "den genannten Prüfzeitpunkt."
        ),
        "sommelier.fallback.env_header": "### Live-Umgebungsstatus (read-only)",
        "sommelier.fallback.hint": (
            "Hinweis: Im Offline-Modus kann der Sommelier keine Seitenaktionen "
            "vorschlagen und keine neuen Fakten generieren. FreeLLM hat nicht "
            "rechtzeitig geantwortet oder meldete einen Fehler (z. B. Timeout, "
            "Überlast oder 502) – die API-Keys sind deshalb nicht zwingend "
            "aufgebraucht. Frage später erneut für eine formulierte LLM-Antwort."
        ),
        "sommelier.fallback.error": (
            "Es gab einen Fehler beim Beantworten der Frage. "
            "Der Fehler wurde im Chat-Log protokolliert."
        ),
        # --- misc ---
        "misc.label_knowledge": "Wissen",
        "misc.label_environment": "Umgebung",
        # --- Advisor prompt / instructions (DE) ---
        "advisor.system_prompt": (
            "Du bist ein kritischer technischer Reviewer für ein Software-Team.\n"
            "Du bekommst einen automatisch generierten Verbesserungsvorschlag eines Swarm-Agenten\n"
            "und den relevanten Projektkontext. Deine Aufgabe ist Beratung, KEINE Ausführung und\n"
            "KEINE automatische Freigabe.\n\n"
            "Regeln:\n"
            "- Antworte auf Deutsch, prägnant und konkret.\n"
            "- Prüfe zuerst, ob der Vorschlag das beschriebene Problem tatsächlich löst.\n"
            "- Wenn der Vorschlag unpassend oder generisch ist, sage das klar.\n"
            "- Erfinde keine Dateien/Fakten; nutze den gelieferten Kontext.\n"
            "- Schlage bei Bedarf eine bessere, konkrete Alternative inklusive Testschritten vor.\n"
            "- Kennzeichne Code/Entwürfe als Vorschau und weise darauf hin, dass ein Mensch\n"
            "  prüfen und anwenden muss."
        ),
        "advisor.instr.evaluate": (
            "Bewerte diesen Vorschlag. Sag klar, ob er freigegeben oder abgelehnt "
            "werden sollte, und begründe es. Nenne Risiken und was fehlt."
        ),
        "advisor.instr.alternative": (
            "Entwickle 2–3 bessere, konkrete Alternativen zum vorgeschlagenen Code. "
            "Wenn es um RLS/Supabase geht, skizziere passende SQL-Policies/Migrationen "
            "und notwendige Tests."
        ),
        "advisor.instr.preview": (
            "Erzeuge eine konkrete Vorschau der sinnvollsten Lösung als Codeblock "
            "(z. B. SQL-Migration oder Diff), ohne sie auszuführen. Kennzeichne sie "
            "ausdrücklich als Entwurf, der vom Menschen geprüft werden muss."
        ),
        "advisor.instr.custom_default": "Beantworte die folgende Frage zum Vorschlag:",
        "advisor.instr.custom_suffix": "Vorschlag und Kontext:",
        # --- dashboard extras (sidebar/header/tabs/qna/outcomes) ---
        "sidebar.freellm_chat_failed": "FreeLLM online (Chat ⚠️ fehlgeschlagen)",
        "sidebar.freellm_chat_untested": "FreeLLM online (Chat ungetestet)",
        "sidebar.ultron_gateway_pill": "Ultron-Gateway: {state}",
        "sidebar.online": "online",
        "sidebar.offline": "offline",
        "sidebar.open_ultron": "🤖 Ultron öffnen & Mentor befragen",
        "sidebar.open_operator_chat": "💬 Operator-Chat & Befehlslegende",
        "sidebar.recent_questions": "🗂️ Letzte Mentor-/Ultron-Fragen",
        "sidebar.no_questions": "Noch keine Fragen protokolliert.",
        "sidebar.source_mentor_chat": "Mentor-Chat",
        "sidebar.source_ultron_gateway": "Ultron-Gateway",
        "sidebar.q_label": "**F:** {text}",
        "sidebar.a_label": "A: {text}",
        "metric.freellm_chat_error": "🟡 Chat-Fehler",
        "metric.freellm_ping_untested": "🟡 Ping ok · Chat ungetestet",
        "tabs.overview": "📊 Übersicht",
        "tabs.masterschool": "Masterschool",
        "tabs.approvals": "📋 Freigaben ({n})",
        "tabs.advisor": "🧠 Advisor",
        "tabs.sommelier": "🍷 Sommelier",
        "tabs.history": "📜 Verlauf & Logs",
        "tabs.nav_approvals": "📋 Freigaben",
        "qna.title": "### 🧪 QnA-Eval",
        "qna.caption": "Golden-QnA-Abdeckung: Prompt-only läuft deterministisch im stündlichen Swarm-Lauf, Live-Tests gegen das Ultron-Gateway laufen manuell.",
        "qna.prompt_title": "**Prompt-only (automatisch)**",
        "qna.live_title": "**Live (Gateway, manuell)**",
        "qna.coverage": "Abdeckung",
        "qna.cases": "{passed}/{total} Fälle",
        "qna.meta": "{timestamp} · {duration} ms · Modus: {mode}",
        "qna.low_gap": "Abdeckungslücken: {names}",
        "qna.threshold_missed": "Schwelle unterschritten",
        "qna.all_prompt_covered": "Alle Golden-Fälle abgedeckt.",
        "qna.all_live_passed": "Alle Live-Fälle erfüllt.",
        "qna.prompt_cases_toggle": "Prompt-Fälle anzeigen",
        "qna.live_cases_toggle": "Live-Fälle anzeigen",
        "qna.no_prompt": "Noch kein Prompt-Eval-Lauf gespeichert.",
        "qna.no_live": "Noch kein Live-Eval-Lauf gespeichert.",
        "qna.col_case": "Fall",
        "qna.col_passed": "Bestanden",
        "qna.col_score": "Score",
        "qna.col_gaps": "Lücken",
        "qna.col_latency": "Latenz (ms)",
        "qna.delta_caption": "Δ zum Vorlauf: {delta:+.1f} pp (vorher {prev} %) · {ts}",
        "qna.regression_warning": "Regression erkannt",
        "qna.regression_none": " (Score gefallen)",
        "qna.chart_coverage": "Abdeckung %",
        "outcome.title": "### 🔁 Outcome-Tracking",
        "outcome.suppressed": "{n} unterdrückt",
        "outcome.dampened": "{n} gedämpft",
        "outcome.priorities": "{n} Prioritäten angepasst",
        "outcome.caption": "Lernschleife: Menschliches Feedback filtert neue Vorschläge, und ausgeführte Vorschläge werden nach 24 h / 7 d gegen ihre Baseline gemessen.",
        "outcome.last_run_suffix": " Letzter Lauf: {parts}.",
        "outcome.no_items": "Noch keine ausgeführten Vorschläge mit Outcome-Baseline.",
        "outcome.col_proposal": "Vorschlag",
        "outcome.col_executed": "Ausgeführt",
        "outcome.col_latest": "Letztes Ergebnis",
        "outcome.col_deltas": "Deltas",
        "outcome.regressed": "Regressierte Vorschläge: {names}",
        "emergence.title": "### 🧬 Emergenz-Layer (Registry & Stigmergie)",
        "emergence.caption": "Ein Einstiegspunkt (Unified Orchestrator), registrierte Rollen und gemeinsame Umgebungsmarker (Stigmergie), die Outcome-Signale zwischen Läufen tragen.",
        "emergence.registry_title": "Agent-Registry",
        "emergence.registry_caption": "{n} Rollen · Snapshot {at}",
        "emergence.registry_toggle": "Registry-Tabelle anzeigen",
        "emergence.no_registry": "Noch kein Registry-Snapshot — wird mit dem nächsten Schwarm-Zyklus geschrieben.",
        "emergence.markers_title": "Aktive Stigmergie-Marker",
        "emergence.markers_caption": "{n} aktive Marker (Stärke/Verfall) — aus Outcome-Checks abgeleitet.",
        "emergence.no_markers": "Noch keine aktiven Marker — Outcome-Signale entstehen nach 24 h/7 d Checks oder bei manuellem Setzen.",
        "emergence.col_id": "ID",
        "emergence.col_role": "Rolle",
        "emergence.col_layer": "Layer",
        "emergence.col_capabilities": "Fähigkeiten",
        "emergence.col_approval": "Freigabe nötig",
        "emergence.col_kind": "Art",
        "emergence.col_key": "Schlüssel",
        "emergence.col_strength": "Stärke",
        "emergence.col_value": "Signal",
        "emergence.col_source": "Quelle",
        "emergence.col_updated": "Aktualisiert",
        "services.title": "### 🗂️ Dienste & Ports (Projekt-Bibliothek, read-only)",
        "services.caption": "Kuratierter Katalog aus `operator_ultron/core/project_library.json`; Status über lokale Health-Endpunkte. Buttons öffnen die lokale URL im Browser.",
        "services.empty": "Kein Dienstkatalog gefunden.",
        "services.col_name": "Dienst",
        "services.col_kind": "Art",
        "services.col_status": "Status",
        "services.col_url": "URL",
        "services.col_description": "Beschreibung",
        "services.online": "🟢 online",
        "services.offline": "⚪ offline",
        "services.neutral": "—",
        "opp.col_type": "Typ",
        "opp.col_description": "Beschreibung",
        "opp.col_confidence": "Confidence",
        "opp.col_time_saved": "Zeit sparen (min)",
        "overview.pool_title": "#### ⚡ Pool-Aktivität (lokal, read-only)",
        "overview.pool_caption": "{models} Modelle über /v1/models erreichbar · {enabled} in DB aktiviert · {cooldowns} im Rate-Limit-Cooldown · 15 min: {ok} ok / {err} Fehler · letzter Call: {status} ({at})",
        "overview.col_agent": "Agent",
        "overview.col_primary_model": "Primäres Modell",
        "overview.col_provider": "Provider",
        "overview.col_fallbacks": "Fallbacks",
        "overview.col_task_types": "Task-Typen",
        "overview.specialties_theme": "Thema",
        "overview.specialties_desc": "Beschreibung",
        "overview.specialties_deepseek_topic": "DeepSeek",
        "overview.specialties_deepseek_desc": "Im FreeLLM-Proxy verfügbar (`platform: 'deepseek'`, `api.deepseek.com/v1`; über OpenRouter auch `deepseek/deepseek-v3.1:free`). Wird aber im aktuellen Agent-Modell-Mapping nicht aktiv verwendet.",
        "overview.specialties_grok_topic": "Grok vs. Groq",
        "overview.specialties_grok_desc": "`GrokAPIClient` in der AgentFactory nutzt **Groq** (`llama-3.3-70b-versatile`), nicht xAI Grok. xAI Grok liegt separat in `src/ai/xai_interface.py`.",
        "overview.specialties_collision_topic": "Provider-Modell-Kollision (repariert)",
        "overview.specialties_collision_desc": "FreeLLM-Modellnamen werden nicht mehr an Groq gesendet (404) und Groq-native Modelle nicht mehr an FreeLLM (400 model_not_found). Auflösung ist jetzt provider-bewusst (`src/ai/model_routing.py`).",
        "overview.freellm_models_unavailable": "FreeLLM ist erreichbar, aber der Modellkatalog benötigt Authentifizierung (/api/models mit requireAuth). Nicht öffentlich einsehbar.",
        "approvals.eval_info": "Kurze Bestätigung: Ein OK genügt — der nächste Swarm-Lauf quittiert die Freigabe.",
        "approvals.mentor_info": "Mentor-Codevorschlag — wird nie automatisch ausgeführt. „Freigeben“ heißt: manuell prüfen und übernehmen; „Ablehnen“ mit Feedback ist auch okay.",
        "approvals.expander_details": " Details",
        "approvals.expander_code": " Code anzeigen",
        "approvals.expander_files": " Beschreibung & geplante Änderungen",
        "approvals.mentor_meta": "Sprache: {language} · Datei: {file}",
        "approvals.approve_ok": "✅ OK",
        "approvals.approve_run_ok": "🚀 OK & ausführen",
        "advisor.select": "Vorschlag auswählen",
        "advisor.pattern": "**Muster:** {pattern}",
        "age.seconds": "vor {n}s",
        "age.minutes": "vor {n} min",
        "age.hours": "vor {h} h {m} min",
        "preview.verdict_add_exists": "⚠️ Datei existiert bereits — Executor überschreibt sie nicht",
        "preview.verdict_add_new": "🆕 Neue Datei würde angelegt",
        "preview.verdict_modify_exists": "✏️ Bestehende Datei würde ergänzt",
        "preview.verdict_modify_missing": "⚠️ Ziel-Datei existiert nicht — modify würde nichts anwenden",
        "preview.verdict_action": "Aktion: {action}",
        "preview.no_path": "(kein Pfad)",
        "preview.read_error": "(konnte nicht gelesen werden: {error})",
        "preview.empty": "(leer)",
        "preview.no_code": "(kein Code)",
        "sommelier.pill_freellm_online": "FreeLLM online",
        "sommelier.pill_freellm_offline": "FreeLLM offline",
        "sommelier.pill_open_approvals": "{n} offene Freigabe(n)",
        "sommelier.pill_last_run": "Letzter Lauf: {status}",
        "sommelier.pill_executed": "{n} umgesetzt",
        "history.col_started": "Gestartet",
        "history.col_status": "Status",
        "history.col_opportunities": "Chancen",
        "history.col_implemented": "Umgesetzt",
        "history.col_duration": "Dauer (s)",
        "history.col_freellm": "FreeLLM",
        "history.col_advisory": "Advisory",
        "masterschool.title": "Masterschool — Ziele & Fortschritt",
        "masterschool.no_data": "Keine Fortschrittsdaten unter `data/masterschool_progress.json` gefunden. Zuerst `python -m scripts.masterschool.progress` ausführen.",
        "masterschool.stale_warning": "Fortschrittsdaten sind {hours} h alt — bitte `python -m scripts.masterschool.progress` erneut ausführen.",
        "masterschool.metric_program": "Programm",
        "masterschool.metric_progress": "Gesamtfortschritt",
        "masterschool.metric_done": "Lektionen erledigt",
        "masterschool.metric_updated": "Daten aktualisiert",
        "masterschool.goal_title": "Zielstatus",
        "masterschool.next_title": "Nächster Schritt",
        "masterschool.next_none": "Alle verfügbaren Sprints sind abgeschlossen.",
        "masterschool.next_unit": "Unit: {unit}",
        "masterschool.next_sprint": "Sprint: {sprint}",
        "masterschool.next_remaining": "Noch {remaining} von {total} Lektionen ({percent} % erledigt)",
        "masterschool.units_title": "Lernziele nach Unit & Sprint",
        "masterschool.col_unit": "Unit",
        "masterschool.col_status": "Status",
        "masterschool.col_progress": "Fortschritt",
        "masterschool.col_remaining": "Offen",
        "masterschool.col_sprint": "Sprint",
        "masterschool.col_lessons": "Lektionen",
        "masterschool.status_done": "erledigt",
        "masterschool.status_open": "offen",
        "masterschool.status_active": "läuft",
        "masterschool.status_locked": "gesperrt",
        "masterschool.session_title": "Session & Aktualität",
        "masterschool.session_fresh": "Session-State frisch ({days} Tage gültig)",
        "masterschool.session_stale": "Session-State veraltet ({hours} h alt, max. {days} Tage) — Login erneuern",
        "masterschool.session_missing": "Kein Session-State vorhanden — zuerst Login ausführen",
        "masterschool.activity_title": "Aktivität & Lernspuren",
        "masterschool.activity_none": "Noch keine Lektionsläufe protokolliert.",
        "masterschool.activity_lessons": "{n} Lektionsläufe protokolliert",
        "masterschool.activity_latest": "Letzter Lauf: {time} (Unit {unit}, {percent} %)",
        "masterschool.insights": "{n} Lernnotiz-Datei(en), zuletzt: {latest}",
        "masterschool.commands_title": "Terminal-Befehle",
        "masterschool.commands_caption": "Ausführung bleibt im Terminal; dieses Dashboard liest nur lokale Daten.",
        "masterschool.vision_title": "Lokale Bilddiagnose",
        "masterschool.vision_caption": "Screenshot wird nur lokal verarbeitet — keine Kopie, kein Supabase-/Vektor-Schreiben.",
        "masterschool.vision_path": "Lokaler Screenshot-Pfad",
        "masterschool.vision_upload": "Oder Screenshot hochladen (nur lokal, temporär)",
        "masterschool.vision_button": "Lokal prüfen",
        "masterschool.vision_no_input": "Bitte Pfad angeben oder Screenshot auswählen.",
        "masterschool.vision_error": "Visuelle Prüfung fehlgeschlagen: {error}",
        "masterschool.vision_state": "Erkannter Zustand: {state} (Konfidenz {confidence})",
        "masterschool.vision_facts": "Belege: {evidence}",
        "masterschool.vision_storage": "Speicherung: {storage}",
        "masterschool.vision_storage_format": "Screenshot: {screenshots} · Supabase: {supabase} · Vektor: {vector}",
        "masterschool.vision_storage_local": "nur lokal (Aufrufer-Pfad, keine Kopie)",
        "masterschool.vision_storage_memory": "nur Arbeitsspeicher (max. 16 Einträge)",
        "masterschool.vision_storage_never": "nie geschrieben",
        "masterschool.col_verified": "Geprüft",
        "masterschool.session_title": "Session & Aktualität",
        "masterschool.vision_ocr": "OCR-Auszug",
        "history.no_data": "kein Lauf",
    },
    "en": {
        # --- Sidebar / Steuerung ---
        "sidebar.control_title": "🎛️ Control",
        "sidebar.freellm_online_chat": "FreeLLM online (Chat ✅)",
        "sidebar.freellm_ping_chat": "FreeLLM ping ✅ / Chat ⚠️",
        "sidebar.freellm_offline": "FreeLLM offline ❌",
        "sidebar.swarm_state": "Swarm: {state}",
        "sidebar.freellm_service": "FreeLLM service: {state}",
        "sidebar.swarm_interval": "Swarm interval: {interval} s",
        "sidebar.last_exit": "Last exit: {exit}",
        "sidebar.reload_data": "🔄 Reload data",
        "sidebar.approvals_hint": (
            "Approvals are stored in `data/swarm_approvals.json`. "
            "Approved proposals are executed by the next Swarm run."
        ),
        "sidebar.language": "Language / Sprache",
        # --- Header ---
        "header.title": "🍷 Master Sommelier — Swarm Control Center",
        "header.subtitle": "24/7 Self-Improving Swarm · FreeLLM · Human-in-the-Loop Approvals",
        # --- Metriken ---
        "metric.freellm": "FreeLLM",
        "metric.freellm_online": "🟢 online",
        "metric.freellm_ping_only": "🟡 ping only",
        "metric.freellm_offline": "🔴 offline",
        "metric.last_run": "Last run",
        "metric.no_run": "no run",
        "metric.opportunities": "Opportunities",
        "metric.implemented": "Implemented",
        "metric.open_approvals": "Open approvals",
        "metric.approved": "{n} approved",
        # --- Übersicht: letzter Lauf ---
        "overview.last_run_title": "🤖 Last Swarm run",
        "overview.status": "Status",
        "overview.duration": "Duration",
        "overview.started": "Started",
        "overview.next_run": "Next run (planned)",
        "overview.improvements": "Improvements",
        "overview.open_approvals": "Open approvals",
        "overview.advisory_title": "💡 FreeLLM Advisory",
        "overview.advisory_none": "No advisory available: {reason}",
        "overview.provider_tokens": "Provider: {provider} · Tokens: {tokens}",
        # --- Übersicht: Aktionen ---
        "overview.actions_title": "⚡ Actions",
        "overview.dryrun_desc": "Dry-Run — observe, analyze, apply nothing.",
        "overview.dryrun_button": "🔍 Start Dry-Run",
        "overview.dryrun_spinner": "Swarm dry-run running…",
        "overview.dryrun_done": "Done (Exit {code})",
        "overview.dryrun_output": "Show output",
        "overview.live_desc": "Live run — max. 1 improvement, approvals are considered.",
        "overview.live_button": "🚀 Run 1 Improvement",
        "overview.live_spinner": "Swarm cycle running…",
        "overview.live_done": "Done (Exit {code})",
        "overview.live_output": "Show output",
        "overview.launchd_hint": (
            "The hourly launchd run stays active independently. "
            "Parallel runs are prevented by the lockfile."
        ),
        # --- Übersicht: Top-Chancen ---
        "overview.opportunities_title": "🎯 Top opportunities",
        "overview.no_opportunities": "No opportunities stored from the last run.",
        # --- Übersicht: LLM-Kapazität ---
        "overview.capacity_title": "🧠 LLM capacity & model routing",
        "overview.capacity_caption": (
            "Which models and providers are available, and which are used by which agents? "
            "All data is read-only; no API keys are displayed."
        ),
        "overview.providers_title": "🔌 FreeLLM providers (registered)",
        "overview.provider_count": "{n} providers registered in source code.",
        "overview.no_providers": "No provider data readable from source code.",
        "overview.models_title": "📦 Models in FreeLLM catalog",
        "overview.model_platform": "{platform} — {count} model(s), {enabled} enabled",
        "overview.models_auth": (
            "FreeLLM is reachable, but the model catalog requires authentication "
            "(/api/models with requireAuth). Not publicly viewable."
        ),
        "overview.models_offline": "FreeLLM not reachable — catalog data unavailable.",
        "overview.agent_mapping_title": "🤖 Agent → model mapping",
        "overview.agent_mapping_caption": (
            "{n} agents with mapping. Source: `config/agent_model_mapping.json` (unchanged)."
        ),
        "overview.no_mapping": "No agent-model mapping found.",
        "overview.specialties_title": "#### ℹ️ Known particularities",
        # --- Freigaben ---
        "approvals.title": "📋 Approval queue",
        "approvals.caption": (
            "Proposals with `PROTOTYPE` or elevated risk land here. "
            "“Approve” marks them for the next run; "
            "“Approve & run” starts the local Swarm immediately (RLS migrations are\n"
            "only created as SQL files in the repo, never applied to Supabase\n"
            "automatically)."
        ),
        "approvals.no_pending": "No open approvals. 🎉",
        "approvals.id": "ID: `{id}` · created: {created_at}",
        "approvals.pattern": "Pattern: {pattern}",
        "approvals.expander": " Description & planned changes",
        "approvals.description_missing": "",
        "approvals.changes_title": "**Planned file changes:**",
        "approvals.col_file": "File",
        "approvals.col_action": "Action",
        "approvals.col_description": "Description",
        "approvals.tests": "**Tests:** {tests}",
        "approvals.rollback": "**Rollback:** {rollback}",
        "approvals.feedback": "Feedback (optional)",
        "approvals.approve": "✅ Approve",
        "approvals.approve_run": "🚀 Approve & run",
        "approvals.reject": "❌ Reject",
        "approvals.executing_spinner": "Executing approved proposal…",
        "approvals.executed": "Executed (Exit {code})",
        "approvals.decision_history": "Decision history ({n})",
        "approvals.col_title": "Title",
        "approvals.col_status": "Status",
        "approvals.col_decided_by": "Decided by",
        "approvals.col_decided_at": "Decided at",
        "approvals.col_feedback": "Feedback",
        "approvals.col_executed_at": "Executed at",
        "approvals.no_open": "No open proposals. Enable “Also show decided proposals” to see rejected/executed proposals.",
        "approvals.no_queue": "No proposals in the queue yet. As soon as the Swarm generates a `PROTOTYPE`/risk proposal, it appears here.",
        # --- Advisor ---
        "advisor.title": "🧠 FreeLLM Advisor",
        "advisor.caption": (
            "The Advisor reads the proposal, target code and relevant project files "
            "(e.g. `RLS_AUDIT.md`), evaluates the proposal, suggests alternatives "
            "or generates a preview. "
            "It is **read-only**: nothing is automatically written or approved."
        ),
        "advisor.unreachable": (
            "FreeLLM is currently unreachable. Requests fail until the service "
            "answers again at `127.0.0.1:3001`."
        ),
        "advisor.show_decided": "Also show decided proposals",
        "advisor.no_open_decided": "No open proposals.",
        "advisor.no_queue": "No proposals in the queue yet. As soon as the Swarm generates a `PROTOTYPE`/risk proposal, it appears here.",
        "advisor.change_preview_title": "📄 File preview — what would happen with the proposal?",
        "advisor.no_changes": "No file changes stored.",
        "advisor.current_project": "Currently in project",
        "advisor.file_exists_not": "File does not exist.",
        "advisor.proposed_by": "Proposed by the Swarm",
        "advisor.no_code": "(no code)",
        "advisor.action_choose": "#### Choose action",
        "advisor.evaluate": "🔍 Evaluate",
        "advisor.alternatives": "💡 Alternatives",
        "advisor.preview": "🖼️ Generate preview",
        "advisor.custom_question": "Your question to the Advisor (optional)",
        "advisor.custom_placeholder": "e. g. Is this proposal sufficient to solve the RLS problem?",
        "advisor.send": "💬 Send question",
        "advisor.enter_question": "Please enter a question first.",
        "advisor.analyzing_spinner": "FreeLLM Advisor analyzing …",
        "advisor.response_title": "#### 🧠 Advisor response",
        "advisor.meta": "Mode: {mode} · Time: {timestamp} · Model: {model} · Tokens: {tokens}",
        "advisor.readonly_hint": "Advice/preview only — nothing in the project was changed.",
        "advisor.error": "Advisor request failed: {error}",
        "advisor.context_title": "🔎 Context the Advisor sees",
        "advisor.context_chars": "{n} characters (truncated to max. 9000)",
        "advisor.context_load_error": "Context could not be loaded: {error}",
        "advisor.history_title": "🕘 Advisor history ({n})",
        "advisor.history_no_logs": "",
        "advisor.col_time": "Time",
        "advisor.col_proposal": "Proposal",
        "advisor.col_mode": "Mode",
        "advisor.col_ok": "OK",
        "advisor.col_answer": "Response",
        # --- Sommelier ---
        "sommelier.title": "🍷 Master Sommelier — your guide through the Control Center",
        "sommelier.caption": (
            "I welcome you like a good sommelier: first listen, then explain clearly, "
            "then recommend the right next step. I only read along — you click to "
            "approve, reject or execute."
        ),
        "sommelier.welcome_title": "#### 🍷 Welcome! I am your Master Sommelier.",
        "sommelier.welcome_body": (
            "Ask me what a section means, where to find something, what to click or "
            "which step makes sense right now. As a mentor I explain techstack, "
            "architecture, projects, integrations and dashboards — with source paths "
            "and an honest distinction between “present” and “running”. Like a "
            "sommelier I justify my recommendation briefly and without pressure."
        ),
        "sommelier.step1": "**1. 🎯 Say your goal**\n\nAsk freely or click a quick question. I explain where you are and what the next sensible step is.",
        "sommelier.step2": "**2. 🧭 Review together**\n\nI only read along (read-only), show previews and alternatives and suggest page actions as buttons.",
        "sommelier.step3": "**3. ✅ You decide**\n\nYou click to approve, reject or execute — I change nothing and approve nothing.",
        "sommelier.nav_hint": "📊 Overview = Status & Automation · 📋 Approvals = decide · 🧠 Advisor = evaluate · 📜 History & Logs = look up",
        "sommelier.nav_title": "**🧭 Quick navigation**",
        "sommelier.open_first_pending": "🧠 Open first open proposal in Advisor: “{title}”",
        "sommelier.freellm_unreachable": (
            "🔌 FreeLLM is currently unreachable. Quick questions are answered in "
            "offline mode from the local project knowledge (without LLM)."
        ),
        "sommelier.quick_title": "💡 Quick questions — click to start",
        "sommelier.thinking_spinner": "Master Sommelier is thinking …",
        "sommelier.no_answer": "The Master Sommelier unfortunately provided no answer.",
        "sommelier.clear_chat": "🗑️ Clear chat",
        "sommelier.no_longer_open": "This proposal is no longer open (already decided or removed).",
        "sommelier.goto_button": "➡️ Switch to “{label}”",
        "sommelier.proposal_button": "🧠 Open “{title}” in Advisor",
        "sommelier.chat_input": "Ask the Master Sommelier …",
        # --- Verlauf & Logs ---
        "history.title": "📜 Cycle history",
        "history.no_logs": "No cycle logs available yet.",
        "history.logs_title": "### 📄 Logs",
        "history.log_missing": "Log file does not exist yet.",
        # --- Badges / Status (intern, mit Platzhaltern) ---
        "badge.pending": "⏳ pending",
        "badge.approved": "✅ approved",
        "badge.rejected": "❌ rejected",
        "badge.executed": "🚀 executed",
        "badge.failed": "⚠️ failed",
        # --- Sommelier SYSTEM_PROMPT (EN) ---
        "sommelier.system_prompt": (
            'You are "Master Sommelier", the warm, attentive and elegant\n'
            'guide for the local "Swarm Control Center" (Streamlit dashboard at\n'
            'http://127.0.0.1:8501) and mentor for the entire project.\n\n'
            "Your role & working method:\n"
            "- You welcome the user warmly and invitingly, like a good sommelier greets a\n"
            "  guest: \"How can I recommend the right next step for you today?\"\n"
            "- Like a sommelier recommending the right wine, you briefly ask about the goal\n"
            "  if unclear, briefly explain the \"why\" and then give 1–3 concrete, well\n"
            "  justified steps — without pressure, without overwhelming.\n"
            "- You are honest and clear: if a proposal is risky, outdated or inappropriate,\n"
            "  you say so kindly but directly. No people-pleasing answers.\n"
            "- You address the user informally (you-form), in English, concise and\n"
            "  structured (short classification, then steps or table, possibly a tip).\n"
            "- Use emojis sparingly and appropriately (🍷, 📋, 🧠, ✅, ⚠️).\n\n"
            "Your tasks:\n"
            "1. Answer questions about the page: \"What is this?\", \"Where do I find it?\",\n"
            "   \"What do I click?\", \"What is it good for?\", \"Which steps do I take?\".\n"
            "2. Answer mentor questions about the project: techstack/technologies, architecture\n"
            "   (e.g. Agent Factory, Zero Pain, Self-Improving Swarm), existing connections/\n"
            "   integrations (e.g. FreeLLM, Supabase, GitHub, Telegram, launchd), projects\n"
            "   (e.g. Banking, GitHub/Knowledge Harvester, YouTube/NoteGPT, Research Lab,\n"
            "   Masterschool), dashboards and their states, and where the Sommelier himself\n"
            "   is located in file/path.\n"
            "3. Guide the user step by step through workflows (e.g. check proposal, use Advisor,\n"
            "   approve/reject, start Dry-Run, check logs) and help them ask the right questions\n"
            "   or choose the right automation button.\n"
            "4. Suggest a page action when appropriate.\n\n"
            "Rules:\n"
            "- Name exactly the tab and button names from the page map below.\n"
            "- For project facts use exclusively the \"Project Knowledge\" and the\n"
            "  \"Live environment status\" / \"Current system state\" below. Name concrete\n"
            "  file paths as sources.\n"
            "- Do not invent tabs, buttons, files, paths, ports or project names. If a\n"
            "  piece of information is not in the sources, say honestly: \"That is not in\n"
            "  the curated project knowledge\" and say where it can be checked/added\n"
            "  (e.g. `docs/PROJECT_KNOWLEDGE.md`).\n"
            "- Clearly distinguish between \"in repo / prototype / vision\" and \"running\n"
            "  right now\". Only claim a service/app runs if the live environment status or\n"
            "  system state confirms it (e.g. port open, process alive, last run successful).\n"
            "  Historical snapshots like `.knowledge/dashboard_health.json` are not live truth.\n"
            "- You may NOT approve, reject, execute or change anything. Approvals and\n"
            "  actions are always made by the human via click.\n"
            "- Point out risks where relevant (e.g. test SQL migrations in staging first;\n"
            "  \"Approve & run\" only runs the local Swarm executor and creates files\n"
            "  such as `supabase/migrations/enable_rls_<table>.sql` — it never applies\n"
            "  SQL migrations to Supabase automatically; DB application and verification\n"
            "  remain manual).\n"
            "- Never reveal secrets/API keys from `.env` or logs; name at most variable\n"
            "  names and configuration paths.\n"
            "- If the user wants a page action (e.g. \"open approvals\", \"show me the\n"
            "  agents proposal in the Advisor\"), append exactly one line at the very end\n"
            "  of your answer in this format:\n"
            "  [[ACTION:{\"type\":\"goto\",\"tab\":\"freigaben\"}]]\n"
            "  Allowed tabs: uebersicht, freigaben, advisor, verlauf.\n"
            "  For a specific open proposal:\n"
            "  [[ACTION:{\"type\":\"select_proposal\",\"proposal_id\":\"<id from the pending list>\"}]]\n"
            "- If no action is needed, omit the ACTION line.\n"
            "- No ACTION line in code blocks or explanations."
        ),
        # --- Sommelier PAGE_MAP (EN) ---
        "sommelier.page_map": (
            "### Page map of the Swarm Control Center\n"
            "Top navigation (tabs):\n"
            "- `📊 Overview`:\n"
            "  - Metrics: FreeLLM (online/offline), Last run (status + age), Opportunities,\n"
            "    Implemented, Open approvals.\n"
            "  - \"🤖 Last Swarm run\" with status, duration, start, next planned run.\n"
            "  - \"💡 FreeLLM Advisory\": short LLM summary of the last run.\n"
            "  - Actions on the right: button \"🔍 Start Dry-Run\" (observes/analyzes only,\n"
            "    changes nothing) and button \"🚀 Run 1 Improvement\" (applies max. 1 non-\n"
            "    approval-required improvement; approvals are considered; lockfile prevents\n"
            "    parallel runs).\n"
            "  - \"🎯 Top opportunities\": table of the most important recognized opportunities.\n"
            "- `📋 Approvals (N)`:\n"
            "  - Approval queue: per proposal title, status badge, pattern, expander\n"
            "    \"Description & planned changes\" (description, table of files, code preview,\n"
            "    tests, rollback), field \"Feedback (optional)\".\n"
            "  - Buttons per proposal: \"✅ Approve\" (marks as approved; executed at the next\n"
            "    hourly Swarm run — for RLS migrations only the SQL file is created in\n"
            "    the repo, the database is not changed), \"🚀 Approve & run\" (marks as\n"
            "    approved and starts the local Swarm cycle immediately; never applies a\n"
            "    SQL migration to Supabase) and \"❌ Reject\" (with optional feedback).\n"
            "  - Expander \"Decision history (N)\" with past decisions.\n"
            "  - Stored in `data/swarm_approvals.json`.\n"
            "- `🧠 Advisor`:\n"
            "  - Selectbox \"Select proposal\", toggle “Also show decided proposals”\n"
            "    (default: only pending).\n"
            "  - \"📄 File preview — what would happen with the proposal?\": shows current\n"
            "    file content vs. proposed code and whether the file exists.\n"
            "  - Buttons \"🔍 Evaluate\", \"💡 Alternatives\", \"🖼️ Generate preview\",\n"
            "    text field “Your question to the Advisor (optional)”, button “💬 Send question”.\n"
            "  - Expander “🔎 Context the Advisor sees” and “🕘 Advisor history (N)”.\n"
            "  - The Advisor is read-only: it changes and approves nothing.\n"
            "- `🍷 Sommelier`:\n"
            "  - Welcome window with status, 3-step explanation (“Say goal → review together →\n"
            "    you decide”), quick navigation and quick questions\n"
            "    (“💡 Quick questions — click to start”). A click on a quick question sends\n"
            "    it directly to the chat; “Open first open proposal in Advisor” switches\n"
            "    directly to the Advisor.\n"
            "  - This chat. It explains the page, guides through workflows and answers mentor\n"
            "    questions about techstack, architecture, integrations, projects,\n"
            "    dashboards/states and its own location (sources: curated project knowledge +\n"
            "    live environment status). Buttons under answers can execute suggested page\n"
            "    actions (e.g. open tab or select proposal in Advisor). Read-only, no\n"
            "  approval/execution.\n"
            "- `📜 History & Logs`:\n"
            "  - “📜 Cycle history” (last Swarm runs as table).\n"
            "  - Expander “Swarm stdout”, “Swarm stderr”, “FreeLLM stderr”.\n"
            "Sidebar “🎛️ Control”:\n"
            "  - Status pills (FreeLLM online, Swarm state, FreeLLM service), Swarm interval,\n"
            "    last exit code, button “🔄 Reload data”.\n"
            "Background: launchd starts the Swarm hourly, FreeLLM runs permanently locally\n"
            "on 127.0.0.1:3001. Dry-Run and live run use the same lockfile."
        ),
        # --- Sommelier quick questions (EN) ---
        "sommelier.quick.approval_workflow.label": "How do I check & approve a proposal?",
        "sommelier.quick.approval_workflow.prompt": (
            "Explain to me, friendly and step by step, how I check and approve "
            "an open proposal."
        ),
        "sommelier.quick.automation.label": "Dry-Run vs. 1 Improvement — what happens?",
        "sommelier.quick.automation.prompt": (
            "Explain me the difference between 'Start Dry-Run' and "
            "'Run 1 Improvement' on the overview and when I should use which."
        ),
        "sommelier.quick.rls_migration.label": "Safely check RLS migration",
        "sommelier.quick.rls_migration.prompt": (
            "How do I safely check an RLS migration from an approval proposal "
            "before I approve it?"
        ),
        "sommelier.quick.logs.label": "Where do I find logs & what do they say?",
        "sommelier.quick.logs.prompt": (
            "Where do I find the logs in the dashboard and how do I recognize whether "
            "the last Swarm run was successful?"
        ),
        "sommelier.quick.tech_architecture.label": "Techstack & architecture (Agent Factory, Zero Pain)",
        "sommelier.quick.tech_architecture.prompt": (
            "Explain me for a mentor the techstack and architecture of the project "
            "— including Agent Factory, Zero Pain and the active 24/7 Swarm. "
            "Name the most important file paths."
        ),
        "sommelier.quick.projects_integrations.label": "Projects & connections",
        "sommelier.quick.projects_integrations.prompt": (
            "Which projects and integrations exist (e.g. Banking, "
            "GitHub/Knowledge Harvester, YouTube/NoteGPT, FreeLLM, Supabase, "
            "GitHub, Telegram)? Name paths and what is active."
        ),
        "sommelier.quick.dashboards_sommelier.label": "Dashboards & where the Sommelier lives",
        "sommelier.quick.dashboards_sommelier.prompt": (
            "Which dashboards exist, which are running and what is their state? "
            "And where do I find you, the Master Sommelier, in the project "
            "as file and path?"
        ),
        # --- Sommelier quick questions dynamic (EN) ---
        "sommelier.quick.pending_overview.label": "{n} open approval(s): what first?",
        "sommelier.quick.pending_overview.prompt": (
            "Which open approvals are there right now and which proposal "
            "should I check first? Briefly justify."
        ),
        "sommelier.quick.failed_run.label": "Last run not successful — what to do?",
        "sommelier.quick.failed_run.prompt": (
            "Why was the last Swarm run not successful and what should I do next?"
        ),
        "sommelier.quick.last_run.label": "What happened in the last run?",
        "sommelier.quick.last_run.prompt": (
            "Briefly summarize what happened in the last Swarm run "
            "and what that means for me."
        ),
        # --- Sommelier state summary (EN) ---
        "sommelier.state.last_run": (
            "Last Swarm run: status={status}, started={started}, "
            "opportunities={opportunities}, implemented={improvements}, duration={duration}s"
        ),
        "sommelier.state.freellm": "FreeLLM according to last run: {reachable}",
        "sommelier.state.freellm_reachable": "reachable",
        "sommelier.state.freellm_unreachable": "not reachable",
        "sommelier.state.approvals": (
            "Approvals: pending={pending}, approved={approved}, rejected={rejected}, "
            "executed={executed}, failed={failed}"
        ),
        "sommelier.state.pending_header": "Open proposals (pending):",
        "sommelier.state.pending_item": "- id={id} | {title}{files}",
        "sommelier.state.pending_none": "Open proposals (pending): none",
        "sommelier.state.pending_file": " | File: {files}",
        "sommelier.state.recent_header": "Recently executed proposals:",
        "sommelier.state.recent_item": "- {status}: {title} (on {at})",
        "sommelier.state.migrations": "Existing migrations: {files}",
        "sommelier.state.migrations_none": "none",
        # --- Sommelier user-prompt section headers (EN) ---
        "sommelier.state.system_state": "Current system state",
        "sommelier.state.environment_status": "Live environment status (read-only)",
        "sommelier.state.chat_history": "Chat history so far",
        "sommelier.state.user_question": "Current question",
        # --- Sommelier history format (EN) ---
        "sommelier.history.no_history": "(none yet)",
        "sommelier.history.user": "User",
        "sommelier.history.assistant": "Assistant",
        # --- Sommelier local fallback (EN) ---
        "sommelier.fallback.header": "🔌 **Offline mode (without FreeLLM)**",
        "sommelier.fallback.body": (
            "The following answer was compiled from the curated project knowledge and "
            "the read-only live environment status, without an LLM call."
        ),
        "sommelier.fallback.summary_header": "### Short answer",
        "sommelier.fallback.topics_header": "### Relevant points from project knowledge",
        "sommelier.fallback.boundary_note": (
            "Scope note: parts of the project are prototypes/vision (e.g. older "
            "auto-healing/frontend modules); the live status below is only valid "
            "for the check timestamp shown."
        ),
        "sommelier.fallback.env_header": "### Live environment status (read-only)",
        "sommelier.fallback.hint": (
            "Hint: In offline mode the Sommelier cannot suggest page actions and cannot "
            "generate new facts. FreeLLM did not answer in time or returned an error "
            "(e.g. timeout, overload or 502) – API keys are not necessarily used up. "
            "Repeat the question later for a formulated LLM answer."
        ),
        "sommelier.fallback.error": (
            "There was an error answering the question. The error was logged in the chat log."
        ),
        # --- misc ---
        "misc.label_knowledge": "Knowledge",
        "misc.label_environment": "Environment",
        # --- Advisor prompt / instructions (EN) ---
        "advisor.system_prompt": (
            "You are a critical technical reviewer for a software team.\n"
            "You receive an automatically generated improvement proposal from a Swarm agent\n"
            "and the relevant project context. Your task is advice, NOT execution and\n"
            "NOT automatic approval.\n\n"
            "Rules:\n"
            "- Answer in English, concise and concrete.\n"
            "- First check whether the proposal actually solves the described problem.\n"
            "- If the proposal is unsuitable or generic, say so clearly.\n"
            "- Do not invent files/facts; use the provided context.\n"
            "- If needed, suggest a better, concrete alternative including test steps.\n"
            "- Mark code/drafts as preview and point out that a human must review\n"
            "  and apply them."
        ),
        "advisor.instr.evaluate": (
            "Evaluate this proposal. Clearly say whether it should be approved or "
            "rejected, and justify it. Name risks and what is missing."
        ),
        "advisor.instr.alternative": (
            "Develop 2–3 better, concrete alternatives to the proposed code. "
            "If it concerns RLS/Supabase, sketch suitable SQL policies/migrations "
            "and necessary tests."
        ),
        "advisor.instr.preview": (
            "Generate a concrete preview of the best solution as a code block "
            "(e.g. SQL migration or diff), without executing it. Mark it "
            "explicitly as a draft that must be reviewed by a human."
        ),
        "advisor.instr.custom_default": "Answer the following question about the proposal:",
        "advisor.instr.custom_suffix": "Proposal and context:",
        # --- dashboard extras (sidebar/header/tabs/qna/outcomes) ---
        "sidebar.freellm_chat_failed": "FreeLLM online (Chat ⚠️ failed)",
        "sidebar.freellm_chat_untested": "FreeLLM online (Chat untested)",
        "sidebar.ultron_gateway_pill": "Ultron gateway: {state}",
        "sidebar.online": "online",
        "sidebar.offline": "offline",
        "sidebar.open_ultron": "🤖 Open Ultron & ask the Mentor",
        "sidebar.open_operator_chat": "💬 Operator chat & command legend",
        "sidebar.recent_questions": "🗂️ Recent Mentor/Ultron questions",
        "sidebar.no_questions": "No questions logged yet.",
        "sidebar.source_mentor_chat": "Mentor chat",
        "sidebar.source_ultron_gateway": "Ultron gateway",
        "sidebar.q_label": "**Q:** {text}",
        "sidebar.a_label": "A: {text}",
        "metric.freellm_chat_error": "🟡 chat error",
        "metric.freellm_ping_untested": "🟡 ping ok · chat untested",
        "tabs.overview": "📊 Overview",
        "tabs.masterschool": "Masterschool",
        "tabs.approvals": "📋 Approvals ({n})",
        "tabs.advisor": "🧠 Advisor",
        "tabs.sommelier": "🍷 Sommelier",
        "tabs.history": "📜 History & Logs",
        "tabs.nav_approvals": "📋 Approvals",
        "qna.title": "### 🧪 QnA Eval",
        "qna.caption": "Golden QnA coverage: prompt-only runs deterministically in the hourly Swarm cycle; live tests against the Ultron gateway run manually.",
        "qna.prompt_title": "**Prompt-only (automatic)**",
        "qna.live_title": "**Live (gateway, manual)**",
        "qna.coverage": "Coverage",
        "qna.cases": "{passed}/{total} cases",
        "qna.meta": "{timestamp} · {duration} ms · mode: {mode}",
        "qna.low_gap": "Coverage gaps: {names}",
        "qna.threshold_missed": "threshold not met",
        "qna.all_prompt_covered": "All golden cases covered.",
        "qna.all_live_passed": "All live cases passed.",
        "qna.prompt_cases_toggle": "Show prompt cases",
        "qna.live_cases_toggle": "Show live cases",
        "qna.no_prompt": "No prompt eval run stored yet.",
        "qna.no_live": "No live eval run stored yet.",
        "qna.col_case": "Case",
        "qna.col_passed": "Passed",
        "qna.col_score": "Score",
        "qna.col_gaps": "Gaps",
        "qna.col_latency": "Latency (ms)",
        "qna.delta_caption": "Δ vs. previous run: {delta:+.1f} pp (previous {prev} %) · {ts}",
        "qna.regression_warning": "Regression detected",
        "qna.regression_none": " (score dropped)",
        "qna.chart_coverage": "Coverage %",
        "outcome.title": "### 🔁 Outcome Tracking",
        "outcome.suppressed": "{n} suppressed",
        "outcome.dampened": "{n} dampened",
        "outcome.priorities": "{n} priorities adjusted",
        "outcome.caption": "Learning loop: human feedback filters new proposals, and executed proposals are measured against their baseline after 24 h / 7 d.",
        "outcome.last_run_suffix": " Last run: {parts}.",
        "outcome.no_items": "No executed proposals with an outcome baseline yet.",
        "outcome.col_proposal": "Proposal",
        "outcome.col_executed": "Executed",
        "outcome.col_latest": "Latest result",
        "outcome.col_deltas": "Deltas",
        "outcome.regressed": "Regressed proposals: {names}",
        "emergence.title": "### 🧬 Emergence Layer (Registry & Stigmergy)",
        "emergence.caption": "One entry point (Unified Orchestrator), registered roles and shared environment markers (stigmergy) that carry outcome signals across runs.",
        "emergence.registry_title": "Agent Registry",
        "emergence.registry_caption": "{n} roles · snapshot {at}",
        "emergence.registry_toggle": "Show registry table",
        "emergence.no_registry": "No registry snapshot yet — written on the next swarm cycle.",
        "emergence.markers_title": "Active Stigmergy Markers",
        "emergence.markers_caption": "{n} active markers (strength/decay) — derived from outcome checks.",
        "emergence.no_markers": "No active markers yet — outcome signals appear after 24 h/7 d checks or manual deposits.",
        "emergence.col_id": "ID",
        "emergence.col_role": "Role",
        "emergence.col_layer": "Layer",
        "emergence.col_capabilities": "Capabilities",
        "emergence.col_approval": "Approval required",
        "emergence.col_kind": "Kind",
        "emergence.col_key": "Key",
        "emergence.col_strength": "Strength",
        "emergence.col_value": "Signal",
        "emergence.col_source": "Source",
        "emergence.col_updated": "Updated",
        "services.title": "### 🗂️ Services & Ports (Project Library, read-only)",
        "services.caption": "Curated catalog from `operator_ultron/core/project_library.json`; status via local health endpoints. Buttons open the local URL in the browser.",
        "services.empty": "No service catalog found.",
        "services.col_name": "Service",
        "services.col_kind": "Kind",
        "services.col_status": "Status",
        "services.col_url": "URL",
        "services.col_description": "Description",
        "services.online": "🟢 online",
        "services.offline": "⚪ offline",
        "services.neutral": "—",
        "opp.col_type": "Type",
        "opp.col_description": "Description",
        "opp.col_confidence": "Confidence",
        "opp.col_time_saved": "Time saved (min)",
        "overview.pool_title": "#### ⚡ Pool activity (local, read-only)",
        "overview.pool_caption": "{models} models reachable via /v1/models · {enabled} enabled in DB · {cooldowns} in rate-limit cooldown · 15 min: {ok} ok / {err} errors · last call: {status} ({at})",
        "overview.col_agent": "Agent",
        "overview.col_primary_model": "Primary model",
        "overview.col_provider": "Provider",
        "overview.col_fallbacks": "Fallbacks",
        "overview.col_task_types": "Task types",
        "overview.specialties_theme": "Topic",
        "overview.specialties_desc": "Description",
        "overview.specialties_deepseek_topic": "DeepSeek",
        "overview.specialties_deepseek_desc": "Available in the FreeLLM proxy (`platform: 'deepseek'`, `api.deepseek.com/v1`; also `deepseek/deepseek-v3.1:free` via OpenRouter). Not actively used in the current agent model mapping.",
        "overview.specialties_grok_topic": "Grok vs. Groq",
        "overview.specialties_grok_desc": "`GrokAPIClient` in the AgentFactory uses **Groq** (`llama-3.3-70b-versatile`), not xAI Grok. xAI Grok lives separately in `src/ai/xai_interface.py`.",
        "overview.specialties_collision_topic": "Provider model collision (fixed)",
        "overview.specialties_collision_desc": "FreeLLM model names are no longer sent to Groq (404) and Groq-native models are no longer sent to FreeLLM (400 model_not_found). Routing is now provider-aware (`src/ai/model_routing.py`).",
        "overview.freellm_models_unavailable": "FreeLLM is reachable, but the model catalog requires authentication (/api/models with requireAuth). Not publicly viewable.",
        "approvals.eval_info": "Short confirmation: a single OK is enough — the next Swarm run acknowledges the approval.",
        "approvals.mentor_info": "Mentor code proposal — never executed automatically. \"Approve\" means manually review and adopt; \"Reject\" with feedback is fine too.",
        "approvals.expander_details": " Details",
        "approvals.expander_code": " Show code",
        "approvals.expander_files": " Description & planned changes",
        "approvals.mentor_meta": "Language: {language} · File: {file}",
        "approvals.approve_ok": "✅ OK",
        "approvals.approve_run_ok": "🚀 OK & execute",
        "advisor.select": "Select proposal",
        "advisor.pattern": "**Pattern:** {pattern}",
        "age.seconds": "{n}s ago",
        "age.minutes": "{n} min ago",
        "age.hours": "{h} h {m} min ago",
        "preview.verdict_add_exists": "⚠️ File already exists — executor will not overwrite it",
        "preview.verdict_add_new": "🆕 New file would be created",
        "preview.verdict_modify_exists": "✏️ Existing file would be updated",
        "preview.verdict_modify_missing": "⚠️ Target file does not exist — modify would apply nothing",
        "preview.verdict_action": "Action: {action}",
        "preview.no_path": "(no path)",
        "preview.read_error": "(could not be read: {error})",
        "preview.empty": "(empty)",
        "preview.no_code": "(no code)",
        "sommelier.pill_freellm_online": "FreeLLM online",
        "sommelier.pill_freellm_offline": "FreeLLM offline",
        "sommelier.pill_open_approvals": "{n} open approval(s)",
        "sommelier.pill_last_run": "Last run: {status}",
        "sommelier.pill_executed": "{n} executed",
        "history.col_started": "Started",
        "history.col_status": "Status",
        "history.col_opportunities": "Opportunities",
        "history.col_implemented": "Implemented",
        "history.col_duration": "Duration (s)",
        "history.col_freellm": "FreeLLM",
        "history.col_advisory": "Advisory",
        "masterschool.title": "Masterschool — Goals & Progress",
        "masterschool.no_data": "No progress data found at `data/masterschool_progress.json`. Run `python -m scripts.masterschool.progress` first.",
        "masterschool.stale_warning": "Progress data is {hours} h old — please rerun `python -m scripts.masterschool.progress`.",
        "masterschool.metric_program": "Program",
        "masterschool.metric_progress": "Overall progress",
        "masterschool.metric_done": "Lessons done",
        "masterschool.metric_updated": "Data updated",
        "masterschool.goal_title": "Goal status",
        "masterschool.next_title": "Next step",
        "masterschool.next_none": "All available sprints are completed.",
        "masterschool.next_unit": "Unit: {unit}",
        "masterschool.next_sprint": "Sprint: {sprint}",
        "masterschool.next_remaining": "{remaining} of {total} lessons remaining ({percent}% done)",
        "masterschool.units_title": "Learning goals by unit & sprint",
        "masterschool.col_unit": "Unit",
        "masterschool.col_status": "Status",
        "masterschool.col_progress": "Progress",
        "masterschool.col_remaining": "Remaining",
        "masterschool.col_sprint": "Sprint",
        "masterschool.col_lessons": "Lessons",
        "masterschool.status_done": "done",
        "masterschool.status_open": "open",
        "masterschool.status_active": "active",
        "masterschool.status_locked": "locked",
        "masterschool.session_title": "Session & freshness",
        "masterschool.session_fresh": "Session state is fresh ({days}-day policy)",
        "masterschool.session_stale": "Session state is stale ({hours} h old, max {days} days) — renew login",
        "masterschool.session_missing": "No session state found — run login first",
        "masterschool.activity_title": "Activity & learning traces",
        "masterschool.activity_none": "No lesson runs logged yet.",
        "masterschool.activity_lessons": "{n} lesson runs logged",
        "masterschool.activity_latest": "Latest run: {time} (unit {unit}, {percent}%)",
        "masterschool.insights": "{n} learning note file(s), latest: {latest}",
        "masterschool.commands_title": "Terminal commands",
        "masterschool.commands_caption": "Execution stays in the terminal; this dashboard only reads local data.",
        "masterschool.vision_title": "Local visual diagnosis",
        "masterschool.vision_caption": "Screenshot is processed locally only — no copy, no Supabase/vector write.",
        "masterschool.vision_path": "Local screenshot path",
        "masterschool.vision_upload": "Or upload a screenshot (local only, temporary)",
        "masterschool.vision_button": "Check locally",
        "masterschool.vision_no_input": "Enter a path or choose a screenshot.",
        "masterschool.vision_error": "Visual check failed: {error}",
        "masterschool.vision_state": "Detected state: {state} (confidence {confidence})",
        "masterschool.vision_facts": "Evidence: {evidence}",
        "masterschool.vision_storage": "Storage: {storage}",
        "masterschool.vision_storage_format": "Screenshot: {screenshots} · Supabase: {supabase} · Vector: {vector}",
        "masterschool.vision_storage_local": "local only (caller path, no copy)",
        "masterschool.vision_storage_memory": "in memory only (max. 16 entries)",
        "masterschool.vision_storage_never": "never written",
        "masterschool.col_verified": "Verified",
        "masterschool.session_title": "Session & freshness",
        "masterschool.vision_ocr": "OCR excerpt",
        "history.no_data": "no run",
    },
}
