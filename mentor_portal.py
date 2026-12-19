"""Mentor portal: accounts, AGB acceptance audit log, sessions and HTML pages (DE/EN).

Used by gateway.py (routes /, /agb, /mentor, /mentor/login, /mentor/logout).
Accounts live in config/mentors.json (PBKDF2 hashes, chmod 600, gitignored);
AGB acceptances are appended to logs/mentor/agb_acceptances.jsonl.

CLI:
  .venv/bin/python mentor_portal.py add <username> [--name "Display Name"]
  .venv/bin/python mentor_portal.py passwd <username>
  .venv/bin/python mentor_portal.py name <username> <Display Name>
  .venv/bin/python mentor_portal.py list
"""
from __future__ import annotations

import getpass
import hashlib
import hmac
import html
import json
import os
import re
import secrets
import sys
import threading
import time
from datetime import datetime, timezone
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = BASE_DIR.parent
MENTORS_PATH = BASE_DIR / "config" / "mentors.json"
TERMS_FILES = {
    "de": PROJECT_ROOT / "docs" / "MENTOR_NUTZUNGSBEDINGUNGEN.md",
    "en": PROJECT_ROOT / "docs" / "MENTOR_TERMS_EN.md",
}
ACCEPT_LOG = PROJECT_ROOT / "logs" / "mentor" / "agb_acceptances.jsonl"

SESSION_COOKIE = "ultron_mentor_session"
LANG_COOKIE = "ultron_portal_lang"
SESSION_TTL_SECONDS = 12 * 3600
PBKDF2_ROUNDS = 200_000
MAX_LOGIN_FAILURES = 8
LOGIN_FAILURE_WINDOW = 600.0

_USERNAME_RE = re.compile(r"^[a-z0-9][a-z0-9._-]{1,31}$")
LANG_LABELS = {"de": "Deutsch", "en": "English"}


def _utc_now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def normalize_lang(value: str | None) -> str:
    code = (value or "").strip().lower()[:2]
    return code if code in TERMS_FILES else "de"


def resolve_lang(explicit: str = "", accept_language: str = "") -> str:
    if explicit in TERMS_FILES:
        return explicit
    for part in (accept_language or "").split(","):
        code = part.split(";")[0].strip().lower()[:2]
        if code in TERMS_FILES:
            return code
    return "de"


# ── passwords ───────────────────────────────────────────────────────────────

def hash_password(password: str) -> str:
    salt = secrets.token_hex(16)
    dk = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), bytes.fromhex(salt), PBKDF2_ROUNDS)
    return f"pbkdf2_sha256${salt}${dk.hex()}"


def verify_password(password: str, stored: str) -> bool:
    try:
        _algo, salt, digest = stored.split("$")
        dk = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), bytes.fromhex(salt), PBKDF2_ROUNDS)
        return hmac.compare_digest(dk.hex(), digest)
    except Exception:
        return False


# ── accounts ────────────────────────────────────────────────────────────────

def _load_store() -> dict:
    try:
        data = json.loads(MENTORS_PATH.read_text(encoding="utf-8"))
        if isinstance(data, dict) and isinstance(data.get("mentors"), dict):
            return data
    except Exception:
        pass
    return {"mentors": {}}


