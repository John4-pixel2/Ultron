"""project_library.py — curated catalog of project pages, scripts and venvs.

Deterministic search/list/open/locate over core/project_library.json. Opening a
page uses the same native browser opener as browser_control.go_to (the user's
own profile). Locate scans the project tree for venvs (pyvenv.cfg) and resolves
cataloged scripts to exact paths, interpreters and start commands.
"""
from __future__ import annotations

import json
import os
import re
from pathlib import Path
from typing import Any

BASE_DIR = Path(__file__).resolve().parent.parent
LIBRARY_PATH = BASE_DIR / "core" / "project_library.json"
_DEFAULT_ROOT = BASE_DIR.parent

_SKIP_DIRS = frozenset({
    ".git", "node_modules", "_archive", ".next", "dist", "build",
    "__pycache__", ".sandbox", ".mypy_cache", ".pytest_cache", "site-packages",
})
_MAX_SCAN_DEPTH = 4
_TOKEN_RE = re.compile(r"[a-z0-9äöüß]+")


def _log(player, text: str) -> None:
    print(f"[ProjectLibrary] {text[:120]}")
    if player is not None and hasattr(player, "write_log"):
        try:
            player.write_log(f"SYS: {text}")
        except Exception:
            pass


def _tokens(text: Any) -> list[str]:
    return _TOKEN_RE.findall(str(text or "").lower())


def _load_library(path: str | Path | None = None) -> dict:
    p = Path(path) if path else LIBRARY_PATH
    data = json.loads(p.read_text(encoding="utf-8"))
    if not isinstance(data, dict) or not isinstance(data.get("entries"), list):
        raise ValueError("project_library.json: 'entries' list fehlt")
    return data


def _entries(data: dict) -> list[dict]:
    return [
        e for e in data.get("entries", [])
        if isinstance(e, dict) and str(e.get("id") or "").strip()
    ]


def _view(entry: dict) -> dict:
    keys = (
        "id", "name", "kind", "status", "description", "keywords",
        "url", "urls", "scripts", "venv", "start", "log", "notes",
    )
    return {k: entry[k] for k in keys if k in entry}


def _score_entry(entry: dict, tokens: list[str]) -> int:
    if not tokens:
        return 0
    entry_id = str(entry.get("id") or "").lower()
    name = str(entry.get("name") or "").lower()
    keywords = [str(k).lower() for k in entry.get("keywords") or []]
    extra = " ".join(
        str(entry.get(k) or "") for k in ("description", "kind", "status", "start", "notes")
    ).lower()
    scripts = " ".join(str(s) for s in entry.get("scripts") or []).lower()
    score = 0
    for token in tokens:
        if token == entry_id or token in _tokens(name):
            score += 6
        elif token in entry_id or token in name:
            score += 3
        if token in keywords:
            score += 4
        elif any(token in k for k in keywords if len(token) >= 3):
            score += 2
        if token in extra or token in scripts:
            score += 1
    return score


def _search(entries: list[dict], query: str, limit: int = 10) -> list[dict]:
    tokens = _tokens(query)
    if not tokens:
        return entries[:limit]
    scored = []
    for idx, entry in enumerate(entries):
        score = _score_entry(entry, tokens)
        if score > 0:
            scored.append((-score, idx, entry))
    scored.sort(key=lambda item: (item[0], item[1]))
    return [entry for _s, _i, entry in scored[:limit]]


def _target_url(entry: dict, target: str | None = None) -> str:
    urls = entry.get("urls") if isinstance(entry.get("urls"), dict) else {}
    if target:
        wanted = str(target).strip().lower()
        for key, value in urls.items():
            if str(key).lower() == wanted:
                return str(value or "").strip()
        return ""
    primary = str(entry.get("url") or "").strip()
    if primary:
        return primary
    if urls:
        if "local" in urls:
            return str(urls["local"] or "").strip()
        return str(next(iter(urls.values())) or "").strip()
    return ""


def _open_url(url: str) -> str:
    try:
        from actions.browser_control import _open_native
    except Exception:
        from browser_control import _open_native  # type: ignore
    return _open_native(url, None)


