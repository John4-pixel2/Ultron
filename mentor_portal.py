"""Mentor portal: accounts, AGB acceptance audit log, sessions and HTML pages (DE/EN).

Used by gateway.py (routes /, /agb, /feedback, /mentor, /mentor/code, /mentor/login, /mentor/logout).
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
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))
MENTORS_PATH = BASE_DIR / "config" / "mentors.json"
TERMS_FILES = {
    "de": PROJECT_ROOT / "docs" / "MENTOR_NUTZUNGSBEDINGUNGEN.md",
    "en": PROJECT_ROOT / "docs" / "MENTOR_TERMS_EN.md",
}
ACCEPT_LOG = PROJECT_ROOT / "logs" / "mentor" / "agb_acceptances.jsonl"
APPROVALS_PATH = PROJECT_ROOT / "data" / "swarm_approvals.json"
MENTOR_FEEDBACK_STATE = PROJECT_ROOT / "logs" / "swarm" / "mentor_feedback_latest.json"
MENTOR_CHAT_LOGS = (
    PROJECT_ROOT / "logs" / "ultron" / "gateway_chat.jsonl",
    PROJECT_ROOT / "logs" / "swarm" / "sommelier_chat.jsonl",
)

SESSION_COOKIE = "ultron_mentor_session"
LANG_COOKIE = "ultron_portal_lang"
SESSION_TTL_SECONDS = 12 * 3600
PBKDF2_ROUNDS = 200_000
MAX_LOGIN_FAILURES = 8
LOGIN_FAILURE_WINDOW = 600.0
ULTRON_REPO_URL = "https://github.com/John4-pixel2/Ultron"
PROJECT_REPO_URL = "https://github.com/John4-pixel2/master-sommelier-hybrid"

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
    if not entry:
        return None
    if entry.get("disabled", False):
        return None
    if not verify_password(password or "", entry.get("password_hash", "")):
        return None
    return username


def disable_mentor(username: str) -> str:
    username = (username or "").strip().lower()
    store = _load_store()
    if username not in store["mentors"]:
        raise ValueError(f"Mentor '{username}' nicht gefunden.")
    store["mentors"][username]["disabled"] = True
    store["mentors"][username]["disabled_at"] = _utc_now()
    _save_store(store)
    return username


def enable_mentor(username: str) -> str:
    username = (username or "").strip().lower()
    store = _load_store()
    if username not in store["mentors"]:
        raise ValueError(f"Mentor '{username}' nicht gefunden.")
    store["mentors"][username].pop("disabled", None)
    store["mentors"][username].pop("disabled_at", None)
    _save_store(store)
    return username


def delete_mentor(username: str) -> str:
    username = (username or "").strip().lower()
    store = _load_store()
    if username not in store["mentors"]:
        raise ValueError(f"Mentor '{username}' nicht gefunden.")
    del store["mentors"][username]
    _save_store(store)
    return username


def list_mentors() -> list[dict]:
    store = _load_store()["mentors"]
    return [
        {
            "username": name,
            "display_name": info.get("display_name", ""),
            "created_at": info.get("created_at", ""),
            "disabled": info.get("disabled", False),
        }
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

_MD_URL_RE = re.compile(r"https?://[^\s<>\"']+")


def _autolink_escaped(text: str) -> str:
    def _repl(m):
        raw = m.group(0)
        trail = ""
        while raw and raw[-1] in ".,;:!?)]}":
            trail = raw[-1] + trail
            raw = raw[:-1]
        if len(raw) <= len("https://"):
            return m.group(0)
        return (f'<a href="{raw}" target="_blank" rel="noopener noreferrer">'
                f'{raw}</a>{trail}')
    return _MD_URL_RE.sub(_repl, text)


def _markdown_inline(text: str) -> str:
    escaped = html.escape(text)
    out = []
    for part in re.split(r"(`[^`]+`)", escaped):
        if part.startswith("`") and part.endswith("`") and len(part) >= 2:
            out.append(f"<code>{part[1:-1]}</code>")
            continue
        part = _autolink_escaped(part)
        part = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", part)
        out.append(part)
    return "".join(out)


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
input[type=text],input[type=password],select,textarea{width:100%;padding:10px 12px;border-radius:10px;border:1px solid #3b2c5b;background:#120e1d;color:#f2effb;font-size:14px;font-family:inherit}
textarea{resize:vertical;min-height:90px}
textarea.code{font-family:ui-monospace,Menlo,monospace;font-size:13px;min-height:220px;white-space:pre}
select{cursor:pointer}
.codeform{display:flex;flex-direction:column;gap:14px}
.codeform .row{display:grid;grid-template-columns:1fr 1fr;gap:12px}
@media(max-width:700px){.codeform .row{grid-template-columns:1fr}}
.badge{display:inline-block;padding:2px 9px;border-radius:999px;font-size:12px;font-weight:600;border:1px solid #3b2c5b}
.badge-pending{background:#2c2a12;border-color:#6b5f2c;color:#f0e2a8}
.badge-approved{background:#122c22;border-color:#2c6b4f;color:#bdf0d7}
.badge-rejected{background:#3a1422;border-color:#8a2f4d;color:#ffc9d6}
.progress{display:flex;gap:8px;flex-wrap:wrap;margin:10px 0 0;padding:0;list-style:none}
.progress li{padding:5px 10px;border-radius:9px;border:1px solid #34264f;font-size:12px;color:#9f8bd1;background:rgba(24,17,42,.6)}
.progress li.done{border-color:#2c6b4f;color:#bdf0d7}
.progress li.current{border-color:#7a4dff;color:#fff;background:#2a1e4a}
.proplist{margin:14px 0 0;padding:0;list-style:none;display:flex;flex-direction:column;gap:8px}
.proplist li{background:rgba(24,17,42,.6);border:1px solid #34264f;border-radius:10px;padding:10px 12px;font-size:13px}
.proplist .meta{font-size:12px;color:#8f88a6;margin-top:2px}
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
pre.cmd{background:#0d0a16;border:1px solid #33264d;border-radius:10px;padding:12px;margin:8px 0 0;color:#d8c7ff;font-family:ui-monospace,Menlo,monospace;font-size:12px;line-height:1.55;overflow-x:auto;white-space:pre}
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
        "greeting_heading": "Hallo Master — willkommen im Projekt!",
        "greeting_text": "Schön, dass du da bist. Dies ist dein Einblick in unser gemeinsames Projekt „Master Sommelier × Ultron“: ein strategisches KI-Betriebssystem, das wir mit deinen Fragen, Ideen und deinem Feedback weiterentwickeln. Die Nutzungsbedingungen findest du auf dieser Seite — zum Login und Mentor-Chat geht es über die Startseite.",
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
            "<strong>Feedback geben:</strong> Kritik, Ideen, Testfälle oder Wünsche — jede Nachricht wird protokolliert, im Dashboard angezeigt und im stündlichen Swarm-Lauf ausgewertet.",
            "<strong>Gemeinsam weiterentwickeln:</strong> Deine Rückmeldungen gehen als Kontext in die Advisor-Analyse ein; Änderungen setzen wir erst nach Freigabe um. <a href=\"/feedback\">So wirkt dein Feedback →</a>",
            "<strong>Code vorschlagen:</strong> Konkrete Code-Idee oder Patch direkt einreichen — landet in der Freigabe-Queue und wird nach Prüfung nur mit OK übernommen. <a href=\"/mentor/code\">Code vorschlagen →</a>",
        ],
        "how_heading": "So läuft die Zusammenarbeit",
        "how_items": [
            "Mit deinen persönlichen Zugangsdaten anmelden (nur für dich — nicht weitergeben).",
            "Nutzungsbedingungen &amp; Datenschutzhinweise akzeptieren — einmal pro Login bestätigt.",
            "Fragen stellen und Feedback geben; wir sehen alles im Dashboard und melden uns bei Bedarf.",
            "Jeder stündliche Swarm-Lauf bezieht deine letzten Nachrichten in die Auswertung ein; ausgewählte Punkte setzen wir nach Freigabe um und melden zurück.",
        ],
        "repo_short": "Projekt &amp; Setup",
        "repo_heading": "Projekt & Setup",
        "repo_lead": "Der Ultron-Operator ist öffentlich auf GitHub verfügbar. Das Master-Sommelier-Gesamtsystem liegt im privaten Projekt-Repo und wird nur mit Zugangsfreigabe geklont.",
        "repo_ultron_link": "Ultron-Repo auf GitHub öffnen →",
        "repo_project_link": "Master-Sommelier-Projekt-Repo (privat, Zugang über Boss) →",
        "repo_project_note": "<code>operator_ultron/</code> ist ein eigener Klon des Ultron-Repos, kein Submodul des Projekt-Repos.",
        "repo_setup_note": "Kein „Universal Installment Agent“: <code>setup.py</code> installiert die Abhängigkeiten (Python 3.11–3.13), <code>core/installer.py</code> ergänzt fehlende Pakete beim Start. Das Gesamtsystem braucht zusätzlich Projekt-Repo, Konfiguration und Dienste.",
        "repo_cmd_label": "Terminal: Ultron klonen und einrichten (macOS/Linux):",
        "repo_cmd": "git clone https://github.com/John4-pixel2/Ultron.git\ncd Ultron\npython3.13 -m venv .venv\nsource .venv/bin/activate\npython setup.py\npython main.py",
        "repo_project_cmd_label": "Gesamtsystem (privates Projekt-Repo):",
        "repo_project_cmd": "git clone -b ai-testing-experiment https://github.com/John4-pixel2/master-sommelier-hybrid.git",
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
        "code_short": "Code vorschlagen",
        "code_title": "Code vorschlagen",
        "code_lead": "Du hast eine konkrete Code-Idee? Schick sie uns in drei einfachen Schritten: ausfüllen, absenden, Status verfolgen. Wir prüfen sie und übernehmen sie nur nach ausdrücklicher Freigabe — nie automatisch.",
        "code_how": [
            "1 · Ausfüllen: Kurztitel, Sprache, Beschreibung und Code (optional Datei + Testidee).",
            "2 · Prüfung: Dein Vorschlag landet direkt in der Freigabe-Queue des Bosses (Dashboard) und wird von uns geprüft.",
            "3 · Entscheidung: Freigegeben oder abgelehnt — du siehst den Status unten auf dieser Seite.",
        ],
        "code_progress_received": "1 Eingegangen",
        "code_progress_review": "2 In Prüfung",
        "code_progress_done": "3 Entscheidung",
        "code_form_title": "Kurztitel *",
        "code_form_title_ph": "z. B. Fehlende Zeile in qna_eval korrigieren",
        "code_form_lang": "Sprache *",
        "code_form_file": "Datei (optional)",
        "code_form_file_ph": "z.B. scripts/qna_eval.py",
        "code_form_desc": "Was soll der Code tun? *",
        "code_form_desc_ph": "Kurz erklären: Problem, gewünschtes Verhalten, warum es hilft.",
        "code_form_code": "Code *",
        "code_form_code_ph": "Hier den Code oder Diff einfügen…",
        "code_form_tests": "Testidee (optional)",
        "code_form_tests_ph": "Wie kann man prüfen, dass es funktioniert?",
        "code_form_submit": "Vorschlag absenden",
        "code_form_hint": "Wird vertraulich gespeichert und nie automatisch ausgeführt. Max. 20.000 Zeichen Code.",
        "code_sent": "Dein Codevorschlag ist angekommen — Status: In Prüfung.",
        "code_errors": {
            "title": "Bitte einen Kurztitel (3–100 Zeichen) angeben.",
            "language": "Bitte eine Sprache auswählen.",
            "description": "Bitte beschreiben (10–1.500 Zeichen), was der Code tun soll.",
            "code": "Bitte Code einfügen (1–20.000 Zeichen).",
            "file": "Der Dateipfad ist zu lang (max. 160 Zeichen).",
            "tests": "Die Testidee ist zu lang (max. 600 Zeichen).",
        },
        "code_list_heading": "Deine Codevorschläge",
        "code_list_empty": "Noch keine Codevorschläge von dir.",
        "code_status_pending": "In Prüfung",
        "code_status_approved": "Freigegeben",
        "code_status_rejected": "Abgelehnt",
        "code_status_executed": "Übernommen",
        "code_status_failed": "Übernommen",
        "code_feedback_label": "Rückmeldung",
        "code_back_chat": "← Zum Mentor-Chat",
        "code_nav_short": "Codevorschlag",
        "feedback_short": "So wirkt dein Feedback",
        "feedback_title": "So wirkt dein Feedback",
        "feedback_lead": "Transparent nachvollziehbar: wo deine Nachrichten landen, warum sie ausgewertet werden und wie daraus Verbesserungen werden — ohne automatische Codeänderung ohne Freigabe.",
        "feedback_flow_heading": "Deine Feedback-Kette",
        "feedback_flow": [
            "<strong>1 · Erfasst:</strong> Jede Chat-Nachricht wird mit Zeitpunkt, Mentor und Frage protokolliert — im Gateway-Chatlog <code>logs/ultron/gateway_chat.jsonl</code> (bei Master-Sommelier-Beratung zusätzlich <code>logs/swarm/sommelier_chat.jsonl</code>).",
            "<strong>2 · Sichtbar:</strong> Die Fragen erscheinen im Dashboard unter „Letzte Mentor-/Ultron-Fragen“ und werden (Push-only) nach Supabase gespiegelt.",
            "<strong>3 · Ausgewertet:</strong> Der stündliche Swarm-Lauf liest die letzten 24 h Mentor-Nachrichten und gibt sie dem FreeLLM-Advisor als Kontext mit; der Advisor bezieht sie in Chance, Risiko und nächsten Schritt ein und wiederholt keine früheren oder abgelehnten Vorschläge. Ergebnis: <code>logs/swarm/mentor_feedback_latest.json</code>.",
            "<strong>4 · Entschieden &amp; gemessen:</strong> Umsetzen darf nur der Boss nach ausdrücklichem OK (Freigabe-Gate im Dashboard/HUD). QnA-Evals (Golden-Set, Vorlauf-Vergleich, optionaler Judge) und Outcome-Checks nach 24 h / 7 d zeigen, ob die Änderung wirklich geholfen hat.",
        ],
        "feedback_why_heading": "Warum so?",
        "feedback_why": "Dein Feedback soll das System messbar besser machen — bei Antworten, Vorschlägen und Prioritäten — aber nachvollziehbar und mit menschlicher Kontrolle. Deshalb wird es erst als Kontext und Bewertungsgrundlage genutzt und fließt erst nach Freigabe in Code, Prompt-Kontext oder Tests ein.",
        "feedback_note": "Wichtig: Chat-Nachrichten ändern nicht automatisch Code, trainieren kein Modell und werden nicht veröffentlicht. Sie werden vertraulich behandelt und nur für die oben beschriebene Auswertung genutzt.",
        "feedback_status_heading": "Dein Stand",
        "feedback_own_count": "Deine protokollierten Nachrichten: <strong>{count}</strong>",
        "feedback_own_last": "Zuletzt: {ts}",
        "feedback_own_none": "Noch keine Nachrichten von dir protokolliert.",
        "feedback_cycle": "Letzte Swarm-Auswertung: {ts} · {total} Mentor-Nachricht(en) im 24-h-Fenster, davon {own} von dir.",
        "feedback_cycle_none": "Der nächste Swarm-Lauf wertet deine Nachrichten automatisch mit aus.",
        "feedback_own_heading": "Deine letzten protokollierten Nachrichten",
        "feedback_back_chat": "← Zum Mentor-Chat",
        "feedback_back_portal": "← Zum Portal",
        "chat_nav_feedback": "So wirkt Feedback",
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
        "greeting_heading": "Hello Master — welcome to the project!",
        "greeting_text": "Great to have you here. This is your look inside our joint project “Master Sommelier × Ultron”: a strategic AI operating system that we will evolve together with your questions, ideas and feedback. The terms are on this page — head to the start page for login and mentor chat.",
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
            "<strong>Give feedback:</strong> Critique, ideas, test cases or wishes — every message is logged, shown in the dashboard and evaluated by the hourly swarm cycle.",
            "<strong>Build it together:</strong> Your input becomes context for the advisor analysis; changes are only applied after approval. <a href=\"/feedback\">How your feedback flows →</a>",
            "<strong>Suggest code:</strong> Submit a concrete code idea or patch — it enters the approval queue and is only adopted after review and OK. <a href=\"/mentor/code\">Suggest code →</a>",
        ],
        "how_heading": "How collaboration works",
        "how_items": [
            "Sign in with your personal credentials (for you only — do not share them).",
            "Accept the Terms of Use &amp; Privacy Notice — confirmed on each login.",
            "Ask questions and give feedback; we see everything in the dashboard and follow up as needed.",
            "Every hourly swarm cycle includes your latest messages in its evaluation; we apply selected items after approval and report back.",
        ],
        "repo_short": "Project &amp; setup",
        "repo_heading": "Project & setup",
        "repo_lead": "The Ultron operator is publicly available on GitHub. The full Master Sommelier system lives in the private project repo and is cloned only with access granted.",
        "repo_ultron_link": "Open Ultron repo on GitHub →",
        "repo_project_link": "Master Sommelier project repo (private, access via Boss) →",
        "repo_project_note": "<code>operator_ultron/</code> is a separate clone of the Ultron repo, not a submodule of the project repo.",
        "repo_setup_note": "No “Universal Installment Agent”: <code>setup.py</code> installs dependencies (Python 3.11–3.13), and <code>core/installer.py</code> adds missing packages on launch. The full system also needs the project repo, configuration and services.",
        "repo_cmd_label": "Terminal: clone and set up Ultron (macOS/Linux):",
        "repo_cmd": "git clone https://github.com/John4-pixel2/Ultron.git\ncd Ultron\npython3.13 -m venv .venv\nsource .venv/bin/activate\npython setup.py\npython main.py",
        "repo_project_cmd_label": "Full system (private project repo):",
        "repo_project_cmd": "git clone -b ai-testing-experiment https://github.com/John4-pixel2/master-sommelier-hybrid.git",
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
        "code_short": "Suggest code",
        "code_title": "Suggest code",
        "code_lead": "Have a concrete code idea? Send it in three simple steps: fill in, submit, follow the status. We review it and only adopt it after explicit approval — never automatically.",
        "code_how": [
            "1 · Fill in: short title, language, description and code (optional file + test idea).",
            "2 · Review: your proposal goes straight into the owner's approval queue (dashboard) and we review it.",
            "3 · Decision: approved or rejected — you can see the status below on this page.",
        ],
        "code_progress_received": "1 Received",
        "code_progress_review": "2 In review",
        "code_progress_done": "3 Decision",
        "code_form_title": "Short title *",
        "code_form_title_ph": "e.g. Fix missing line in qna_eval",
        "code_form_lang": "Language *",
        "code_form_file": "File (optional)",
        "code_form_file_ph": "e.g. scripts/qna_eval.py",
        "code_form_desc": "What should the code do? *",
        "code_form_desc_ph": "Briefly explain: problem, desired behaviour, why it helps.",
        "code_form_code": "Code *",
        "code_form_code_ph": "Paste the code or diff here…",
        "code_form_tests": "Test idea (optional)",
        "code_form_tests_ph": "How can we verify it works?",
        "code_form_submit": "Submit proposal",
        "code_form_hint": "Stored confidentially and never executed automatically. Max. 20,000 characters of code.",
        "code_sent": "Your code proposal arrived — status: In review.",
        "code_errors": {
            "title": "Please provide a short title (3–100 characters).",
            "language": "Please choose a language.",
            "description": "Please describe (10–1,500 characters) what the code should do.",
            "code": "Please include code (1–20,000 characters).",
            "file": "The file path is too long (max. 160 characters).",
            "tests": "The test idea is too long (max. 600 characters).",
        },
        "code_list_heading": "Your code proposals",
        "code_list_empty": "No code proposals from you yet.",
        "code_status_pending": "In review",
        "code_status_approved": "Approved",
        "code_status_rejected": "Rejected",
        "code_status_executed": "Adopted",
        "code_status_failed": "Adopted",
        "code_feedback_label": "Feedback",
        "code_back_chat": "← Back to mentor chat",
        "code_nav_short": "Code proposal",
        "feedback_short": "How your feedback flows",
        "feedback_title": "How your feedback flows",
        "feedback_lead": "Transparent end to end: where your messages go, why they are evaluated and how they turn into improvements — never code changes without approval.",
        "feedback_flow_heading": "Your feedback chain",
        "feedback_flow": [
            "<strong>1 · Captured:</strong> Every chat message is logged with timestamp, mentor and question — in the gateway chat log <code>logs/ultron/gateway_chat.jsonl</code> (plus <code>logs/swarm/sommelier_chat.jsonl</code> when the Master Sommelier is consulted).",
            "<strong>2 · Visible:</strong> Questions appear in the dashboard under “Recent mentor/Ultron questions” and are mirrored to Supabase (push-only backup).",
            "<strong>3 · Evaluated:</strong> The hourly swarm cycle reads the last 24 h of mentor messages and passes them as context to the FreeLLM advisor; the advisor includes them in opportunity, risk and next step, and avoids repeating earlier or rejected proposals. Result: <code>logs/swarm/mentor_feedback_latest.json</code>.",
            "<strong>4 · Decided &amp; measured:</strong> Only the owner (Boss) applies changes after explicit OK (approval gate in dashboard/HUD). QnA evals (golden set, previous-run comparison, optional judge) and outcome checks after 24 h / 7 d show whether the change actually helped.",
        ],
        "feedback_why_heading": "Why this way?",
        "feedback_why": "Your feedback should make the system measurably better — in answers, proposals and priorities — but traceably and under human control. So it is first used as context and evaluation input, and only enters code, prompt context or tests after approval.",
        "feedback_note": "Important: chat messages do not automatically change code, train a model or get published. They are treated confidentially and used only for the evaluation described above.",
        "feedback_status_heading": "Your status",
        "feedback_own_count": "Your logged messages: <strong>{count}</strong>",
        "feedback_own_last": "Latest: {ts}",
        "feedback_own_none": "No messages from you logged yet.",
        "feedback_cycle": "Last swarm evaluation: {ts} · {total} mentor message(s) in the 24 h window, {own} of them from you.",
        "feedback_cycle_none": "The next swarm cycle will automatically include your messages.",
        "feedback_own_heading": "Your latest logged messages",
        "feedback_back_chat": "← Back to mentor chat",
        "feedback_back_portal": "← Back to portal",
        "chat_nav_feedback": "How feedback flows",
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
    repo_panel = f"""