def _save_store(store: dict) -> None:
    MENTORS_PATH.parent.mkdir(parents=True, exist_ok=True)
    tmp = MENTORS_PATH.with_name(MENTORS_PATH.name + ".tmp")
    tmp.write_text(json.dumps(store, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    os.chmod(tmp, 0o600)
    tmp.replace(MENTORS_PATH)


def create_mentor(username: str, password: str, display_name: str = "") -> str:
    username = (username or "").strip().lower()
    if not _USERNAME_RE.match(username):
        raise ValueError("Benutzername: 2-32 Zeichen, nur a-z, 0-9, Punkt, Unterstrich, Bindestrich.")
    if len(password or "") < 10:
        raise ValueError("Passwort muss mindestens 10 Zeichen lang sein.")
    store = _load_store()
    if username in store["mentors"]:
        raise ValueError(f"Mentor '{username}' existiert bereits.")
    store["mentors"][username] = {
        "password_hash": hash_password(password),
        "display_name": (display_name or "").strip()[:60],
        "created_at": _utc_now(),
    }
    _save_store(store)
    return username


def set_mentor_password(username: str, password: str) -> str:
    username = (username or "").strip().lower()
    if len(password or "") < 10:
        raise ValueError("Passwort muss mindestens 10 Zeichen lang sein.")
    store = _load_store()
    if username not in store["mentors"]:
        raise ValueError(f"Mentor '{username}' nicht gefunden.")
    store["mentors"][username]["password_hash"] = hash_password(password)
    store["mentors"][username]["password_changed_at"] = _utc_now()
    _save_store(store)
    return username


def set_mentor_display_name(username: str, display_name: str) -> str:
    username = (username or "").strip().lower()
    store = _load_store()
    if username not in store["mentors"]:
        raise ValueError(f"Mentor '{username}' nicht gefunden.")
    store["mentors"][username]["display_name"] = (display_name or "").strip()[:60]
    _save_store(store)
    return username


def mentor_display_name(username: str) -> str:
    entry = _load_store()["mentors"].get((username or "").strip().lower())
    return (entry or {}).get("display_name", "") or ""


def mentor_title(username: str) -> str:
    name = mentor_display_name(username)
    return f"Master {name}" if name else "Master"


def authenticate(username: str, password: str) -> str | None:
    username = (username or "").strip().lower()
    entry = _load_store()["mentors"].get(username)
    if not entry or not verify_password(password or "", entry.get("password_hash", "")):
        return None
    return username


def list_mentors() -> list[dict]:
    store = _load_store()["mentors"]
    return [
        {"username": name, "display_name": info.get("display_name", ""), "created_at": info.get("created_at", "")}
        for name, info in sorted(store.items())
    ]


# ── login throttling ────────────────────────────────────────────────────────

_fail_lock = threading.Lock()
_failures: dict[str, list[float]] = {}


def login_blocked(ip: str) -> bool:
    now = time.time()
    with _fail_lock:
        recent = [t for t in _failures.get(ip, []) if now - t < LOGIN_FAILURE_WINDOW]
        if recent:
            _failures[ip] = recent
        else:
            _failures.pop(ip, None)
        return len(recent) >= MAX_LOGIN_FAILURES


def note_login_failure(ip: str) -> None:
    with _fail_lock:
        _failures.setdefault(ip, []).append(time.time())


def clear_login_failures(ip: str) -> None:
    with _fail_lock:
        _failures.pop(ip, None)


# ── sessions ────────────────────────────────────────────────────────────────

def _session_key(token_secret: str) -> bytes:
    return hmac.new(token_secret.encode("utf-8"), b"ultron-mentor-session-v1", hashlib.sha256).digest()


def make_session(username: str, token_secret: str) -> str:
    exp = int(time.time()) + SESSION_TTL_SECONDS
    nonce = secrets.token_urlsafe(8)
    payload = f"{username}.{exp}.{nonce}"
    sig = hmac.new(_session_key(token_secret), payload.encode("utf-8"), hashlib.sha256).hexdigest()[:32]
    return f"{payload}.{sig}"


def verify_session(value: str, token_secret: str) -> str | None:
    try:
        username, exp_s, nonce, sig = (value or "").strip().split(".")
        payload = f"{username}.{exp_s}.{nonce}"
        expected = hmac.new(_session_key(token_secret), payload.encode("utf-8"), hashlib.sha256).hexdigest()[:32]
        if not hmac.compare_digest(sig, expected):
            return None
        if int(exp_s) < int(time.time()):
            return None
        if username not in _load_store()["mentors"]:
            return None
        return username
    except Exception:
        return None


# ── terms & acceptances ─────────────────────────────────────────────────────

def _markdown_inline(text: str) -> str:
    escaped = html.escape(text)
    escaped = re.sub(r"`([^`]+)`", r"<code>\1</code>", escaped)
    escaped = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", escaped)
    return escaped


def render_markdown(text: str) -> str:
    out: list[str] = []
    in_ul = False
    in_ol = False
    in_comment = False

    def close_lists():
        nonlocal in_ul, in_ol
        if in_ul:
            out.append("</ul>")
            in_ul = False
        if in_ol:
            out.append("</ol>")
            in_ol = False

    for raw in text.splitlines():
        line = raw.strip()
        if in_comment:
            if "-->" in line:
                in_comment = False
            continue
        if line.startswith("<!--"):
            if "-->" not in line:
                in_comment = True
            continue
        if not line:
            close_lists()
            continue
        m = re.match(r"^(#{1,3})\s+(.*)$", line)
        if m:
            close_lists()
            level = len(m.group(1))
            out.append(f"<h{level}>{_markdown_inline(m.group(2))}</h{level}>")
            continue
        if line.startswith("> "):
            close_lists()
            out.append(f"<blockquote>{_markdown_inline(line[2:])}</blockquote>")
            continue
        if re.match(r"^[-*]\s+", line):
            if in_ol:
                out.append("</ol>")
                in_ol = False
            if not in_ul:
                out.append("<ul>")
                in_ul = True
            out.append(f"<li>{_markdown_inline(line[2:])}</li>")
            continue
        m = re.match(r"^\d+\.\s+(.*)$", line)
        if m:
            if in_ul:
                out.append("</ul>")
                in_ul = False
            if not in_ol:
                out.append("<ol>")
                in_ol = True
            out.append(f"<li>{_markdown_inline(m.group(1))}</li>")
            continue
        close_lists()
        out.append(f"<p>{_markdown_inline(line)}</p>")
    close_lists()
    return "\n".join(out)


def load_terms(lang: str = "de") -> dict:
    lang = normalize_lang(lang)
    path = TERMS_FILES[lang]
    try:
        text = path.read_text(encoding="utf-8")
    except OSError:
        return {"available": False, "lang": lang, "version": "", "date": "", "sha256": "", "text": "", "html": "", "file": f"docs/{path.name}"}
    digest = hashlib.sha256(text.encode("utf-8")).hexdigest()
    vm = re.search(r"Version:\s*([^\s·|]+)", text)
    dm = re.search(r"(?:Stand|Date):\s*(\d{4}-\d{2}-\d{2})", text)
    return {
        "available": bool(text.strip()),
        "lang": lang,
        "version": vm.group(1) if vm else "1.0",
        "date": dm.group(1) if dm else "",
        "sha256": digest,
        "text": text,
        "html": render_markdown(text),
        "file": f"docs/{path.name}",
    }


_accept_lock = threading.Lock()


def record_acceptance(username: str, ip: str, user_agent: str, terms: dict) -> dict:
    rec = {
        "timestamp": _utc_now(),
        "event": "agb_accepted",
        "username": username,
        "terms_language": terms.get("lang", "de"),
        "terms_version": terms.get("version", ""),
        "terms_sha256": terms.get("sha256", ""),
        "terms_file": terms.get("file", ""),
        "ip": ip,
        "user_agent": (user_agent or "")[:300],
    }
    with _accept_lock:
        ACCEPT_LOG.parent.mkdir(parents=True, exist_ok=True)
        with ACCEPT_LOG.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(rec, ensure_ascii=False) + "\n")
    return rec


def latest_acceptance(username: str, terms_sha256: str = "") -> dict | None:
    try:
        lines = ACCEPT_LOG.read_text(encoding="utf-8").splitlines()
    except OSError:
        return None
    for line in reversed(lines):
        try:
            rec = json.loads(line)
        except Exception:
            continue
        if rec.get("username") != username:
            continue
        if terms_sha256 and rec.get("terms_sha256") != terms_sha256:
            continue
        return rec
    return None


# ── HTML pages ──────────────────────────────────────────────────────────────

_BASE_CSS = """
*{box-sizing:border-box}
body{margin:0;min-height:100vh;background:radial-gradient(circle at 15% -10%,#33205c 0%,#120c22 45%,#07070d 100%);
 color:#e9e6f4;font-family:system-ui,-apple-system,"Segoe UI",Roboto,Helvetica,Arial,sans-serif;line-height:1.55}
main{width:min(1000px,94vw);margin:0 auto;padding:32px 0 48px}
a{color:#b79bff}
.brand{font-family:ui-monospace,Menlo,monospace;letter-spacing:.14em;font-size:12px;color:#9f8bd1;text-transform:uppercase}
h1{font-size:clamp(28px,4vw,42px);line-height:1.15;margin:10px 0 8px;background:linear-gradient(90deg,#fff,#c9a7ff 60%,#7fd7ff);
 -webkit-background-clip:text;background-clip:text;color:transparent}
h2{font-size:20px;margin:0 0 12px;color:#d9ccff}
h3{font-size:16px;margin:0 0 6px}
.lead{color:#b9b2d0;font-size:17px;max-width:760px;margin:0 0 24px}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(230px,1fr));gap:14px;margin:18px 0 26px}
.card{background:rgba(24,17,42,.78);border:1px solid #34264f;border-radius:14px;padding:16px 18px}
.card p{margin:0;color:#b9b2d0;font-size:14px}
.card .ico{font-size:22px;margin-bottom:6px}
.cols{display:grid;grid-template-columns:1.15fr .85fr;gap:20px;align-items:start}
@media(max-width:800px){.cols{grid-template-columns:1fr}}
.panel{background:rgba(24,17,42,.78);border:1px solid #34264f;border-radius:16px;padding:20px}
.steps{margin:8px 0 0;padding-left:20px;color:#c9c2de}
.steps li{margin-bottom:6px}
.authcard{background:rgba(24,17,42,.9);border:1px solid #4a3675;border-radius:16px;padding:20px;box-shadow:0 18px 50px rgba(0,0,0,.35)}
.authcard form{display:flex;flex-direction:column;gap:12px}
label{display:flex;flex-direction:column;gap:5px;font-size:13px;color:#b9b2d0}
label.check{flex-direction:row;align-items:flex-start;gap:9px;font-size:13px;line-height:1.45}
label.check input{margin-top:3px}
input[type=text],input[type=password]{width:100%;padding:10px 12px;border-radius:10px;border:1px solid #3b2c5b;background:#120e1d;color:#f2effb;font-size:14px}
input:focus{outline:2px solid #7a4dff;outline-offset:1px}
.btn{display:inline-block;padding:10px 16px;border-radius:10px;border:0;background:linear-gradient(135deg,#7a4dff,#4b8bff);color:#fff;
 font-weight:600;font-size:14px;cursor:pointer;text-decoration:none;text-align:center}
.btn:hover{filter:brightness(1.08)}
button.link{background:none;border:0;color:#9f8bd1;cursor:pointer;padding:0;font-size:13px;text-decoration:underline}
.err{background:#3a1422;border:1px solid #8a2f4d;color:#ffc9d6;border-radius:10px;padding:10px 12px;font-size:13px;margin-bottom:12px}
.ok{background:#122c22;border:1px solid #2c6b4f;color:#bdf0d7;border-radius:10px;padding:10px 12px;font-size:13px;margin-bottom:12px}
.hint{font-size:12px;color:#8f88a6;margin:0}
footer{margin-top:28px;color:#817a98;font-size:12px;border-top:1px solid #2a2040;padding-top:14px}
.topnav{display:flex;justify-content:space-between;align-items:center;gap:12px;flex-wrap:wrap;margin-bottom:18px}
.topnav a{font-size:13px;text-decoration:none;color:#b9b2d0}
.topnav .langs a{font-family:ui-monospace,Menlo,monospace;font-size:12px;padding:2px 6px;border-radius:6px}
.topnav .langs a.active{background:#3a2a5e;color:#fff}
.terms{background:rgba(24,17,42,.78);border:1px solid #34264f;border-radius:16px;padding:26px 28px}
.terms h1{font-size:26px;background:none;color:#f0eaff;-webkit-text-fill-color:#f0eaff}
.terms h2{margin-top:26px;border-top:1px solid #2c2145;padding-top:16px}
.terms p,.terms li{color:#cfc8e2;font-size:14px}
.terms blockquote{margin:0 0 16px;padding:8px 12px;border-left:3px solid #7a4dff;color:#a99cd0;font-family:ui-monospace,Menlo,monospace;font-size:12px;background:#120e1d88;border-radius:0 8px 8px 0}
code{background:#120e1d;border:1px solid #33264d;border-radius:5px;padding:1px 5px;font-size:12px}
#log{border:1px solid #33244d;border-radius:12px;padding:14px;min-height:200px;white-space:pre-wrap;background:#0d0a16cc;margin-bottom:12px;font-family:ui-monospace,Menlo,monospace;font-size:13px}
.me{color:#7fd7ff}.bot{color:#d8c7ff}.meta{color:#6b6285;font-size:11px}
.chatform{display:flex;gap:8px;align-items:center;flex-wrap:wrap}
.chatform input[type=text]{flex:1;min-width:220px}
.chatform label.check{white-space:nowrap}
"""

_I18N = {
    "de": {
        "brand": "Master Sommelier × Ultron",
        "terms_short": "Nutzungsbedingungen",
        "title_welcome": "Willkommen im Mentor-Portal",
        "lead": "Schön, dass du da bist. Hier bekommst du Einblick in unser strategisches KI-Betriebssystem — und kannst mit Fragen, Kritik und Ideen direkt an der Weiterentwicklung mitwirken.",
        "cards": [
            ("🧠", "Master Sommelier", "Das Wissens- und Fakten-Gehirn: Projekt-Wissensbasis mit klaren Antworten („/ask“ &amp; „/dialog“), abgesichert mit PostgreSQL und Row Level Security."),
            ("⚙️", "Swarm-Orchestrator", "Beobachtet das System, schlägt Verbesserungen vor und setzt sie erst nach menschlicher Freigabe um — Human-in-the-Loop statt blinder Autonomie."),
            ("🗣️", "Ultron", "Operator und Stimme des Projekts: HUD, Gateway und Sprache (Deutsch, Russisch, Englisch). Lokale Sprachmodelle als Fallback, damit nichts ausfällt."),
            ("🔐", "Sicherheit &amp; Betrieb", "Gehärtete Logins, Tokens und Rate-Limits; Backups werden einbahnstraßenartig gespiegelt. Keine kostenpflichtigen API-Keys, alles bleibt unter unserer Kontrolle."),
        ],
        "what_heading": "Was du hier kannst",
        "what_items": [
            "<strong>Fragen stellen:</strong> Frag Ultron im Mentor-Chat — zu Architektur, Stand, Entscheidungen oder nächsten Schritten.",
            "<strong>Master Sommelier befragen:</strong> Mit einem Häkchen im Chat beantwortet Ultron deine Frage auf Basis der Projekt-Wissensbasis.",
            "<strong>Feedback geben:</strong> Kritik, Ideen, Testfälle oder Wünsche — jede Nachricht wird protokolliert und im Dashboard ausgewertet.",
            "<strong>Gemeinsam weiterentwickeln:</strong> Deine Rückmeldungen fließen in den stündlichen Swarm-Lauf ein und werden zu konkreten Verbesserungsvorschlägen.",
        ],
        "how_heading": "So läuft die Zusammenarbeit",
        "how_items": [
            "Mit deinen persönlichen Zugangsdaten anmelden (nur für dich — nicht weitergeben).",
            "Nutzungsbedingungen &amp; Datenschutzhinweise akzeptieren — einmal pro Login bestätigt.",
            "Fragen stellen und Feedback geben; wir sehen alles im Dashboard und melden uns bei Bedarf.",
            "Wir prüfen dein Feedback, setzen ausgewählte Punkte um und melden zurück.",
        ],
        "login_heading": "Mentor-Login",
        "label_user": "Benutzername",
        "label_pass": "Passwort",
        "terms_phrase": "Ich habe die <a href=\"/agb\" target=\"_blank\" rel=\"noopener\">Nutzungsbedingungen &amp; Datenschutzhinweise</a> ({terms_note}) gelesen und akzeptiere sie.",
        "login_btn": "Anmelden &amp; loslegen",
        "login_hint": "Deine Zustimmung wird mit Zeitpunkt, Version, Prüfsumme und Sprache der Bedingungen protokolliert.",
        "terms_note": "Version {version} · Stand {date}",
        "signed_in": "Angemeldet als <strong>{who}</strong>.",
        "to_chat": "Zum Mentor-Chat →",
        "logout": "Abmelden",
        "footer": "Interne Test- und Entwicklungsinstanz · KI-Antworten können unvollständig oder fehlerhaft sein und stellen keine Rechts-, Finanz-, Medizin- oder sonstige professionelle Beratung dar. · <a href=\"/agb\">Nutzungsbedingungen &amp; Datenschutz</a>",
        "terms_unavailable": "Nutzungsbedingungen sind auf dem Server nicht verfügbar — Login ist gerade deaktiviert.",
        "errors": {
            "login": "Zugangsdaten nicht korrekt. Bitte erneut versuchen.",
            "agb": "Bitte die Nutzungsbedingungen bestätigen, um fortzufahren.",
            "rate": "Zu viele Fehlversuche. Bitte in ein paar Minuten erneut versuchen.",
            "login_required": "Bitte anmelden, um den Mentor-Chat zu öffnen.",
            "terms": "Die Nutzungsbedingungen sind auf dem Server nicht verfügbar — Login ist gerade deaktiviert.",
        },
        "terms_back": "← Zurück zum Mentor-Portal",
        "terms_shown": "Angezeigte Fassung: {meta} · Sprache: {lang} · SHA-256:",
        "terms_missing": "Nutzungsbedingungen sind nicht verfügbar.",
        "chat_brand": "Master Sommelier × Ultron · Mentor-Chat",
        "chat_nav_portal": "Portal",
        "chat_title": "Mentor-Chat",
        "chat_lead": "{greeting} (angemeldet als <strong>{user}</strong>). {accept_line} Stell deine Fragen oder gib direkt Feedback — alles wird für die Auswertung protokolliert.",
        "greeting": "Willkommen, {title}",
        "accept_ok": "Nutzungsbedingungen v{version} akzeptiert am {ts}.",
        "accept_missing": "Nutzungsbedingungen v{version} — Zustimmung wird beim nächsten Login protokolliert.",
        "chat_placeholder": "Frage an Ultron oder Feedback…",
        "chat_consult": "Master Sommelier befragen",
        "chat_send": "Senden",
        "chat_footer": "KI-Antworten können fehlerhaft sein · Keine professionelle Beratung · Feedback wird vertraulich behandelt.",
        "js_thinking": "Ultron denkt…",
        "js_consulting": "Ultron berät sich mit dem Master Sommelier…",
        "js_you": "Du: ",
        "js_bot": "Ultron: ",
        "js_error": "Fehler: ",
        "js_no_answer": "keine Antwort",
        "js_sommelier": "Sommelier einbezogen",
        "js_server_missing": "Nutzungsbedingungen fehlen auf dem Server.",
    },
    "en": {
        "brand": "Master Sommelier × Ultron",
        "terms_short": "Terms of Use",
        "title_welcome": "Welcome to the Mentor Portal",
        "lead": "Great to have you here. This gives you a look inside our strategic AI operating system — and a direct way to help shape it with your questions, critique and ideas.",
        "cards": [
            ("🧠", "Master Sommelier", "The knowledge and facts brain: a project knowledge base giving clear answers (\"/ask\" &amp; \"/dialog\"), backed by PostgreSQL and row-level security."),
            ("⚙️", "Swarm Orchestrator", "Observes the system, proposes improvements and only applies them after human approval — human-in-the-loop instead of blind autonomy."),
            ("🗣️", "Ultron", "Operator and voice of the project: HUD, gateway and speech (German, Russian, English). Local models as fallback so nothing breaks."),
            ("🔐", "Security &amp; operations", "Hardened logins, tokens and rate limits; backups are mirrored one-way. No paid API keys — everything stays under our control."),
        ],
        "what_heading": "What you can do here",
        "what_items": [
            "<strong>Ask questions:</strong> Ask Ultron in the mentor chat — about architecture, current status, decisions or next steps.",
            "<strong>Consult the Master Sommelier:</strong> Tick the box in the chat and Ultron answers based on the project knowledge base.",
            "<strong>Give feedback:</strong> Critique, ideas, test cases or wishes — every message is logged and evaluated in the dashboard.",
            "<strong>Build it together:</strong> Your feedback feeds into the hourly swarm cycle and becomes concrete improvement proposals.",
        ],
        "how_heading": "How collaboration works",
        "how_items": [
            "Sign in with your personal credentials (for you only — do not share them).",
            "Accept the Terms of Use &amp; Privacy Notice — confirmed on each login.",
            "Ask questions and give feedback; we see everything in the dashboard and follow up as needed.",
            "We review your feedback, implement selected items and report back.",
        ],
        "login_heading": "Mentor login",
        "label_user": "Username",
        "label_pass": "Password",
        "terms_phrase": "I have read and accept the <a href=\"/agb\" target=\"_blank\" rel=\"noopener\">Terms of Use &amp; Privacy Notice</a> ({terms_note}).",
        "login_btn": "Sign in &amp; get started",
        "login_hint": "Your consent is recorded with timestamp, version, checksum and language of the terms.",
        "terms_note": "Version {version} · as of {date}",
        "signed_in": "Signed in as <strong>{who}</strong>.",
        "to_chat": "Open mentor chat →",
        "logout": "Sign out",
        "footer": "Internal test and development instance · AI answers may be incomplete or wrong and do not constitute legal, financial, medical or other professional advice. · <a href=\"/agb\">Terms of Use &amp; Privacy</a>",
        "terms_unavailable": "Terms of use are not available on the server — login is temporarily disabled.",
        "errors": {
            "login": "Incorrect credentials. Please try again.",
            "agb": "Please accept the Terms of Use to continue.",
            "rate": "Too many failed attempts. Please try again in a few minutes.",
            "login_required": "Please sign in to open the mentor chat.",
            "terms": "Terms of use are not available on the server — login is temporarily disabled.",
        },
        "terms_back": "← Back to the Mentor Portal",
        "terms_shown": "Displayed version: {meta} · Language: {lang} · SHA-256:",
        "terms_missing": "Terms of use are not available.",
        "chat_brand": "Master Sommelier × Ultron · Mentor Chat",
        "chat_nav_portal": "Portal",
        "chat_title": "Mentor Chat",
        "chat_lead": "{greeting} (signed in as <strong>{user}</strong>). {accept_line} Ask your questions or give feedback right away — everything is logged for evaluation.",
        "greeting": "Welcome, {title}",
        "accept_ok": "Terms of Use v{version} accepted on {ts}.",
        "accept_missing": "Terms of Use v{version} — consent will be recorded on your next login.",
        "chat_placeholder": "Question for Ultron or feedback…",
        "chat_consult": "Consult Master Sommelier",
        "chat_send": "Send",
        "chat_footer": "AI answers may be wrong · Not professional advice · Feedback is treated confidentially.",
        "js_thinking": "Ultron is thinking…",
        "js_consulting": "Ultron is consulting the Master Sommelier…",
        "js_you": "You: ",
        "js_bot": "Ultron: ",
        "js_error": "Error: ",
        "js_no_answer": "no answer",
        "js_sommelier": "Sommelier consulted",
        "js_server_missing": "Terms of use are missing on the server.",
    },
}


def _page(title: str, body: str, lang: str, script: str = "") -> str:
    return (
        f"<!doctype html>\n<html lang=\"{lang}\"><head><meta charset=\"utf-8\">"
        "<meta name=\"viewport\" content=\"width=device-width,initial-scale=1\">"
        f"<title>{html.escape(title)}</title><style>{_BASE_CSS}</style></head>"
        f"<body><main>{body}</main>{script}</body></html>"
    )


def _lang_switch(lang: str, base_path: str) -> str:
    parts = []
    for code in ("de", "en"):
        cls = ' class="active"' if code == lang else ""
        parts.append(f'<a href="{base_path}?lang={code}"{cls}>{code.upper()}</a>')
    return '<span class="langs">' + " · ".join(parts) + "</span>"


def render_welcome(user: str | None = None, error: str = "", lang: str = "de", display_name: str = "") -> str:
    lang = normalize_lang(lang)
    t = _I18N[lang]
    terms = load_terms(lang)
    version = html.escape(terms.get("version") or "?")
    date = html.escape(terms.get("date") or "")
    terms_note = t["terms_note"].format(version=version, date=date)
    err_html = f'<div class="err">{html.escape(t["errors"][error])}</div>' if error in t["errors"] else ""
    who = html.escape(f"Master {display_name}".strip() if display_name else "Master")

    if user:
        login_block = (
            f'<div class="authcard"><h2>{html.escape(t["login_heading"])}</h2>'
            f'<div class="ok">{t["signed_in"].format(who=who)}</div>'
            f'<p><a class="btn" href="/mentor?lang={lang}">{t["to_chat"]}</a></p>'
            '<form method="post" action="/mentor/logout" style="margin-top:10px">'
            f'<button class="link" type="submit">{t["logout"]}</button></form></div>'
        )
    elif not terms.get("available"):
        login_block = (
            f'<div class="authcard"><h2>{html.escape(t["login_heading"])}</h2>'
            f'<div class="err">{html.escape(t["terms_unavailable"])}</div></div>'
        )
    else:
        login_block = (
            f'<div class="authcard"><h2>{html.escape(t["login_heading"])}</h2>' + err_html +
            '<form method="post" action="/mentor/login" autocomplete="on">'
            f'<input type="hidden" name="lang" value="{lang}">'
            f'<label>{html.escape(t["label_user"])}<input name="username" required autocomplete="username" autocapitalize="none" spellcheck="false"></label>'
            f'<label>{html.escape(t["label_pass"])}<input name="password" type="password" required autocomplete="current-password"></label>'
            f'<label class="check"><input type="checkbox" name="accept" value="1" required><span>{t["terms_phrase"].format(terms_note=terms_note)}</span></label>'
            f'<button class="btn" type="submit">{t["login_btn"]}</button>'
            f'<p class="hint">{html.escape(t["login_hint"])}</p>'
            '</form></div>'
        )

    cards_html = "".join(
        f'<div class="card"><div class="ico">{ico}</div><h3>{title}</h3><p>{desc}</p></div>'
        for ico, title, desc in t["cards"]
    )
    what_html = "".join(f"<li>{item}</li>" for item in t["what_items"])
    how_html = "".join(f"<li>{item}</li>" for item in t["how_items"])

    body = f"""
<div class="topnav"><span class="brand">{t["brand"]}</span><span>{_lang_switch(lang, "/")} &nbsp; <a href="/agb?lang={lang}">{t["terms_short"]}</a></span></div>
<h1>{html.escape(t["title_welcome"])}</h1>
<p class="lead">{html.escape(t["lead"])}</p>

<div class="grid">{cards_html}</div>

<div class="cols">
  <div class="panel">
    <h2>{html.escape(t["what_heading"])}</h2>
    <ul class="steps">{what_html}</ul>
    <h2 style="margin-top:22px">{html.escape(t["how_heading"])}</h2>
    <ol class="steps">{how_html}</ol>
  </div>
  {login_block}
</div>

<footer>{t["footer"]}</footer>
"""
    return _page(f"Ultron — {t['title_welcome']}", body, lang)


def render_terms(terms: dict, lang: str = "de") -> str:
    lang = normalize_lang(lang)
    t = _I18N[lang]
    meta = f"v{html.escape(terms.get('version') or '?')}" + (
        f" · {html.escape(terms['date'])}" if terms.get("date") else ""
    )
    shown = t["terms_shown"].format(meta=meta, lang=LANG_LABELS.get(lang, lang))
    body = f"""
<div class="topnav"><span class="brand">{t["brand"]}</span><span>{_lang_switch(lang, "/agb")} &nbsp; <a href="/?lang={lang}">{t["terms_back"]}</a></span></div>
<article class="terms">
{terms.get("html") or f'<p>{html.escape(t["terms_missing"])}</p>'}
<p class="hint" style="margin-top:22px">{shown} <code>{html.escape(terms.get('sha256', ''))}</code></p>
</article>
"""
    return _page(f"{t['terms_short']} — Mentor Portal", body, lang)


def _mentor_chat_js(t: dict) -> str:
    js = """
const log=document.getElementById('log'),f=document.getElementById('f'),q=document.getElementById('q'),sm=document.getElementById('sm');
const T=__T__;
function add(cls,txt){const d=document.createElement('div');d.className=cls;d.textContent=txt;log.appendChild(d);log.scrollTop=log.scrollHeight}
f.addEventListener('submit',async e=>{e.preventDefault();
const text=q.value.trim();if(!text)return;
q.value='';add('me',T.you+text);add('meta',sm.checked?T.consulting:T.thinking);
const pending=log.lastChild;
try{
const r=await fetch(sm.checked?'/dialog':'/ask',{method:'POST',credentials:'same-origin',headers:{'Content-Type':'application/json'},body:JSON.stringify({question:text,lang:document.documentElement.lang})});
if(r.status===401){location.href='/?error=login_required';return;}
const j=await r.json();pending.remove();
if(!r.ok){add('bot',T.error+(j.detail||r.status));return;}
add('bot',T.bot+(j.answer||T.no_answer));
add('meta',(j.elapsed_ms?j.elapsed_ms+' ms':'')+(j.sommelier_consulted?' · '+T.sommelier:''));
}catch(err){pending.remove();add('bot',T.error+err)}});
"""
    payload = {
        "thinking": t["js_thinking"],
        "consulting": t["js_consulting"],
        "you": t["js_you"],
        "bot": t["js_bot"],
        "error": t["js_error"],
        "no_answer": t["js_no_answer"],
        "sommelier": t["js_sommelier"],
    }
    return js.replace("__T__", json.dumps(payload, ensure_ascii=False))


def render_mentor_chat(user: str, lang: str = "de", terms: dict | None = None, display_name: str = "") -> str:
    lang = normalize_lang(lang)
    t = _I18N[lang]
    terms = terms or load_terms(lang)
    version = html.escape(terms.get("version") or "?")
    accepted = latest_acceptance(user, terms.get("sha256", ""))
    if accepted:
        ts = html.escape(str(accepted.get("timestamp", "")).replace("T", " ").replace("+00:00", " UTC"))
        accept_line = t["accept_ok"].format(version=version, ts=ts)
    else:
        accept_line = t["accept_missing"].format(version=version)
    title = html.escape(f"Master {display_name}".strip() if display_name else "Master")
    greeting = t["greeting"].format(title=title)
    lead = t["chat_lead"].format(greeting=greeting, user=html.escape(user), accept_line=accept_line)
    body = f"""
<div class="topnav">
  <span class="brand">{t["chat_brand"]}</span>
  <span>{_lang_switch(lang, "/mentor")} &nbsp; <a href="/?lang={lang}">{t["chat_nav_portal"]}</a> · <a href="/agb?lang={lang}">{t["terms_short"]}</a> · <form method="post" action="/mentor/logout" style="display:inline"><button class="link" type="submit">{t["logout"]}</button></form></span>
</div>
<h1>{html.escape(t["chat_title"])}</h1>
<p class="lead">{lead}</p>
<div id="log"></div>
<form id="f" class="chatform">
  <input id="q" type="text" placeholder="{html.escape(t["chat_placeholder"])}" autocomplete="off" required>
  <label class="check"><input type="checkbox" id="sm"><span>{html.escape(t["chat_consult"])}</span></label>
  <button class="btn" type="submit">{html.escape(t["chat_send"])}</button>
</form>
<footer>{t["chat_footer"]}</footer>
"""
    return _page(f"{t['chat_title']} — Ultron", body, lang, f"<script>{_mentor_chat_js(t)}</script>")


# ── CLI ─────────────────────────────────────────────────────────────────────

def _cli() -> None:
    args = sys.argv[1:]
    if not args or args[0] in ("help", "-h", "--help"):
        print(__doc__.strip())
        return
    cmd = args[0]
    if cmd in ("add", "add-mentor") and len(args) >= 2:
        display = ""
        if "--name" in args:
            idx = args.index("--name")
            if idx + 1 < len(args):
                display = args[idx + 1]
        pw = getpass.getpass("Passwort (min. 10 Zeichen): ")
        pw2 = getpass.getpass("Passwort wiederholen: ")
        if pw != pw2:
            sys.exit("Passwörter stimmen nicht überein.")
        print("Mentor angelegt:", create_mentor(args[1], pw, display))
    elif cmd in ("passwd", "set-password") and len(args) >= 2:
        pw = getpass.getpass("Neues Passwort (min. 10 Zeichen): ")
        pw2 = getpass.getpass("Passwort wiederholen: ")
        if pw != pw2:
            sys.exit("Passwörter stimmen nicht überein.")
        print("Passwort geändert:", set_mentor_password(args[1], pw))
    elif cmd == "name" and len(args) >= 3:
        print("Anzeigename gesetzt:", set_mentor_display_name(args[1], " ".join(args[2:])))
    elif cmd == "list":
        for m in list_mentors():
            print(f"{m['username']}\t{m['display_name'] or '-'}\tseit {m['created_at']}")
    else:
        sys.exit("Unbekannter Befehl. Nutzung: add <username> [--name ...] | passwd <username> | name <username> <Anzeigename> | list")


if __name__ == "__main__":
    _cli()
