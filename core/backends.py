"""Bridge between Ultron and the Mastersommelier backend services.

Endpoints and credentials live in config/backends.json.
Secrets are never stored here: API keys are read from the project's .env.
"""
from __future__ import annotations

import json
import os
from pathlib import Path

from core.lazy import lazy_module
requests = lazy_module("requests")

BASE_DIR = Path(__file__).resolve().parent.parent
CONFIG_PATH = BASE_DIR / "config" / "backends.json"

_token_cache: dict[str, str] = {}


def load_config() -> dict:
    try:
        return json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
    except Exception:
        return {"endpoints": {}}


def _read_env(project_root: str, env_file: str = ".env") -> dict:
    values: dict[str, str] = {}
    try:
        text = (Path(project_root) / env_file).read_text(encoding="utf-8", errors="ignore")
    except OSError:
        return values
    for line in text.splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, val = line.split("=", 1)
        values[key.strip()] = val.strip().strip('"').strip("'")
    return values


def _env_value(name: str, cfg: dict) -> str:
    if not name:
        return ""
    env = _read_env(cfg.get("project_root", ""), cfg.get("env_file", ".env"))
    return env.get(name) or os.getenv(name, "")


def get_endpoint(name: str) -> dict:
    cfg = load_config()
    ep = dict(cfg.get("endpoints", {}).get(name, {}))
    if not ep:
        return {}
    env_url = _env_value(ep.get("base_url_env", ""), cfg)
    if env_url:
        ep["base_url"] = env_url
    ep["base_url"] = str(ep.get("base_url", "")).rstrip("/")
    ep["_key"] = _env_value(ep.get("key_env", ""), cfg) or ep.get("api_key", "")
    return ep


def request_json(method: str, url: str, payload: dict | None = None,
                 headers: dict | None = None, timeout: int = 20):
    """Returns (ok, status_code, data_or_error_text)."""
    try:
        resp = requests.request(method, url, json=payload, headers=headers or {}, timeout=timeout)
    except requests.RequestException as exc:
        return False, 0, str(exc)
    if resp.status_code >= 400:
        return False, resp.status_code, f"HTTP {resp.status_code}: {resp.text[:300]}"
    try:
        return True, resp.status_code, resp.json()
    except ValueError:
        return True, resp.status_code, resp.text[:300]


def _pool_activity() -> str:
    """Short FreeLLMAPI usage summary (last 5 min) for proactive rate-limit awareness."""
    db = BASE_DIR.parent / "freellmapi" / "server" / "data" / "freeapi.db"
    if not db.exists():
        return ""
    try:
        import sqlite3

        con = sqlite3.connect(f"file:{db}?mode=ro", uri=True, timeout=2)
        try:
            rows = dict(con.execute(
                "SELECT status, COUNT(*) FROM requests "
                "WHERE created_at >= datetime('now','-5 minutes') GROUP BY status"
            ).fetchall())
            last_min = con.execute(
                "SELECT COUNT(*) FROM requests WHERE created_at >= datetime('now','-1 minute')"
            ).fetchone()[0]
        finally:
            con.close()
    except Exception:
        return ""
    ok = rows.get("success", 0)
    err = rows.get("error", 0)
    summary = f"5min: {ok} ok / {err} Fehler · 1min: {last_min} Req"
    if last_min >= 100:
        summary += " ⚠️ RPM hoch"
    return summary


def probe_endpoint(name: str) -> dict:
    ep = get_endpoint(name)
    result = {"name": name, "label": name, "url": "", "ok": False, "detail": ""}
    if not ep or not ep.get("base_url"):
        result["detail"] = "nicht konfiguriert"
        return result
    result["label"] = ep.get("label", name)
    result["url"] = ep["base_url"]
    headers = {}
    if ep.get("_key"):
        headers["Authorization"] = f"Bearer {ep['_key']}"
    ok, _status, data = request_json(
        "GET", ep["base_url"] + ep.get("health_path", ""), headers=headers, timeout=4
    )
    result["ok"] = ok
    if not ok:
        result["detail"] = str(data)[:200]
    elif name == "ollama" and isinstance(data, dict):
        names = [m.get("name", "?") for m in data.get("models", [])]
        result["detail"] = f"{len(names)} Modelle: {', '.join(names[:6])}"
    elif name == "free_llm" and isinstance(data, dict):
        activity = _pool_activity()
        result["detail"] = f"{len(data.get('data', []))} Modelle verfügbar" + (
            f" · {activity}" if activity else ""
        )
    elif isinstance(data, dict):
        result["detail"] = str(data.get("status") or data.get("message") or "reachable")
    else:
        result["detail"] = "reachable"
    return result