def _venv_python(venv_dir: Path) -> Path | None:
    for rel in ("bin/python", "bin/python3", "Scripts/python.exe"):
        candidate = venv_dir / rel
        if candidate.is_file():
            return candidate
    return None


def _scan_venvs(root: Path) -> list[dict]:
    found: list[dict] = []
    root = root.resolve()
    for dirpath, dirnames, filenames in os.walk(
        root, followlinks=False, onerror=lambda _e: None
    ):
        current = Path(dirpath)
        try:
            rel_dir = current.relative_to(root)
            depth = len(rel_dir.parts)
        except ValueError:
            dirnames[:] = []
            continue
        if "pyvenv.cfg" in filenames:
            python = _venv_python(current)
            found.append({
                "path": str(rel_dir) if str(rel_dir) != "." else ".",
                "abs_path": str(current),
                "pyvenv_cfg": str((current / "pyvenv.cfg").relative_to(root)),
                "python": str(python.relative_to(root)) if python else "",
                "python_abs": str(python) if python else "",
                "python_exists": bool(python),
            })
            dirnames[:] = []
            continue
        if depth >= _MAX_SCAN_DEPTH:
            dirnames[:] = []
            continue
        dirnames[:] = sorted(
            name for name in dirnames
            if name not in _SKIP_DIRS
            and not os.path.islink(os.path.join(dirpath, name))
        )
    return sorted(found, key=lambda item: item["path"])


def _resolve_root(params: dict, data: dict) -> Path:
    raw = str(params.get("path") or "").strip()
    base = Path(raw).expanduser() if raw else Path(
        str(data.get("project_root") or _DEFAULT_ROOT)
    ).expanduser()
    try:
        return base.resolve()
    except Exception:
        return base.absolute()


def _locate(entries: list[dict], root: Path, query: str) -> dict:
    selected = _search(entries, query, limit=50) if query.strip() else entries
    resolved = []
    for entry in selected:
        targets = []
        for rel in entry.get("scripts") or []:
            rel_s = str(rel or "").strip()
            if not rel_s:
                continue
            path = root / rel_s
            targets.append({
                "path": rel_s,
                "abs_path": str(path),
                "exists": path.exists(),
            })
        venv_rel = str(entry.get("venv") or "").strip()
        venv_info = None
        if venv_rel:
            venv_dir = root / venv_rel
            python = _venv_python(venv_dir) if venv_dir.is_dir() else None
            venv_info = {
                "path": venv_rel,
                "abs_path": str(venv_dir),
                "exists": (venv_dir / "pyvenv.cfg").is_file(),
                "python": str(python.relative_to(root)) if python else "",
                "python_abs": str(python) if python else "",
            }
        resolved.append({
            "id": entry.get("id"),
            "name": entry.get("name"),
            "kind": entry.get("kind"),
            "status": entry.get("status"),
            "scripts": targets,
            "venv": venv_info,
            "start": entry.get("start", ""),
            "url": entry.get("url", ""),
            "urls": entry.get("urls", {}),
        })
    venvs = _scan_venvs(root)
    return {
        "status": "ok",
        "project_root": str(root),
        "query": query,
        "venv_count": len(venvs),
        "venvs": venvs,
        "entry_count": len(resolved),
        "entries": resolved,
    }


