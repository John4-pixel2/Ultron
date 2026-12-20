"""Ultron HTTP Gateway — lokale, token-freie Brücke zwischen Dashboard/Mentor und Ultron.

Start:  python gateway.py            (bindet nur 127.0.0.1:8010)
        ULTRON_GATEWAY_PORT=8010 ULTRON_GATEWAY_RPM=30 python gateway.py

Endpunkte:
  GET  /          Mentor-Portal (Willkommensseite + Login, AGB-Zustimmung)
  GET  /agb       Nutzungsbedingungen & Datenschutzhinweise
  GET  /feedback  Transparenzseite: wie Mentor-Feedback einfließt (DE/EN)
  GET  /mentor/code   Formular für Mentor-Codevorschläge (Session-Cookie)
  POST /mentor/code   Codevorschlag einreichen (landet als pending in der Freigabe-Queue)
  GET  /mentor    Mentor-Chat (Session-Cookie erforderlich)
  GET  /chat      Mini-Chatseite mit Gateway-Token (Dashboard/Operator)
  GET  /health    {"status": "ok"}
  POST /ask       {"question": "..."}  ->  {"answer": "...", "elapsed_ms": 123, "sommelier_consulted": false}
  POST /dialog    wie /ask, fragt vorher die Master-Sommelier-Wissensbasis (1 A2A-Turn, keine LLM-Kosten)
"""
from __future__ import annotations

import hmac
import json
import os
import secrets
import sys
import threading
import time
from collections import defaultdict
from datetime import datetime
from http.cookies import SimpleCookie
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

BASE_DIR = Path(__file__).resolve().parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from core.llm_client import call_unified  # noqa: E402
from mentor_portal import (  # noqa: E402
    LANG_COOKIE,
    SESSION_COOKIE,
    SESSION_TTL_SECONDS,
    authenticate as mentor_authenticate,
    clear_login_failures,
    load_terms,
    login_blocked,
    make_session,
    mentor_display_name,
    note_login_failure,
    normalize_lang,
    record_acceptance,
    render_code_proposal_form,
    render_feedback,
    render_mentor_chat,
    render_terms,
    render_welcome,
    resolve_lang,
    submit_code_proposal as mentor_submit_code_proposal,
    verify_session,
)

HOST = "127.0.0.1"
PORT = int(os.getenv("ULTRON_GATEWAY_PORT", "8010") or "8010")
RPM = int(os.getenv("ULTRON_GATEWAY_RPM", "30") or "30")
MAX_QUESTION_CHARS = 2000

_I18N_TERMS_MISSING = {
    "de": "Nutzungsbedingungen nicht verfügbar",
    "en": "Terms of use not available",
}


def _load_gateway_token() -> str:
    env_token = os.getenv("ULTRON_GATEWAY_TOKEN", "").strip()
    if env_token:
        return env_token
    token_path = BASE_DIR / "config" / "gateway_token"
    try:
        existing = token_path.read_text(encoding="utf-8").strip()
        if existing:
            return existing
    except OSError:
        pass
    token = secrets.token_urlsafe(32)
    try:
        token_path.parent.mkdir(parents=True, exist_ok=True)
        token_path.write_text(token + "\n", encoding="utf-8")
        os.chmod(token_path, 0o600)
    except OSError:
        pass
    return token


GATEWAY_TOKEN = _load_gateway_token()


def _cookie_value(headers, name: str) -> str:
    raw = headers.get("Cookie") or ""
    if not raw:
        return ""
    jar = SimpleCookie()
    try:
        jar.load(raw)
    except Exception:
        return ""
    morsel = jar.get(name)
    return morsel.value if morsel else ""


def _session_user(headers) -> str | None:
    value = _cookie_value(headers, SESSION_COOKIE)
    if not value:
        return None
    return verify_session(value, GATEWAY_TOKEN)

_rate_lock = threading.Lock()
_rate_windows: dict[str, list[float]] = {}


def _check_rate(ip: str) -> tuple[bool, int]:
    if RPM <= 0:
        return True, 0
    now = time.time()
    with _rate_lock:
        state = _rate_windows.get(ip)
        if state is None or now >= state[0] + 60.0:
            state = [now, 0.0]
            _rate_windows[ip] = state
        state[1] += 1
        if state[1] > RPM:
            return False, max(1, int(state[0] + 60.0 - now) + 1)
    return True, 0


_text_cache_lock = threading.Lock()
_text_cache: dict[str, tuple[int, int, str]] = {}


def _read_text_cached(path: Path) -> str:
    """Read a file, reusing the cached text while mtime/size are unchanged."""
    try:
        st = path.stat()
    except OSError:
        return ""
    key = str(path)
    with _text_cache_lock:
        hit = _text_cache.get(key)
        if hit and hit[0] == st.st_mtime_ns and hit[1] == st.st_size:
            return hit[2]
    try:
        text = path.read_text(encoding="utf-8")
    except OSError:
        return ""
    with _text_cache_lock:
        _text_cache[key] = (st.st_mtime_ns, st.st_size, text)
    return text