def probe_all() -> list[dict]:
    names = list(load_config().get("endpoints", {}).keys())
    return [probe_endpoint(n) for n in names]


def sommelier_login(ep: dict):
    """Returns (ok, token_or_error)."""
    url = ep["base_url"] + ep.get("login_path", "/api/auth/login")
    cfg = load_config()
    password = _env_value("SOMMELIER_ADMIN_PASSWORD", cfg) or ep.get("password", "")
    ok, _status, data = request_json(
        "POST", url,
        payload={"username": ep.get("username", "admin"), "password": password},
        headers={"Content-Type": "application/json"}, timeout=8,
    )
    if not ok or not isinstance(data, dict) or not data.get("access_token"):
        return False, str(data)[:300]
    _token_cache[ep["base_url"]] = data["access_token"]
    return True, data["access_token"]


def sommelier_request(path_key: str, payload: dict | None = None,
                      method: str = "POST", timeout: int = 90):
    """Signed request against the Master Sommelier API. Returns (ok, data_or_error)."""
    ep = get_endpoint("master_sommelier")
    if not ep or not ep.get("base_url"):
        return False, "Master-Sommelier-Endpoint ist nicht konfiguriert (config/backends.json)."
    path = ep.get(path_key, "")
    if not path:
        return False, f"Pfad '{path_key}' fehlt in config/backends.json."
    url = ep["base_url"] + path

    token = _token_cache.get(ep["base_url"])
    if not token:
        ok, info = sommelier_login(ep)
        if not ok:
            return False, f"Login fehlgeschlagen: {info}"
        token = info

    headers = {"Content-Type": "application/json", "Authorization": f"Bearer {token}"}
    ok, status, data = request_json(method, url, payload=payload, headers=headers, timeout=timeout)
    if status == 401:
        ok_l, info = sommelier_login(ep)
        if not ok_l:
            return False, f"Login fehlgeschlagen: {info}"
        headers["Authorization"] = f"Bearer {info}"
        ok, status, data = request_json(method, url, payload=payload, headers=headers, timeout=timeout)
    return ok, data


_POOL_FALLBACK_MODELS = [
    "nvidia/nemotron-3-nano-omni-30b-a3b-reasoning:free",
    "openai/gpt-oss-20b",
    "gemini-2.5-flash",
    "openai-fast",
    "mistral-small-latest",
]


def free_llm_chat(messages: list[dict], model: str | None = None, timeout: int = 90):
    """OpenAI-compatible chat via the FreeLLMAPI pool. Returns (ok, text_or_error)."""
    ep = get_endpoint("free_llm")
    if not ep or not ep.get("base_url"):
        return False, "FreeLLM-Endpoint ist nicht konfiguriert (config/backends.json)."
    headers = {"Content-Type": "application/json"}
    if ep.get("_key"):
        headers["Authorization"] = f"Bearer {ep['_key']}"
    url = ep["base_url"].rstrip("/") + "/chat/completions"

    primary = model or ep.get("default_model", "auto")
    models_to_try = [primary] + [
        m for m in (ep.get("fallback_models") or _POOL_FALLBACK_MODELS) if m != primary
    ]
    last_err = ""
    for mdl in models_to_try:
        payload = {
            "model": mdl,
            "messages": messages,
            "temperature": 0.4,
        }
        ok, status, data = request_json("POST", url, payload=payload, headers=headers, timeout=timeout)
        if not ok and status >= 500:
            ok, status, data = request_json("POST", url, payload=payload, headers=headers, timeout=timeout)
        if not ok:
            last_err = str(data)
            continue
        try:
            content = data["choices"][0]["message"]["content"]
        except (KeyError, IndexError, TypeError):
            last_err = f"Unerwartete Antwort vom FreeLLM-Pool: {str(data)[:200]}"
            continue
        return True, (content or "").strip()
    return False, last_err