<div class="panel" id="setup" style="margin-top:20px">
  <h2>{html.escape(t["repo_heading"])}</h2>
  <p>{html.escape(t["repo_lead"])}</p>
  <p style="display:flex;gap:10px;flex-wrap:wrap;margin:0 0 12px">
    <a class="btn" href="{ULTRON_REPO_URL}" target="_blank" rel="noopener noreferrer">{html.escape(t["repo_ultron_link"])}</a>
    <a class="btn" style="background:linear-gradient(135deg,#3a2a5e,#2b3b66)" href="{PROJECT_REPO_URL}" target="_blank" rel="noopener noreferrer">{html.escape(t["repo_project_link"])}</a>
  </p>
  <p class="hint">{t["repo_project_note"]} {t["repo_setup_note"]}</p>
  <h3 style="margin-top:14px">{html.escape(t["repo_cmd_label"])}</h3>
  <pre class="cmd">{html.escape(t["repo_cmd"])}</pre>
  <p class="hint" style="margin-top:10px">{html.escape(t["repo_project_cmd_label"])}</p>
  <pre class="cmd">{html.escape(t["repo_project_cmd"])}</pre>
</div>"""

    body = f"""
<div class="topnav"><span class="brand">{t["brand"]}</span><span>{_lang_switch(lang, "/")} &nbsp; <a href="#setup">{t["repo_short"]}</a> · <a href="/feedback?lang={lang}">{t["feedback_short"]}</a> · <a href="/agb?lang={lang}">{t["terms_short"]}</a></span></div>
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
{repo_panel}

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
<div class="panel" style="margin-bottom:18px">
  <h2 style="margin-top:0">{html.escape(t["greeting_heading"])}</h2>
  <p>{html.escape(t["greeting_text"])}</p>
  <p class="hint"><a href="/?lang={lang}">{t["terms_back"]}</a></p>