def _live_context() -> str:
    """Kurzfaktischer Projektstand (Freigaben, letzter Swarm-Lauf) für treffsicherere Antworten."""
    lines: list[str] = []
    try:
        store = json.loads(_read_text_cached(BASE_DIR.parent / "data" / "swarm_approvals.json") or "{}")
        pending = [v for v in (store.get("items") or {}).values()
                   if isinstance(v, dict) and v.get("status") == "pending"]
        if pending:
            titles = "; ".join(str(p.get("title") or "?")[:60] for p in pending[:6])
            lines.append(f"Offene Freigaben ({len(pending)}): {titles}")
    except Exception:
        pass
    try:
        latest = json.loads(_read_text_cached(BASE_DIR.parent / "logs" / "swarm" / "latest.json") or "{}")
        if isinstance(latest, dict) and latest.get("status"):
            lines.append(f"Letzter Swarm-Lauf: {latest.get('status')} ({latest.get('started_at', '?')})")
    except Exception:
        pass
    return "\n".join(lines)


CONTEXT_DIR = BASE_DIR / "core" / "context"
CONTEXT_MAP_CHARS = 1500
CONTEXT_TOPIC_CHARS = 2000
CONTEXT_MAX_TOPICS = 2
_TOPIC_KEYWORDS = {
    "mentor_portal": ("mentor", "portal", "tailscale", "gateway", "login", "agb", "terms", "cookie",
                      "session", "master ", "ansprache", "einladung", "invite"),
    "swarm_approvals": ("swarm", "approval", "freigabe", "approve", "reject", "confirm", "pending",
                        "proposal", "vorschlag", "zyklus", "cycle", "hud"),
    "auth_supabase": ("auth", "jwt", "cors", "passwort", "password", "supabase", "rls", "backup",
                      "security", "sicherheit", "token", "admin"),
    "llm_language": ("llm", "ollama", "freellm", "429", "cooldown", "tts", "stt", "whisper",
                     "sprache", "voice", "stimme", "fallback", "modell", "language", "english", "russisch"),
    "masterschool": ("masterschool", "lektion", "lesson", "sprint", "hermes", "crewai"),
}


def _select_context_topics(question: str) -> list[str]:
    q = (question or "").lower()
    if not q:
        return []
    scored: list[tuple[int, str]] = []
    for name, keywords in _TOPIC_KEYWORDS.items():
        score = sum(1 for kw in keywords if kw in q)
        if score:
            scored.append((score, name))
    scored.sort(key=lambda item: (-item[0], item[1]))
    return [name for _, name in scored[:CONTEXT_MAX_TOPICS]]


def _context_for_question(question: str) -> tuple[str, list[str]]:
    parts: list[str] = []
    map_text = _read_text_cached(BASE_DIR / "core" / "project_briefing.md").strip()
    if map_text:
        parts.append(map_text[:CONTEXT_MAP_CHARS])
    topics = _select_context_topics(question)
    for name in topics:
        text = _read_text_cached(CONTEXT_DIR / f"{name}.md").strip()
        if text:
            parts.append(text[:CONTEXT_TOPIC_CHARS])
    return "\n\n".join(parts), topics


def _system_prompt(lang: str = "de", mentor_name: str = "", question: str = "") -> str:
    if lang == "en":
        prompt = (
            "You are Ultron, operator and thinking partner of Johannes in the project "
            "'Master Sommelier'. Answer briefly, factually and in English. "
            "Conclusion first, then at most 3 short points. Do not invent numbers or facts "
            "that are not in the context; do not invent project details, systems, locations "
            "or credentials either. If information is missing, say in one sentence that you "
            "have no verified information on it. "
            "You are being asked from the Swarm Control Center (Streamlit) or by a mentor."
        )
    else:
        prompt = (
            "Du bist Ultron, Operator- und SEO-Partner von Johannes im Projekt "
            "'Master Sommelier'. Antworte knapp, sachlich und auf Deutsch. "
            "Erst das Fazit, dann höchstens 3 kurze Punkte. Nenne keine Zahlen und keine "
            "Projektdetails, Systeme, Standorte oder Zugangsdaten, die nicht im Kontext "
            "stehen; wenn dir Daten fehlen, sag in einem Satz, dass dir dazu keine belegte "
            "Information vorliegt. "
            "Du wirst aus dem Swarm-Control-Center (Streamlit) oder von einem Mentor gefragt."
        )
    name = (mentor_name or "").strip()[:60]
    if lang == "en":
        prompt += (
            f"\nYou are talking to your mentor: address them as 'Master {name}'."
            if name else "\nYou are talking to your mentor: address them as 'Master'."
        )
    else:
        prompt += (
            f"\nDu sprichst mit deinem Mentor: Sprich ihn als 'Master {name}' an."
            if name else "\nDu sprichst mit deinem Mentor: Sprich ihn als 'Master' an."
        )
    briefing, _topics = _context_for_question(question)
    if briefing:
        prompt += "\n\nProjekt-Kontext:\n" + briefing
    live = _live_context()
    if live:
        prompt += "\n\nAktueller Stand:\n" + live
    return prompt