def project_library_handler(parameters: dict | None = None, player=None, **kwargs) -> str:
    params = parameters or {}
    action = str(params.get("action") or "search").strip().lower()

    try:
        data = _load_library()
    except Exception as exc:
        return json.dumps(
            {"status": "error", "error": f"Projekt-Bibliothek nicht lesbar: {exc}"},
            ensure_ascii=False,
        )
    entries = _entries(data)

    if action in ("list", "all"):
        compact = [
            {
                "id": e.get("id"),
                "name": e.get("name"),
                "kind": e.get("kind"),
                "status": e.get("status"),
                "url": e.get("url", ""),
                "urls": e.get("urls", {}),
                "scripts": e.get("scripts", []),
            }
            for e in entries
        ]
        return json.dumps(
            {"status": "ok", "count": len(compact), "entries": compact},
            ensure_ascii=False,
        )

    if action in ("search", "find", "query"):
        query = str(params.get("query") or params.get("q") or "").strip()
        matches = _search(entries, query, limit=10)
        views = [_view(e) for e in matches]
        out = {"status": "ok", "query": query, "count": len(views), "entries": views}
        if not views:
            out["hint"] = "Keine Treffer; action=list zeigt alle Einträge."
        return json.dumps(out, ensure_ascii=False)

    if action in ("open", "oeffnen", "öffnen"):
        entry_id = str(params.get("id") or "").strip()
        query = str(params.get("query") or "").strip()
        entry = None
        if entry_id:
            entry = next(
                (e for e in entries if str(e.get("id") or "").lower() == entry_id.lower()),
                None,
            )
        elif query:
            matches = _search(entries, query, limit=1)
            entry = matches[0] if matches else None
        if entry is None:
            return json.dumps(
                {"status": "error", "error": "Eintrag nicht gefunden (id oder query angeben)."},
                ensure_ascii=False,
            )
        target = str(params.get("target") or "").strip() or None
        url = _target_url(entry, target)
        if not url:
            urls = entry.get("urls") if isinstance(entry.get("urls"), dict) else {}
            available = ", ".join(sorted(urls.keys()))
            detail = f" (verfügbar: {available})" if available else " (Eintrag hat keine URL)"
            suffix = f" für target '{target}'" if target else ""
            return json.dumps(
                {
                    "status": "error",
                    "error": f"Eintrag '{entry.get('id')}' hat keine URL{suffix}{detail}.",
                },
                ensure_ascii=False,
            )
        if not re.match(r"^https?://", url, re.IGNORECASE):
            return json.dumps(
                {"status": "error", "error": f"Ungültige URL im Katalog: {url}"},
                ensure_ascii=False,
            )
        opened = _open_url(url)
        _log(player, f"Projekt-Bibliothek öffnet {entry.get('id')}: {url}")
        return json.dumps(
            {
                "status": "ok",
                "entry": {
                    "id": entry.get("id"),
                    "name": entry.get("name"),
                    "kind": entry.get("kind"),
                    "status": entry.get("status"),
                    "url": url,
                },
                "opened": opened,
            },
            ensure_ascii=False,
        )

    if action in ("locate", "find_paths", "paths"):
        root = _resolve_root(params, data)
        if not root.is_dir():
            return json.dumps(
                {"status": "error", "error": f"Pfad nicht gefunden: {root}"},
                ensure_ascii=False,
            )
        query = str(params.get("query") or params.get("q") or "").strip()
        return json.dumps(_locate(entries, root, query), ensure_ascii=False)

    return json.dumps(
        {
            "status": "error",
            "error": f"Unbekannte Aktion: {action} (search | list | open | locate)",
        },
        ensure_ascii=False,
    )


TOOL = {
    "name": "project_library",
    "description": (
        "Curated project library for the Master Sommelier project: verified pages/endpoints "
        "(Mentor portal/gateway :8010, Swarm dashboard :8501, API :8000, FreeLLM :3001, legacy "
        "dashboards :8502-:8504), data (Weinregal JSON), repos, scripts and venvs. "
        "Actions: search (query), list, open (id or query; optional target e.g. local/chat/"
        "tailscale/health; opens the catalog URL in the native browser), locate (optional path/query; "
        "scans for venvs incl. python interpreter and resolves entry scripts/start commands). "
        "Use after sommelier_ask for requests like 'open the Weinregal/portal/dashboard' or "
        "'where are the scripts/venvs'; report only cataloged URLs and real paths."
    ),
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "action": {
                "type": "STRING",
                "description": "search (default) | list | open | locate",
            },
            "query": {
                "type": "STRING",
                "description": "Search terms, e.g. 'weinregal', 'mentor portal', 'swarm dashboard', 'venv'",
            },
            "id": {
                "type": "STRING",
                "description": "Exact entry id for open, e.g. mentor-portal, swarm-dashboard, weinregal",
            },
            "target": {
                "type": "STRING",
                "description": "Optional URL target key for open, e.g. local, chat, tailscale, health",
            },
            "path": {
                "type": "STRING",
                "description": "Optional project root for locate (defaults to library project_root)",
            },
        },
        "required": [],
    },
    "handler": project_library_handler,
}