</div>
<article class="terms">
{terms.get("html") or f'<p>{html.escape(t["terms_missing"])}</p>'}
<p class="hint" style="margin-top:22px">{shown} <code>{html.escape(terms.get('sha256', ''))}</code></p>
</article>
"""
    return _page(f"{t['terms_short']} — Mentor Portal", body, lang)


def _read_jsonl_tail(path: Path, max_lines: int = 2000) -> list[dict]:
    try:
        lines = path.read_text(encoding="utf-8").splitlines()[-max_lines:]
    except OSError:
        return []
    records: list[dict] = []
    for line in lines:
        try:
            rec = json.loads(line)
        except Exception:
            continue
        if isinstance(rec, dict):
            records.append(rec)
    return records


def _mentor_feedback_status(user: str) -> dict:
    own: list[dict] = []
    client_id = f"mentor:{user}" if user else ""
    seen: set[tuple[str, str]] = set()
    if client_id:
        for path in MENTOR_CHAT_LOGS:
            for rec in _read_jsonl_tail(path):
                if str(rec.get("client") or "") != client_id:
                    continue
                question = str(rec.get("question") or "").strip()
                if not question:
                    continue
                ts = str(rec.get("timestamp") or "")
                key = (ts, question[:400])
                if key in seen:
                    continue
                seen.add(key)
                own.append({"timestamp": ts, "question": question[:200]})
    own.sort(key=lambda item: item["timestamp"], reverse=True)
    try:
        cycle = json.loads(MENTOR_FEEDBACK_STATE.read_text(encoding="utf-8"))
    except Exception:
        cycle = {}
    if not isinstance(cycle, dict):
        cycle = {}
    included = cycle.get("included") if isinstance(cycle.get("included"), list) else []
    own_included = sum(
        1
        for item in included
        if isinstance(item, dict)
        and (item.get("client") == client_id or item.get("mentor") == user)
    )
    return {
        "own_count": len(own),
        "own_last": own[0]["timestamp"] if own else "",
        "own_recent": own[:10],
        "cycle_updated_at": cycle.get("updated_at") or "",
        "cycle_total": cycle.get("total_messages"),
        "cycle_own": own_included,
    }


def render_feedback(user: str | None = None, lang: str = "de", display_name: str = "") -> str:
    lang = normalize_lang(lang)
    t = _I18N[lang]
    status = _mentor_feedback_status(user or "")
    flow_html = "".join(f"<li>{item}</li>" for item in t["feedback_flow"])
    if user:
        count_line = t["feedback_own_count"].format(count=status["own_count"])
        if status["own_last"]:
            count_line += " · " + html.escape(t["feedback_own_last"].format(ts=status["own_last"]))
        else:
            count_line = html.escape(t["feedback_own_none"])
        if status["cycle_updated_at"]:
            cycle_line = t["feedback_cycle"].format(
                ts=html.escape(str(status["cycle_updated_at"])),
                total=status["cycle_total"] if status["cycle_total"] is not None else "?",
                own=status["cycle_own"],
            )
        else:
            cycle_line = html.escape(t["feedback_cycle_none"])
        code_props = mentor_code_proposals(user)
        code_line = ""
        if code_props:
            pending_code = sum(1 for item in code_props if item.get("status") == "pending")
            code_line = (
                f'<p class="hint">{html.escape(t["code_list_heading"])}: {len(code_props)} '
                f'({html.escape(t["code_status_pending"])}: {pending_code}) — '
                f'<a href="/mentor/code?lang={lang}">{html.escape(t["code_short"])}</a></p>'
            )
        recent_html = ""
        if status["own_recent"]:
            items = "".join(
                f"<li><code>{html.escape(str(item['timestamp']))}</code> — {html.escape(item['question'])}</li>"
                for item in status["own_recent"]
            )
            recent_html = (
                f'<h3 style="margin-top:18px">{html.escape(t["feedback_own_heading"])}</h3>'
                f'<ul class="steps">{items}</ul>'
            )
        status_panel = f"""
  <div class="panel" style="margin-top:18px">
    <h2>{html.escape(t["feedback_status_heading"])}</h2>
    <p>{count_line}</p>
    <p class="hint">{cycle_line}</p>
    {code_line}
    {recent_html}
  </div>"""
        nav_back = f'<a href="/mentor?lang={lang}">{t["feedback_back_chat"]}</a> · <a href="/?lang={lang}">{t["feedback_back_portal"]}</a>'
    else:
        status_panel = ""
        nav_back = f'<a href="/?lang={lang}">{t["feedback_back_portal"]}</a>'
    body = f"""
