"""Ultron HTTP Gateway — lokale, token-freie Brücke zwischen Dashboard/Mentor und Ultron.

Start:  python gateway.py            (bindet nur 127.0.0.1:8010)
        ULTRON_GATEWAY_PORT=8010 ULTRON_GATEWAY_RPM=30 python gateway.py

Endpunkte:
  GET  /          Mini-Chatseite (als Link aus dem Master-Sommelier-Dashboard nutzbar)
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
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

BASE_DIR = Path(__file__).resolve().parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from core.llm_client import call_unified  # noqa: E402

HOST = "127.0.0.1"
PORT = int(os.getenv("ULTRON_GATEWAY_PORT", "8010") or "8010")
RPM = int(os.getenv("ULTRON_GATEWAY_RPM", "30") or "30")
MAX_QUESTION_CHARS = 2000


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


def _live_context() -> str:
    """Kurzfaktischer Projektstand (Freigaben, letzter Swarm-Lauf) für treffsicherere Antworten."""
    lines: list[str] = []
    try:
        store = json.loads((BASE_DIR.parent / "data" / "swarm_approvals.json").read_text(encoding="utf-8"))
        pending = [v for v in (store.get("items") or {}).values()
                   if isinstance(v, dict) and v.get("status") == "pending"]
        if pending:
            titles = "; ".join(str(p.get("title") or "?")[:60] for p in pending[:6])
            lines.append(f"Offene Freigaben ({len(pending)}): {titles}")
    except Exception:
        pass
    try:
        latest = json.loads((BASE_DIR.parent / "logs" / "swarm" / "latest.json").read_text(encoding="utf-8"))
        if isinstance(latest, dict) and latest.get("status"):
            lines.append(f"Letzter Swarm-Lauf: {latest.get('status')} ({latest.get('started_at', '?')})")
    except Exception:
        pass
    return "\n".join(lines)


def _system_prompt() -> str:
    prompt = (
        "Du bist Ultron, Operator- und SEO-Partner von Johannes im Projekt "
        "'Master Sommelier'. Antworte knapp, sachlich und auf Deutsch. "
        "Erst das Fazit, dann höchstens 3 kurze Punkte. Nenne keine Zahlen, die nicht "
        "im Kontext stehen; wenn dir Daten fehlen, sag das in einem Satz. "
        "Du wirst aus dem Swarm-Control-Center (Streamlit) oder von einem Mentor gefragt."
    )
    briefing = BASE_DIR / "core" / "project_briefing.md"
    try:
        text = briefing.read_text(encoding="utf-8").strip()
        if text:
            prompt += "\n\nProjekt-Kontext:\n" + text[:1800]
    except OSError:
        pass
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
    """One short A2A turn: asks the Master Sommelier's knowledge base (no LLM cost)."""
    try:
        from core import backends

        ok, data = backends.sommelier_request(
            "swarm_execute_path",
            {"command": f"/ask Sommelier {question}", "priority": "medium"},
            timeout=25,
        )
        return _extract_text(data).strip()[:1500] if ok else ""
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


def ask_ultron(question: str, with_sommelier: bool = False) -> tuple[str, int, bool]:
    t0 = time.time()
    system = _system_prompt()
    consulted = False
    if with_sommelier:
        kb = _consult_sommelier(question)
        if kb:
            consulted = True
            system += (
                "\n\nAussage des Master Sommelier (Projekt-Wissensbasis):\n"
                + kb
                + "\nNutze sie, wenn passend; erfinde nichts hinzu."
            )
    res = call_unified(question, system=system, timeout=45)
    answer = (res.get("content") or "").strip()
    return answer, int((time.time() - t0) * 1000), consulted


_PAGE = """<!doctype html>
<html lang="de"><head><meta charset="utf-8"><title>Ultron — Operator Gateway</title>
<style>
  body{margin:0;min-height:100vh;background:radial-gradient(circle at 20% 0%,#1b1030,#080810 60%);
       color:#e8e8f0;font-family:ui-monospace,Menlo,monospace;display:flex;justify-content:center}
  main{width:min(820px,94vw);padding:28px 16px 60px}
  h1{font-weight:600;letter-spacing:.04em;color:#c9a7ff}
  #log{border:1px solid #33244d;border-radius:10px;padding:14px;min-height:180px;white-space:pre-wrap;
       background:#0d0a16cc;margin-bottom:12px}
  .me{color:#7fd7ff}.bot{color:#d8c7ff}.meta{color:#6b6285;font-size:11px}
  form{display:flex;gap:8px;align-items:center}
  input{flex:1;padding:10px;border-radius:8px;border:1px solid #33244d;background:#120e1d;color:#eee}
  input[type=checkbox]{flex:0}
  label{font-size:12px;color:#9f97b5;white-space:nowrap}
  button{padding:10px 16px;border-radius:8px;border:0;background:#7a4dff;color:#fff;cursor:pointer}
</style></head><body><main>
<h1>ULTRON · Operator Gateway</h1>
<div id="log"></div>
<form id="f"><input id="tk" type="password" placeholder="Gateway-Token" autocomplete="off" style="flex:0 0 170px"><input id="q" placeholder="Frage an Ultron…" autocomplete="off">
<label><input type="checkbox" id="sm"> Master Sommelier befragen</label><button>Fragen</button></form>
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
        for k, v in (extra or {}).items():
            self.send_header(k, v)
        self.end_headers()
        self.wfile.write(body)

    def _json(self, status: int, payload: dict, extra: dict | None = None):
        self._send(status, json.dumps(payload, ensure_ascii=False).encode("utf-8"),
                   "application/json; charset=utf-8", extra)

    def _authorized(self, query: dict) -> bool:
        supplied = (self.headers.get("X-Ultron-Token") or "").strip()
        if not supplied:
            auth = self.headers.get("Authorization") or ""
            if auth.lower().startswith("bearer "):
                supplied = auth[7:].strip()
        if not supplied:
            supplied = (query.get("token") or [""])[0]
        return bool(supplied) and hmac.compare_digest(supplied, GATEWAY_TOKEN)

    def do_GET(self):
        path = self.path.split("?", 1)[0]
        if path in ("/", "/index.html"):
            self._send(200, _PAGE.encode("utf-8"), "text/html; charset=utf-8")
        elif path == "/health":
            self._json(200, {"status": "ok", "service": "ultron-gateway", "rpm_limit": RPM})
        else:
            self._json(404, {"detail": "not found"})

    def do_POST(self):
        parsed = urlparse(self.path)
        if parsed.path not in ("/ask", "/dialog"):
            self._json(404, {"detail": "not found"})
            return
        if not self._authorized(parse_qs(parsed.query)):
            self._json(401, {"detail": "Gateway-Token fehlt oder ungültig (Header X-Ultron-Token)"})
            return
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
        except Exception:
            self._json(400, {"detail": "invalid json"})
            return
        if not question:
            self._json(400, {"detail": "question fehlt"})
            return
        try:
            answer, elapsed_ms, consulted = ask_ultron(question, with_sommelier=with_sommelier)
            client = str(self.headers.get("X-Ultron-Client") or "gateway")[:60]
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