def _extract_text(data) -> str:
    if isinstance(data, str):
        return data
    if isinstance(data, dict):
        for key in ("response", "message", "result", "output"):
            val = data.get(key)
            if val:
                return val if isinstance(val, str) else json.dumps(val, ensure_ascii=False, default=str)
    return ""


def _consult_sommelier(question: str) -> str:
    """One A2A turn: asks the Master Sommelier's project knowledge brain."""
    try:
        from core.sommelier_bridge import ask_sommelier

        ok, text, _source = ask_sommelier(question, timeout=20)
        return text.strip()[:1500] if ok else ""
    except Exception:
        return ""


def _log_chat(channel: str, question: str, answer: str, elapsed_ms: int, consulted: bool, client: str) -> None:
    """Append every gateway Q/A to logs/ultron/gateway_chat.jsonl (visible in the dashboard)."""
    try:
        path = BASE_DIR.parent / "logs" / "ultron" / "gateway_chat.jsonl"
        path.parent.mkdir(parents=True, exist_ok=True)
        rec = {
            "timestamp": datetime.now().isoformat(timespec="seconds"),
            "channel": channel,
            "client": client,
            "question": question,
            "answer": answer,
            "elapsed_ms": elapsed_ms,
            "sommelier_consulted": consulted,
        }
        with path.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(rec, ensure_ascii=False) + "\n")
    except Exception:
        pass


_PROJECT_QUESTION_HINTS = (
    "projekt", "project", "master sommelier", "sommelier", "mentor", "portal",
    "login", "passwort", "password", "token", "swarm", "freigabe", "approval",
    "dashboard", "supabase", "rls", "fastapi", "gateway", "backend", "ollama",
    "freellm", "qna", "eval", "pytest", "unittest", "test", "tests", "code",
    "datei", "file", "repo", "git", "branch", "commit", "deploy", "ultron",
    "hud", "tool", "tools", "tailscale", "agb", "terms", "architektur",
    "architecture", "docs", "doku", "modul", "module",
)


def _looks_like_project_question(question: str) -> bool:
    """True when the question is about the project and needs the Sommelier KB."""
    low = (question or "").lower()
    return any(hint in low for hint in _PROJECT_QUESTION_HINTS)


def ask_ultron(question: str, with_sommelier: bool = False, mentor_name: str = "", lang: str = "de") -> tuple[str, int, bool]:
    t0 = time.time()
    system = _system_prompt(lang=lang or "de", mentor_name=mentor_name, question=question)
    consulted = False
    # Project questions always consult the Master Sommelier knowledge base, even
    # without the checkbox — that is the single source of truth for project facts.
    if with_sommelier or _looks_like_project_question(question):
        kb = _consult_sommelier(question)
        if kb:
            consulted = True
            system += (
                "\n\nAussage des Master Sommelier (Projekt-Wissensbasis):\n"
                + kb
                + "\nNutze sie, wenn passend; erfinde nichts hinzu. Wenn die Frage darin "
                  "nicht beantwortet wird, sage das klar statt zu spekulieren."
            )
    res = call_unified(question, system=system, timeout=45)
    answer = (res.get("content") or "").strip()
    return answer, int((time.time() - t0) * 1000), consulted