<div class="topnav"><span class="brand">{t["brand"]}</span><span>{_lang_switch(lang, "/feedback")} &nbsp; {nav_back}</span></div>
<h1>{html.escape(t["feedback_title"])}</h1>
<p class="lead">{html.escape(t["feedback_lead"])}</p>
<div class="panel">
  <h2>{html.escape(t["feedback_flow_heading"])}</h2>
  <ol class="steps">{flow_html}</ol>
  <h2 style="margin-top:22px">{html.escape(t["feedback_why_heading"])}</h2>
  <p>{html.escape(t["feedback_why"])}</p>
  <p class="hint">{html.escape(t["feedback_note"])}</p>
</div>
{status_panel}
<footer>{t["footer"]}</footer>
"""
    return _page(f"{t['feedback_title']} — Ultron", body, lang)


CODE_LANGUAGES = {
    "python": "Python",
    "javascript": "JavaScript/TypeScript",
    "html": "HTML/CSS",
    "bash": "Bash",
    "other": "Andere / Other",
}

_CODE_STATUS_KEYS = {
    "pending": "code_status_pending",
    "approved": "code_status_approved",
    "rejected": "code_status_rejected",
    "executed": "code_status_executed",
    "failed": "code_status_failed",
}

_MENTOR_CODE_PATTERN = "mentor_code"


def _approvals_path(approvals_path: Path | None) -> Path:
    return Path(approvals_path) if approvals_path is not None else APPROVALS_PATH


def mentor_code_proposals(user: str, approvals_path: Path | None = None) -> list[dict]:
    """Return this mentor's code proposals (safe subset, newest first)."""
    from swarm.approvals import load_approvals

    if not user:
        return []
    store = load_approvals(_approvals_path(approvals_path))
    mine: list[dict] = []
    for item in (store.get("items") or {}).values():
        if not isinstance(item, dict):
            continue
        if item.get("kind") != _MENTOR_CODE_PATTERN:
            continue
        if item.get("submitted_by") != user and item.get("source") != f"mentor:{user}":
            continue
        mine.append(
            {
                "id": item.get("id"),
                "title": item.get("short_title") or item.get("title") or "",
                "language": item.get("language") or "",
                "file_path": item.get("file_path") or "",
                "status": item.get("status") or "pending",
                "submitted_at": item.get("submitted_at") or item.get("created_at") or "",
                "feedback": item.get("feedback") or "",
            }
        )
    mine.sort(key=lambda entry: str(entry.get("submitted_at") or ""), reverse=True)
    return mine


def submit_code_proposal(
    user: str,
    form: dict,
    approvals_path: Path | None = None,
) -> tuple[str | None, list[str]]:
    """Validate a mentor code proposal and queue it as pending approval item."""
    from swarm.approvals import proposal_key, upsert_pending_proposals

    title = str(form.get("title") or "").strip()
    language = str(form.get("language") or "").strip().lower()
    file_path = str(form.get("file_path") or "").strip()
    description = str(form.get("description") or "").strip()
    code = str(form.get("code") or "").strip()
    test_idea = str(form.get("test_idea") or "").strip()

    errors: list[str] = []
    if not (3 <= len(title) <= 100):
        errors.append("title")
    if language not in CODE_LANGUAGES:
        errors.append("language")
    if len(file_path) > 160:
        errors.append("file")
    if not (10 <= len(description) <= 1500):
        errors.append("description")
    if not (1 <= len(code) <= 20000):
        errors.append("code")
    if len(test_idea) > 600:
        errors.append("tests")
    if errors:
        return None, errors

    now = datetime.now().astimezone()
    submitted_at = now.isoformat(timespec="seconds")
    full_title = f"Mentor-Codevorschlag: {title}"
    proposal_id = proposal_key(f"mentor_code:{user}:{title}:{submitted_at}")
    action = "modify" if file_path else "add"
    proposal = {
        "id": proposal_id,
        "title": full_title[:140],
        "short_title": title,
        "description": (
            f"**Von Mentor `{user}`** · {submitted_at}\n\n"
            f"**Sprache:** {CODE_LANGUAGES[language]} · "
            f"**Datei:** `{file_path or 'offen'}`\n\n"
            f"**Was soll der Code tun?**\n{description}"
            + (f"\n\n**Testidee:** {test_idea}" if test_idea else "")
            + "\n\n**Hinweis:** Mentor-Code wird nie automatisch ausgeführt. "
            "Freigabe bedeutet: manuell prüfen und übernehmen."
        ),
        "pattern_description": f"Mentor-Code ({CODE_LANGUAGES[language]}) · {file_path or 'ohne Datei'}",
        "pattern_type": _MENTOR_CODE_PATTERN,
        "kind": _MENTOR_CODE_PATTERN,
        "source": f"mentor:{user}",
        "submitted_by": user,
        "submitted_at": submitted_at,
        "language": language,
        "file_path": file_path,
        "code": code,
        "test_idea": test_idea,
        "changes": [
            {
                "file_path": file_path,
                "action": action,
                "description": description[:300],
                "code_preview": code,
            }
        ],
        "tests": [test_idea] if test_idea else [],
        "rollback_plan": "Keine automatische Ausführung — manueller Review durch den Boss.",
        "estimated_effort_hours": 0.5,
        "expected_roi": 0,
        "human_approval_required": True,
    }
    upsert_pending_proposals(
        _approvals_path(approvals_path),
        [proposal],
        run_id=f"mentor:{user}:{submitted_at}",
    )
    return proposal_id, []