_PAGE = """<!doctype html>
<html lang="de"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Ultron — Operator Gateway</title>
<style>
  body{margin:0;min-height:100vh;background:radial-gradient(circle at 20% 0%,#1b1030,#080810 60%);
       color:#e8e8f0;font-family:ui-monospace,Menlo,monospace;display:flex;justify-content:center}
  main{width:min(1220px,96vw);padding:28px 16px 60px}
  h1{font-weight:600;letter-spacing:.04em;color:#c9a7ff;margin-top:0}
  .wrap{display:grid;grid-template-columns:minmax(0,1fr) minmax(260px,340px);gap:18px;align-items:start}
  #log{border:1px solid #33244d;border-radius:10px;padding:14px;min-height:180px;white-space:pre-wrap;
       background:#0d0a16cc;margin-bottom:12px}
  .me{color:#7fd7ff}.bot{color:#d8c7ff}.meta{color:#6b6285;font-size:11px}
  form{display:flex;flex-wrap:wrap;gap:8px;align-items:center}
  input{flex:1 1 180px;padding:10px;border-radius:8px;border:1px solid #33244d;background:#120e1d;color:#eee}
  input[type=checkbox]{flex:0}
  label{font-size:12px;color:#9f97b5;white-space:nowrap}
  button{padding:10px 16px;border-radius:8px;border:0;background:#7a4dff;color:#fff;cursor:pointer}
  .hint{font-size:11px;color:#6b6285;margin:10px 0 0;line-height:1.5}
  .legend{border:1px solid #33244d;border-radius:10px;padding:14px;background:#0d0a16cc;
          position:sticky;top:16px;max-height:calc(100vh - 32px);overflow:auto;font-size:12px;line-height:1.55}
  .legend h2{font-size:13px;letter-spacing:.04em;color:#c9a7ff;margin:0 0 6px}
  .legend .sub{font-size:11px;color:#6b6285;margin:0 0 10px;line-height:1.5}
  .legend details{border-top:1px solid #2a1e3f;padding:8px 0}
  .legend summary{cursor:pointer;color:#d8c7ff;font-weight:600;outline:none}
  .legend ul{margin:6px 0 0;padding-left:16px}
  .legend li{margin:5px 0;color:#b9b0cc}
  .legend code{color:#7fd7ff;background:#151020;border:1px solid #2a1e3f;border-radius:4px;padding:1px 5px;font-size:11px}
  .legend .say{color:#e8e8f0}
  @media(max-width:880px){
    .wrap{grid-template-columns:1fr}
    .legend{position:static;max-height:none}
  }
</style></head><body><main>
<div class="wrap">
<section class="chat">
<h1>ULTRON · Operator Gateway</h1>
<div id="log"></div>
<form id="f"><input id="tk" type="password" placeholder="Gateway-Token" autocomplete="off" style="flex:0 0 170px"><input id="q" placeholder="Frage an Ultron…" autocomplete="off">
<label><input type="checkbox" id="sm"> Master Sommelier befragen</label><button>Fragen</button></form>
<p class="hint">Read-only Q&amp;A: Dieser Chat beantwortet Fragen und führt keine HUD-/Shell-Befehle aus. Keine Tokens oder Passwörter eingeben.</p>
</section>
<aside class="legend" aria-label="Befehlslegende Ultron">
<h2>Befehlslegende</h2>
<p class="sub">Welchen Modus / welche Funktion du mit welcher Eingabe aktivierst.</p>
<details open><summary>💬 In diesem Chat (Gateway)</summary>
<ul>
<li><span class="say">Frage eintippen</span> → Standardfrage (intern <code>/ask</code>): Antwort aus Projekt-Map + passenden Themen.</li>
<li><span class="say">Häkchen „Master Sommelier befragen“</span> → intern <code>/dialog</code>: Master Sommelier wird zusätzlich befragt.</li>
</ul>
</details>
<details><summary>🖥️ Ultron HUD (sprechen / tippen)</summary>
<ul>
<li><span class="say">„Hey Jarvis“</span> → Wake-Word, nur wenn <code>🎙 WAKE WORD: ON</code>; schläft nach 2 Min Stille. Buttons <code>😴 SLEEP NOW</code> / <code>👂 WAKE NOW</code>.</li>
<li><span class="say">„Frag den Master Sommelier …“</span> → Projektwissen (Tool <code>sommelier_ask</code>).</li>
<li><span class="say">„Erstelle einen Swarm für …“</span>, <span class="say">„/swarm …“</span>, <span class="say">„/ask Sommelier …“</span> → Tool <code>sommelier_swarm</code>.</li>
<li><span class="say">„Zeig offene Freigaben“</span>, <span class="say">„Genehmige/Lehne ab &lt;ID oder Titel&gt;“</span> → Freigaben; Ausführung nur mit HUD-Bestätigung.</li>
<li><span class="say">„Coding-Modus“</span>, <span class="say">„Gaming-Modus“</span>, <span class="say">„Study-/Research-Modus“</span>, <span class="say">„Cyber-Audit-Modus“</span>, <span class="say">„Chill-Modus“</span>, <span class="say">„Video-Editing-Setup“</span> → Workspace-Matrix.</li>
<li><span class="say">„Protocol lockdown / code / cinema / gaming / night“</span> → Makro-Protokolle (<code>macro_protocol</code>).</li>
<li><span class="say">„Prüf, ob Master Sommelier, FreeLLM und Ollama laufen“</span> → Backend-Status (<code>sommelier_backend_status</code>).</li>
<li>Alle weiteren Tools (Browser, Shell, Dateien, System, Netzwerk …) per natürlicher Sprache; destruktive Schritte fragen im HUD nach.</li>
</ul>
</details>
<details><summary>📱 Telegram (Remote)</summary>
<ul>
<li><code>/help</code> <code>/status</code> <code>/screen</code> <code>/camera</code> <code>/lock</code> <code>/speed</code> <code>/network</code></li>
<li><code>/purge</code> → Bestätigung im HUD erforderlich; <code>/protocol &lt;name&gt;</code> (lockdown, code, gaming, night), <code>/sfx &lt;sound&gt;</code></li>
<li>Alternativ jeder natürliche Befehl (z. B. „Öffne Chrome und suche …“).</li>
</ul>
</details>
<details><summary>🧰 Tool-Katalog — God-Tier &amp; Workspace</summary>
<ul>
<li><code>self_evolution</code> — „Erstelle ein neues Tool für …“ (Code wird erzeugt, geprüft und hot-geloadet; Bestätigung)</li>
<li><code>chronos_predictive</code> — „Status-Briefing“ / „Overdrive-Modus“ (Kontext, Gaming/Render-Boost, Müdigkeits-Watchdog)</li>
<li><code>gesture_control</code> — „Aktiviere Gestensteuerung“ (OpenCV-Handtracking: start/stop/status)</li>
<li><code>cerebro_memory</code> — „Erinnere dich an …“ / „Recall …“ (semantischer Wissensgraph)</li>
<li><code>iot_overlord</code> — „Raumlicht auf Crimson / Cyan / Amber / Stealth / Daylight“</li>
<li><code>voice_matrix</code> — „Teste die Ultron-Stimme“ / „Voice-Warp auf 70 %“</li>
<li><code>workspace_matrix</code> — „Coding-Modus“, „Gaming-Modus“, „Study-/Research-Modus“, „Cyber-Audit-Modus“, „Chill-Modus“, „Video-Editing-Setup“</li>
<li><code>war_room</code> — „War-Room-Layout auf allen Monitoren“</li>
<li><code>desktop_control</code> — „Desktop aufräumen“ / „Wallpaper setzen“ / „Desktop-Statistik“</li>
<li><code>macro_protocol</code> — „Protocol lockdown / stealth / code / focus / cinema / media / gaming / boost / night / sleep“ (eigene Protokolle möglich)</li>
</ul>
</details>
<details><summary>🛡️ Cyber, Sentry &amp; Defense</summary>
<ul>
<li><code>network_auditor</code> — „Netzwerk-Audit: offene Ports, Verbindungen, SSL/TLS, DNS“</li>
<li><code>network_scanner</code> — „LAN scannen“ / „Speedtest“ / „Wi-Fi-Diagnose“</li>
<li><code>airspace_sentinel</code> — „Bluetooth-Geräte in der Nähe scannen“</li>
<li><code>sentry_protocol</code> — „Sentry aktivieren“ (Webcam-Bewegung, Warnungen, Telegram-Alert) / status/disarm</li>
<li><code>biometric_sentinel</code> — „Gesicht verifizieren“ / „Face ID enroll“ (Intruder-Lockout)</li>
<li><code>purge_protocol</code> — „Temp-Dateien prüfen/löschen“ (scan = read-only, purge = Bestätigung)</li>
</ul>
</details>
<details><summary>🖱️ Automation, Shell &amp; System</summary>
<ul>
<li><code>ghost_pilot</code> — „Ghost Pilot: klicke/tippe …“ (autonome Maus/Tastatur)</li>
<li><code>computer_control</code> — „Klicke …“, „Tippe …“, „Screenshot“, „Hotkey …“</li>
<li><code>computer_settings</code> — „Lautstärke auf 50 %“, „Helligkeit …“, „WLAN an/aus“, „Fenster …“</li>
<li><code>system_command</code> — „Führe Befehl aus: …“ (Shell/PowerShell/Bash; immer HUD-Bestätigung)</li>
<li><code>system_utility</code> — „Sperre den Mac“, „Battery-Status“, „Netzwerk-IP“, „Recycle Bin leeren“</li>
<li><code>process_manager</code> — „Zeig laufende Prozesse“ / „Beende App …“</li>
<li><code>clipboard_control</code> — „Was ist in der Zwischenablage?“ / „Kopiere …“ / „Leere Clipboard“</li>
</ul>
</details>
<details><summary>🧑‍💻 DevOps, Code, Test &amp; QnA</summary>
<ul>
<li><code>sommelier_ask</code> — „Frag den Master Sommelier …“ (Pflicht zuerst bei Projekt-/QnA-/Test-/Doku-Fragen)</li>
<li><code>sommelier_swarm</code> — „Erstelle einen Swarm für …“, „/swarm …“, „/ask Sommelier …“ (Bestätigung)</li>
<li><code>sommelier_backend_status</code> — „Laufen Master Sommelier, FreeLLM und Ollama?“</li>
<li><code>sommelier_approval</code> — „Zeig offene Freigaben“ / „Genehmige &lt;ID/Titel&gt;“ / „Lehne ab …“ (HUD-Bestätigung)</li>
<li><code>code_helper</code> — „Erkläre/optimiere Datei …“, „Repariere Fehler …“, „Führe Code aus“</li>
<li><code>dev_agent</code> — „Baue ein Projekt für …“ (mehrere Dateien, Deps, Tests; Bestätigung)</li>
<li><code>git_sentinel</code> — „Git-Status/Diff“, „Commit …“, „Push …“ (Deploy nur nach Bestätigung)</li>
<li><code>workspace_recall</code> — „Recherchiere frühere Befehle/Notizen/Code-Snippets“</li>
<li><code>cloud_watchtower</code> — „Prüf Server/Endpoints/GitHub-Status“</li>
<li><code>reminder</code> / <code>quick_timer</code> — „Erinnere mich in 10 Min an …“ / „Timer 5 Minuten“</li>
</ul>
</details>
<details><summary>🌐 Web, Research &amp; Travel</summary>
<ul>
<li><code>web_search</code> — „Suche im Web nach …“ / „News zu …“</li>
<li><code>browser_control</code> — „Öffne URL …“, „Klicke …“, „Fülle Formular …“, „Screenshot der Seite“</li>
<li><code>web_autopilot</code> — „Recherchiere/vergleiche … im Browser“ (mehrstufig autonom)</li>
<li><code>bounty_hunter</code> — „Überwache Preis für …“</li>
<li><code>flight_finder</code> — „Finde Flüge von … nach …“</li>
<li><code>drone_swarm</code> — „Starte Drohnenschwarm für Recherche zu …“ (parallele Sub-Agenten)</li>
<li><code>weather_report</code> — „Wie ist das Wetter in …?“</li>
</ul>
</details>
<details><summary>👁️ Vision, Audio, Media &amp; Mobil</summary>
<ul>
<li><code>screen_mind_read</code> / <code>optical_hud</code> — „Lies meinen Bildschirm“ / „Analysiere den Fehler im aktiven Fenster“</li>
<li><code>omni_telepathy</code> — „Phone-Status“ / „Clipboard synchronisieren“</li>
<li><code>audio_matrix</code> — „Spiel SFX repulsor / alarm / bass_drop / sonar“</li>
<li><code>media_controller</code> — „Play/Pause/Next/Volume“</li>
<li><code>video_player</code> / <code>youtube_video</code> — „Spiel Video …“ / „Spiel YouTube-Video …“</li>
<li><code>meeting_scribe</code> — „Meeting aufzeichnen“ / „Stopp und Debrief“</li>
<li><code>android_bridge</code> — „Android-Geräte prüfen“ / „Screenshot/Mirror“</li>
<li><code>send_message</code> — „Schick WhatsApp/Telegram an …“ (Bestätigung)</li>
<li><code>open_app</code> — „Öffne App …“</li>
<li><code>file_controller</code> / <code>file_processor</code> — „Liste/verschiebe/kopiere Dateien“ (delete mit Bestätigung) / „Fasse PDF/Word zusammen“</li>
<li><code>game_updater</code> — „Prüfe Steam/Epic-Updates“ (Install/Update mit Bestätigung)</li>
</ul>
</details>
<details><summary>🔐 Sicherheitsregeln</summary>
<ul>
<li>Ausführung nur über das Tool-Policy-Gate (<code>allow</code>/<code>confirm</code>/<code>deny</code>), Audit in <code>logs/ultron/tool_audit.jsonl</code>.</li>
<li>Tokens, Passwörter und API-Keys nie in Chats oder Logs; Zugangsdaten liegen lokal in <code>operator_ultron/config/</code> (chmod 600, gitignored).</li>
</ul>
</details>
</aside>
</div>
<script>
const log=document.getElementById('log'),f=document.getElementById('f'),q=document.getElementById('q'),sm=document.getElementById('sm'),tk=document.getElementById('tk');
const urlTok=new URLSearchParams(location.search).get('token');
if(urlTok){sessionStorage.setItem('ultron_token',urlTok);history.replaceState(null,'',location.pathname);}
tk.value=sessionStorage.getItem('ultron_token')||'';
tk.addEventListener('change',()=>sessionStorage.setItem('ultron_token',tk.value.trim()));
function add(cls,txt){const d=document.createElement('div');d.className=cls;d.textContent=txt;log.appendChild(d);log.scrollTop=log.scrollHeight}
f.addEventListener('submit',async e=>{e.preventDefault();if(!tk.value.trim()){add('bot','Bitte Gateway-Token eingeben (liegt auf dem Mac in operator_ultron/config/gateway_token).');return;}
const text=q.value.trim();if(!text)return;
sessionStorage.setItem('ultron_token',tk.value.trim());
q.value='';add('me','Du: '+text);add('meta',sm.checked?'Ultron berät sich mit dem Master Sommelier…':'Ultron denkt…');
const pending=log.lastChild;
try{const r=await fetch(sm.checked?'/dialog':'/ask',{method:'POST',headers:{'Content-Type':'application/json','X-Ultron-Token':tk.value.trim()},body:JSON.stringify({question:text})});
if(r.status===401){pending.remove();add('bot','Token ungültig — bitte Gateway-Token prüfen.');return;}
const j=await r.json();pending.remove();add('bot','Ultron: '+(j.answer||j.detail||'keine Antwort'));
add('meta',(j.elapsed_ms?j.elapsed_ms+' ms':'')+(j.sommelier_consulted?' · Sommelier einbezogen':''));}catch(err){pending.remove();add('bot','Fehler: '+err)}});
</script></main></body></html>
"""


class Handler(BaseHTTPRequestHandler):
    server_version = "UltronGateway/1.0"

    def _send(self, status: int, body: bytes, ctype: str, extra: dict | None = None):
        self.send_response(status)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("X-Frame-Options", "DENY")
        self.send_header("Referrer-Policy", "no-referrer")
        for k, v in (extra or {}).items():
            self.send_header(k, v)
        self.end_headers()
        self.wfile.write(body)

    def _json(self, status: int, payload: dict, extra: dict | None = None):
        self._send(status, json.dumps(payload, ensure_ascii=False).encode("utf-8"),
                   "application/json; charset=utf-8", extra)

    def _auth_identity(self, query: dict) -> tuple[str, str] | None:
        supplied = (self.headers.get("X-Ultron-Token") or "").strip()
        if not supplied:
            auth = self.headers.get("Authorization") or ""
            if auth.lower().startswith("bearer "):
                supplied = auth[7:].strip()
        if not supplied:
            supplied = (query.get("token") or [""])[0]
        if supplied and hmac.compare_digest(supplied, GATEWAY_TOKEN):
            return ("token", "")
        user = _session_user(self.headers)
        if user:
            return ("mentor", user)
        return None

    def _session_cookie(self, value: str, max_age: int) -> str:
        parts = [
            f"{SESSION_COOKIE}={value}",
            "Path=/",
            "HttpOnly",
            "SameSite=Strict",
            f"Max-Age={max_age}",
        ]
        if (self.headers.get("X-Forwarded-Proto") or "").lower() == "https":
            parts.append("Secure")
        return "; ".join(parts)

    def _redirect(self, location: str, cookie: str | None = None):
        extra = {"Location": location, "Cache-Control": "no-store"}
        if cookie:
            extra["Set-Cookie"] = cookie
        self._send(303, b"", "text/plain; charset=utf-8", extra)

    def _request_lang(self, explicit: str = "") -> str:
        code = (explicit or "").strip().lower()[:2]
        if code in ("de", "en"):
            return code
        cookie_val = _cookie_value(self.headers, LANG_COOKIE)
        if cookie_val in ("de", "en"):
            return cookie_val
        return resolve_lang("", self.headers.get("Accept-Language", ""))

    def _lang_cookie(self, lang: str) -> str:
        return f"{LANG_COOKIE}={lang}; Path=/; Max-Age=31536000; SameSite=Lax"

    def do_GET(self):
        parsed = urlparse(self.path)
        path = parsed.path
        query = parse_qs(parsed.query)
        explicit_lang = (query.get("lang") or [""])[0]
        lang = self._request_lang(explicit_lang)
        extra = {"Cache-Control": "no-store"}
        if explicit_lang in ("de", "en"):
            extra["Set-Cookie"] = self._lang_cookie(lang)
        user = _session_user(self.headers)
        if path in ("/", "/index.html"):
            error = (query.get("error") or [""])[0]
            display_name = mentor_display_name(user) if user else ""
            self._send(200, render_welcome(user, error, lang, display_name).encode("utf-8"),
                       "text/html; charset=utf-8", extra)
        elif path in ("/agb", "/terms"):
            terms = load_terms(lang)
            if not terms.get("available"):
                self._json(503, {"detail": _I18N_TERMS_MISSING[lang]})
                return
            self._send(200, render_terms(terms, lang).encode("utf-8"), "text/html; charset=utf-8", extra)
        elif path == "/feedback":
            display_name = mentor_display_name(user) if user else ""
            self._send(200, render_feedback(user, lang, display_name).encode("utf-8"),
                       "text/html; charset=utf-8", extra)
        elif path == "/mentor/code":
            if not user:
                self._redirect(f"/?error=login_required&lang={lang}")
                return
            display_name = mentor_display_name(user)
            sent = (query.get("sent") or [""])[0] == "1"
            self._send(
                200,
                render_code_proposal_form(user, lang, display_name, sent=sent).encode("utf-8"),
                "text/html; charset=utf-8",
                extra,
            )
        elif path == "/mentor":
            if not user:
                self._redirect(f"/?error=login_required&lang={lang}")
                return
            display_name = mentor_display_name(user)
            terms = load_terms(lang)
            self._send(200, render_mentor_chat(user, lang, terms, display_name).encode("utf-8"),
                       "text/html; charset=utf-8", extra)
        elif path == "/chat":
            self._send(200, _PAGE.encode("utf-8"), "text/html; charset=utf-8")
        elif path == "/health":
            self._json(200, {"status": "ok", "service": "ultron-gateway", "rpm_limit": RPM})
        else:
            self._json(404, {"detail": "not found"})

    def _handle_code_proposal(self, parsed):
        user = _session_user(self.headers)
        if not user:
            self._redirect("/?error=login_required")
            return
        ip = self.client_address[0]
        allowed, retry_after = _check_rate(ip)
        if not allowed:
            self._json(
                429,
                {"detail": f"Rate limit exceeded ({RPM}/min). Retry in {retry_after}s."},
                {"Retry-After": str(retry_after)},
            )
            return
        explicit_lang = (parse_qs(parsed.query).get("lang") or [""])[0]
        lang = self._request_lang(explicit_lang)
        try:
            length = int(self.headers.get("Content-Length", "0") or "0")
        except ValueError:
            length = 0
        if length <= 0 or length > 30000:
            display_name = mentor_display_name(user)
            body = render_code_proposal_form(
                user, lang, display_name, errors=["code"]
            )
            self._send(400, body.encode("utf-8"), "text/html; charset=utf-8", {"Cache-Control": "no-store"})
            return
        try:
            form = parse_qs(self.rfile.read(length).decode("utf-8"), keep_blank_values=True)
        except Exception:
            body = render_code_proposal_form(user, lang, mentor_display_name(user), errors=["code"])
            self._send(400, body.encode("utf-8"), "text/html; charset=utf-8", {"Cache-Control": "no-store"})
            return
        values = {
            "title": (form.get("title") or [""])[0],
            "language": (form.get("language") or [""])[0],
            "file_path": (form.get("file_path") or [""])[0],
            "description": (form.get("description") or [""])[0],
            "code": (form.get("code") or [""])[0],
            "test_idea": (form.get("test_idea") or [""])[0],
        }
        lang = normalize_lang((form.get("lang") or [lang])[0])
        _proposal_id, errors = mentor_submit_code_proposal(user, values)
        if errors:
            body = render_code_proposal_form(
                user,
                lang,
                mentor_display_name(user),
                values=values,
                errors=errors,
            )
            self._send(400, body.encode("utf-8"), "text/html; charset=utf-8", {"Cache-Control": "no-store"})
            return
        self._redirect(f"/mentor/code?sent=1&lang={lang}")

    def _handle_login(self):
        ip = self.client_address[0]
        try:
            length = int(self.headers.get("Content-Length", "0") or "0")
        except ValueError:
            length = 0
        if length <= 0 or length > 4096:
            self._redirect("/?error=login")
            return
        try:
            form = parse_qs(self.rfile.read(length).decode("utf-8"))
        except Exception:
            self._redirect("/?error=login")
            return
        lang = normalize_lang((form.get("lang") or [""])[0])
        if login_blocked(ip):
            self._redirect(f"/?error=rate&lang={lang}")
            return
        terms = load_terms(lang)
        if not terms.get("available"):
            self._redirect(f"/?error=terms&lang={lang}")
            return
        username = (form.get("username") or [""])[0].strip()
        password = (form.get("password") or [""])[0]
        accepted = (form.get("accept") or [""])[0] == "1"
        if not accepted:
            self._redirect(f"/?error=agb&lang={lang}")
            return
        user = mentor_authenticate(username, password)
        if not user:
            note_login_failure(ip)
            self._redirect(f"/?error=login&lang={lang}")
            return
        clear_login_failures(ip)
        record_acceptance(user, ip, self.headers.get("User-Agent", ""), terms)
        session = make_session(user, GATEWAY_TOKEN)
        self._redirect(f"/mentor?lang={lang}", self._session_cookie(session, SESSION_TTL_SECONDS))

    def do_POST(self):
        parsed = urlparse(self.path)
        if parsed.path == "/mentor/login":
            self._handle_login()
            return
        if parsed.path == "/mentor/code":
            self._handle_code_proposal(parsed)
            return
        if parsed.path == "/mentor/logout":
            lang = self._request_lang("")
            self._redirect(f"/?lang={lang}", self._session_cookie("", 0))
            return
        if parsed.path not in ("/ask", "/dialog"):
            self._json(404, {"detail": "not found"})
            return
        identity = self._auth_identity(parse_qs(parsed.query))
        if identity is None:
            self._json(401, {"detail": "Gateway-Token fehlt oder ungültig (Header X-Ultron-Token)"})
            return
        auth_mode, mentor_user = identity
        with_sommelier = parsed.path == "/dialog"
        ip = self.client_address[0]
        allowed, retry_after = _check_rate(ip)
        if not allowed:
            self._json(429,
                       {"detail": f"Rate limit exceeded ({RPM}/min). Retry in {retry_after}s."},
                       {"Retry-After": str(retry_after)})
            return
        try:
            length = int(self.headers.get("Content-Length", "0") or "0")
        except ValueError:
            length = 0
        if length <= 0 or length > 20000:
            self._json(400, {"detail": "invalid body"})
            return
        try:
            data = json.loads(self.rfile.read(length).decode("utf-8"))
            question = str(data.get("question") or "").strip()[:MAX_QUESTION_CHARS]
            req_lang = str(data.get("lang") or "").strip().lower()[:2]
        except Exception:
            self._json(400, {"detail": "invalid json"})
            return
        if not question:
            self._json(400, {"detail": "question fehlt"})
            return
        mentor_name = ""
        lang = "de"
        if auth_mode == "mentor":
            mentor_name = mentor_display_name(mentor_user)
            lang = self._request_lang(req_lang)
        try:
            answer, elapsed_ms, consulted = ask_ultron(
                question, with_sommelier=with_sommelier, mentor_name=mentor_name, lang=lang
            )
            default_client = f"mentor:{mentor_user}" if auth_mode == "mentor" else "gateway"
            client = str(self.headers.get("X-Ultron-Client") or default_client)[:60]
            _log_chat("dialog" if with_sommelier else "ask", question, answer, elapsed_ms, consulted, client)
            self._json(200, {
                "answer": answer,
                "elapsed_ms": elapsed_ms,
                "sommelier_consulted": consulted,
            })
        except Exception as exc:
            self._json(502, {"detail": f"Ultron-Backend nicht erreichbar: {str(exc)[:200]}"})

    def log_message(self, fmt, *args):
        pass


if __name__ == "__main__":
    server = ThreadingHTTPServer((HOST, PORT), Handler)
    print(f"[GATEWAY] Ultron Gateway auf http://{HOST}:{PORT} (RPM-Limit {RPM})", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        server.server_close()