def _render_status_badge(status: str, t: dict) -> str:
    key = _CODE_STATUS_KEYS.get(status, "code_status_pending")
    cls = "badge-approved" if status in {"approved", "executed", "failed"} else (
        "badge-rejected" if status == "rejected" else "badge-pending"
    )
    return f'<span class="badge {cls}">{html.escape(t[key])}</span>'


def render_code_proposal_form(
    user: str,
    lang: str = "de",
    display_name: str = "",
    values: dict | None = None,
    errors: list[str] | None = None,
    sent: bool = False,
) -> str:
    lang = normalize_lang(lang)
    t = _I18N[lang]
    values = values or {}
    errors = errors or []
    proposals = mentor_code_proposals(user)
    err_html = "".join(
        f'<div class="err">{html.escape(t["code_errors"].get(code, code))}</div>'
        for code in errors
    )
    sent_html = f'<div class="ok">{html.escape(t["code_sent"])}</div>' if sent else ""
    options = "".join(
        f'<option value="{key}"{" selected" if str(values.get("language") or "python") == key else ""}>'
        f'{html.escape(label)}</option>'
        for key, label in CODE_LANGUAGES.items()
    )
    how_html = "".join(f"<li>{html.escape(item)}</li>" for item in t["code_how"])
    if proposals:
        latest_status = proposals[0].get("status", "pending")
        done_review = latest_status != "pending"
        done_decided = latest_status in {"approved", "rejected", "executed", "failed"}
        progress_html = (
            '<ul class="progress">'
            f'<li class="done">{html.escape(t["code_progress_received"])}</li>'
            f'<li class="{"done" if done_review else "current"}">{html.escape(t["code_progress_review"])}</li>'
            f'<li class="{"done" if done_decided else ""}">{html.escape(t["code_progress_done"])}</li>'
            "</ul>"
        )
        items = "".join(
            f'<li><strong>{html.escape(str(item["title"]))}</strong> {_render_status_badge(str(item["status"]), t)}'
            f'<div class="meta">{html.escape(str(item["submitted_at"]))}'
            + (f' · {html.escape(str(item["file_path"]))}' if item.get("file_path") else "")
            + (f' · {html.escape(t["code_feedback_label"])}: {html.escape(str(item["feedback"]))}' if item.get("feedback") else "")
            + "</div></li>"
            for item in proposals
        )
        list_html = (
            f'<div class="panel" style="margin-top:18px"><h2>{html.escape(t["code_list_heading"])}</h2>'
            f'{progress_html}<ul class="proplist">{items}</ul></div>'
        )
    else:
        list_html = (
            f'<div class="panel" style="margin-top:18px"><h2>{html.escape(t["code_list_heading"])}</h2>'
            f'<p class="hint">{html.escape(t["code_list_empty"])}</p></div>'
        )
    body = f"""
<div class="topnav"><span class="brand">{t["brand"]}</span><span>{_lang_switch(lang, "/mentor/code")} &nbsp; <a href="/mentor?lang={lang}">{t["code_back_chat"]}</a></span></div>
<h1>{html.escape(t["code_title"])}</h1>
<p class="lead">{html.escape(t["code_lead"])}</p>
<div class="panel">
  <ol class="steps">{how_html}</ol>
</div>
<div class="panel" style="margin-top:18px">
  {sent_html}{err_html}
  <form class="codeform" method="post" action="/mentor/code?lang={lang}">
    <input type="hidden" name="lang" value="{lang}">
    <label>{html.escape(t["code_form_title"])}<input type="text" name="title" maxlength="100" required value="{html.escape(str(values.get('title') or ''))}" placeholder="{html.escape(t['code_form_title_ph'])}"></label>
    <div class="row">
      <label>{html.escape(t["code_form_lang"])}<select name="language">{options}</select></label>
      <label>{html.escape(t["code_form_file"])}<input type="text" name="file_path" maxlength="160" value="{html.escape(str(values.get('file_path') or ''))}" placeholder="{html.escape(t['code_form_file_ph'])}"></label>
    </div>
    <label>{html.escape(t["code_form_desc"])}<textarea name="description" maxlength="1500" required placeholder="{html.escape(t['code_form_desc_ph'])}">{html.escape(str(values.get('description') or ''))}</textarea></label>
    <label>{html.escape(t["code_form_code"])}<textarea class="code" name="code" maxlength="20000" required spellcheck="false" placeholder="{html.escape(t['code_form_code_ph'])}">{html.escape(str(values.get('code') or ''))}</textarea></label>
    <label>{html.escape(t["code_form_tests"])}<textarea name="test_idea" maxlength="600" placeholder="{html.escape(t['code_form_tests_ph'])}">{html.escape(str(values.get('test_idea') or ''))}</textarea></label>
    <button class="btn" type="submit">{html.escape(t["code_form_submit"])}</button>
    <p class="hint">{html.escape(t["code_form_hint"])}</p>
  </form>
</div>
{list_html}
<footer>{t["footer"]}</footer>
"""
    return _page(f"{t['code_title']} — Ultron", body, lang)


def _mentor_chat_js(t: dict) -> str:
    js = """
const log=document.getElementById('log'),f=document.getElementById('f'),q=document.getElementById('q'),sm=document.getElementById('sm');
const T=__T__;
function add(cls,txt){const d=document.createElement('div');d.className=cls;const s=String(txt||'');const re=/https?:\\/\\/[^\\s<>"']+/g;let last=0,m;while((m=re.exec(s))){if(m.index>last)d.appendChild(document.createTextNode(s.slice(last,m.index)));const a=document.createElement('a');a.href=m[0];a.target='_blank';a.rel='noopener noreferrer';a.textContent=m[0];d.appendChild(a);last=m.index+m[0].length}if(last<s.length)d.appendChild(document.createTextNode(s.slice(last)));log.appendChild(d);log.scrollTop=log.scrollHeight}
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
  <span>{_lang_switch(lang, "/mentor")} &nbsp; <a href="/?lang={lang}">{t["chat_nav_portal"]}</a> · <a href="/mentor/code?lang={lang}">{t["code_nav_short"]}</a> · <a href="/feedback?lang={lang}">{t["chat_nav_feedback"]}</a> · <a href="/agb?lang={lang}">{t["terms_short"]}</a> · <form method="post" action="/mentor/logout" style="display:inline"><button class="link" type="submit">{t["logout"]}</button></form></span>
</div>
<h1>{html.escape(t["chat_title"])}</h1>
<p class="lead">{lead}</p>
<p style="margin:-10px 0 16px"><a class="btn" href="/mentor/code?lang={lang}">💡 {t["code_short"]}</a></p>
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
    elif cmd in ("disable", "lock") and len(args) >= 2:
        print("Mentor gesperrt:", disable_mentor(args[1]))
    elif cmd in ("enable", "unlock") and len(args) >= 2:
        print("Mentor entsperrt:", enable_mentor(args[1]))
    elif cmd in ("delete", "remove") and len(args) >= 2:
        print("Mentor gelöscht:", delete_mentor(args[1]))
    elif cmd == "list":
        for m in list_mentors():
            status = "[GESPERRT]" if m['disabled'] else ""
            print(f"{m['username']}\t{m['display_name'] or '-'}\tseit {m['created_at']}\t{status}")
    else:
        sys.exit("Unbekannter Befehl. Nutzung: add <username> [--name ...] | passwd <username> | name <username> <Anzeigename> | disable <username> | enable <username> | delete <username> | list")


if __name__ == "__main__":
    _cli()
