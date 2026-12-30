"""agency_delegate.py — real delegated work for Ultron's developer agency roles.

Analyze mode performs read-only parallel role reviews with repository context.
Execute mode lets one role produce complete file changes inside an explicit
repo path; Ultron validates paths, writes the files, runs Python syntax checks
and an explicit verify command, and can repair once from real error output.
Execute is confirm-gated by core/tool_policy.py and audited centrally.
"""
from __future__ import annotations

import json
import os
import re
import shlex
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Any

_BASE_DIR = Path(__file__).resolve().parent.parent
if str(_BASE_DIR) not in sys.path:
    sys.path.insert(0, str(_BASE_DIR))

ROLE_DEFINITIONS: dict[str, dict[str, str]] = {
    "architect": {
        "name": "Principal Software Architect",
        "focus": "system design, boundaries, maintainability, integration risk and rollback",
    },
    "backend_dev": {
        "name": "Senior Backend Developer",
        "focus": "APIs, data models, state handling, error paths, concurrency and migrations",
    },
    "frontend_dev": {
        "name": "Senior Frontend Developer",
        "focus": "UI flows, components, accessibility, responsiveness and client/server contracts",
    },
    "tester": {
        "name": "QA & Test Engineer",
        "focus": "test coverage, deterministic reproduction, edge cases, regression risk and CI commands",
    },
    "security": {
        "name": "Security & Privacy Engineer",
        "focus": "secrets, authn/authz, input validation, data exposure, dependency and path safety",
    },
    "devops": {
        "name": "DevOps & Delivery Engineer",
        "focus": "build/deploy pipeline, environment config, observability, rollout and operational cost",
    },
    "healer": {
        "name": "Code Healer",
        "focus": "root-cause diagnosis, minimal fixes, preserving working behavior and re-running tests",
    },
    "analyst": {
        "name": "Business & Requirements Analyst",
        "focus": "goal clarity, acceptance criteria, user value, scope and missing requirements",
    },
    "optimizer": {
        "name": "Performance Optimizer",
        "focus": "profiling bottlenecks, algorithmic complexity, caching, memory and latency",
    },
    "terminal_operator": {
        "name": "Terminal & Git Operator",
        "focus": "repository state, deterministic commands, branch safety and verifiable execution",
    },
    "ide_integrator": {
        "name": "IDE & Developer Experience Integrator",
        "focus": "type hints, navigation, editor config, formatting and maintainable structure",
    },
}

TEAM_ROLES = ("architect", "backend_dev", "frontend_dev", "tester", "security")
DEFAULT_ROLE = "architect"
MAX_ROLES = 5
_DEFAULT_TIMEOUT = 90
_DEFAULT_VERIFY_TIMEOUT = 120
_MAX_WRITE_FILES = 5
_MAX_FILE_CHARS = 100_000
_MAX_TOTAL_CHARS = 240_000

_ROLE_ALIASES = {
    "architect": "architect",
    "architektur": "architect",
    "architecture": "architect",
    "backend": "backend_dev",
    "backend_dev": "backend_dev",
    "backend_developer": "backend_dev",
    "api": "backend_dev",
    "frontend": "frontend_dev",
    "frontend_dev": "frontend_dev",
    "frontend_developer": "frontend_dev",
    "ui": "frontend_dev",
    "ux": "frontend_dev",
    "design": "frontend_dev",
    "qa": "tester",
    "test": "tester",
    "tester": "tester",
    "tests": "tester",
    "quality": "tester",
    "security": "security",
    "sicherheit": "security",
    "safety": "security",
    "devops": "devops",
    "ops": "devops",
    "delivery": "devops",
    "healer": "healer",
    "fix": "healer",
    "debug": "healer",
    "analyst": "analyst",
    "business": "analyst",
    "requirements": "analyst",
    "optimizer": "optimizer",
    "performance": "optimizer",
    "terminal": "terminal_operator",
    "terminal_operator": "terminal_operator",
    "git": "terminal_operator",
    "ide": "ide_integrator",
    "ide_integrator": "ide_integrator",
    "dx": "ide_integrator",
}

_BLOCKED_DIRS = {
    ".git", ".hg", ".svn", ".venv", "venv", "env", ".tox", ".mypy_cache",
    ".pytest_cache", ".ruff_cache", "node_modules", "__pycache__", "dist",
    "build", ".next", ".idea", ".vscode", "logs",
}
_BLOCKED_NAMES = {
    ".env", "api_keys.json", "gateway_token", "mentors.json",
    "mentor_invite.txt", "freeapi.db", "credentials.json", "id_rsa",
    "id_ed25519",
}
_BLOCKED_SUFFIXES = {".bak", ".db", ".sqlite", ".sqlite3", ".pem", ".key", ".p12", ".pfx"}
_ALLOW_ENV_EXAMPLES = {".env.example", ".env.sample", ".env.template"}
_TEXT_SUFFIXES = {
    ".py", ".pyi", ".ts", ".tsx", ".js", ".jsx", ".mjs", ".cjs", ".json",
    ".md", ".txt", ".yml", ".yaml", ".toml", ".cfg", ".ini", ".css", ".scss",
    ".html", ".sql", ".sh", ".zsh", ".bash", ".rb", ".go", ".rs", ".java",
    ".c", ".h", ".cpp", ".hpp", ".cs", ".php", ".xml", ".rst",
}
_SPECIAL_TEXT_NAMES = {"Dockerfile", "Makefile", "Procfile", "README", "LICENSE"}


def _clip(text: Any, limit: int) -> str:
    clean = " ".join(str(text or "").split())
    if len(clean) > limit:
        return clean[: max(1, limit - 1)].rstrip() + "…"
    return clean


def _normalize_list(value: Any) -> list[str]:
    if value is None:
        return []
    if isinstance(value, str):
        items = [part.strip(" -•\t") for part in value.splitlines() if part.strip(" -•\t")]
        if len(items) <= 1:
            items = [part.strip() for part in re.split(r"[,;]+", value) if part.strip()]
    elif isinstance(value, (list, tuple, set)):
        items = [str(part).strip() for part in value if str(part).strip()]
    else:
        items = [str(value).strip()]
    out: list[str] = []
    for item in items:
        if item and item not in out:
            out.append(item)
    return out


def _normalize_language(value: str, text: str = "") -> str:
    raw = str(value or "").strip().lower()
    if raw.startswith("en"):
        return "en"
    if raw.startswith("de"):
        return "de"
    low = f" {text or ''} ".lower()
    if not low.strip():
        return "de"
    german_markers = (
        " der ", " die ", " das ", " und ", " oder ", " für ", " fuer ", " mit ",
        " ist ", " sind ", " soll ", " sollen ", " wir ", " ich ", " nicht ",
        " welche ", " welcher ", " welches ", " wie ", " bitte ",
        " implementiere ", " delegiere ", " prüfe ", " pruefe ", " ändere ",
        " aendere ", " baue ", " schreibe ",
    )
    if any(marker in low for marker in german_markers) or any(ch in low for ch in "äöüß"):
        return "de"
    return "en"


def _normalize_roles(raw: Any) -> list[str]:
    if raw is None or raw == "":
        return [DEFAULT_ROLE]
    if isinstance(raw, str):
        items = [part.strip() for part in re.split(r"[,;/]+", raw) if part.strip()]
    elif isinstance(raw, (list, tuple, set)):
        items = [str(part).strip() for part in raw if str(part).strip()]
    else:
        items = []
    roles: list[str] = []
    for item in items:
        key = item.lower().strip().replace("-", "_").replace(" ", "_")
        if key in {"team", "all", "alle", "agency", "agentur", "auto"}:
            for role in TEAM_ROLES:
                if role not in roles:
                    roles.append(role)
            continue
        key = _ROLE_ALIASES.get(key, key)
        if key in ROLE_DEFINITIONS and key not in roles:
            roles.append(key)
    return roles[:MAX_ROLES]


def _parse_json_object(text: str) -> dict[str, Any] | None:
    raw = str(text or "").strip()
    if not raw:
        return None
    if raw.startswith("```"):
        raw = re.sub(r"^```(?:json)?\s*", "", raw, flags=re.IGNORECASE)
        raw = re.sub(r"\s*```$", "", raw)
    start = raw.find("{")
    end = raw.rfind("}")
    if start == -1 or end == -1 or end <= start:
        return None
    try:
        data = json.loads(raw[start : end + 1])
    except Exception:
        return None
    return data if isinstance(data, dict) else None


def _call_llm(system: str, user: str, timeout: int) -> tuple[bool, str, str]:
    """Make one real LLM call. Returns (ok, text_or_error, source)."""
    errors: list[str] = []
    messages = [
        {"role": "system", "content": system},
        {"role": "user", "content": user},
    ]
    try:
        from core import backends

        ok, text = backends.free_llm_chat(messages, timeout=timeout)
        if ok and str(text or "").strip():
            return True, str(text).strip(), "FreeLLM"
        errors.append(f"FreeLLM: {_clip(text, 160)}")
    except Exception as exc:
        errors.append(f"FreeLLM: {type(exc).__name__}: {_clip(exc, 120)}")

    try:
        from core import gemini

        text = gemini.text(
            f"{system}\n\n{user}",
            tier=gemini.SMART,
            timeout_ms=min(120_000, max(20_000, timeout * 1000)),
        )
        if str(text or "").strip():
            return True, str(text).strip(), "Gemini/Unified"
        errors.append("Gemini/Unified: empty")
    except Exception as exc:
        errors.append(f"Gemini/Unified: {type(exc).__name__}: {_clip(exc, 120)}")

    try:
        from core import llm_client

        text = llm_client.call_unified_text(user, system=system, timeout=timeout)
        if str(text or "").strip():
            return True, str(text).strip(), "Unified"
        errors.append("Unified: empty")
    except Exception as exc:
        errors.append(f"Unified: {type(exc).__name__}: {_clip(exc, 120)}")

    return False, " | ".join(errors[:3]) or "no LLM route available", "none"


def _is_sensitive_rel(rel: str) -> bool:
    parts = [part.lower() for part in Path(rel).parts if part not in ("", ".")]
    if not parts:
        return True
    for part in parts:
        if part in _BLOCKED_DIRS or part.startswith(".git"):
            return True
    name = parts[-1]
    if name in _ALLOW_ENV_EXAMPLES:
        return False
    if name in _BLOCKED_NAMES:
        return True
    if name.startswith(".env"):
        return True
    if any(name.endswith(suffix) for suffix in _BLOCKED_SUFFIXES):
        return True
    if any(token in name for token in ("api_keys", "gateway_token", "mentors.json", "mentor_invite")):
        return True
    if "secret" in name or "credential" in name:
        return True
    return False


def _safe_rel_path(raw: Any) -> str | None:
    text = str(raw or "").strip().replace("\\", "/")
    if not text or text.startswith("/") or re.match(r"^[A-Za-z]:", text):
        return None
    path = Path(text)
    if path.is_absolute():
        return None
    if any(part in ("", ".", "..") for part in path.parts):
        return None
    rel = path.as_posix()
    if _is_sensitive_rel(rel):
        return None
    suffix = path.suffix.lower()
    if suffix:
        if suffix not in _TEXT_SUFFIXES:
            return None
    elif path.name not in _SPECIAL_TEXT_NAMES:
        return None
    return rel


def _resolve_repo(raw: Any) -> Path | None:
    text = str(raw or "").strip()
    if not text:
        return None
    path = Path(text).expanduser()
    try:
        path = path.resolve()
    except OSError:
        return None
    return path if path.is_dir() else None


def _target_inside_repo(repo: Path, rel: str) -> Path | None:
    try:
        target = (repo / rel).resolve()
        target.relative_to(repo)
    except (OSError, ValueError):
        return None
    return target


def _list_repo_files(repo: Path, limit: int = 200) -> tuple[list[str], bool]:
    found: list[str] = []
    truncated = False
    for root, dirs, files in os.walk(repo):
        dirs[:] = sorted(
            d for d in dirs
            if d.lower() not in _BLOCKED_DIRS and not d.lower().startswith(".git")
        )
        for name in sorted(files):
            rel = Path(root, name).relative_to(repo).as_posix()
            if _is_sensitive_rel(rel):
                continue
            suffix = Path(name).suffix.lower()
            if suffix in _TEXT_SUFFIXES or name in _SPECIAL_TEXT_NAMES:
                found.append(rel)
                if len(found) >= limit:
                    return found, True
    return found, truncated


def _read_text_limited(path: Path, limit: int) -> tuple[str, bool]:
    try:
        size = path.stat().st_size
        if size > limit * 4:
            return "", True
        text = path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return "", False
    if "\x00" in text[:1000]:
        return "", True
    if len(text) > limit:
        return text[:limit], True
    return text, False


def _requested_files(raw: Any) -> list[str]:
    if raw is None:
        return []
    if isinstance(raw, str):
        items = [part.strip() for part in re.split(r"[,\n]+", raw) if part.strip()]
    elif isinstance(raw, (list, tuple, set)):
        items = [str(part).strip() for part in raw if str(part).strip()]
    else:
        items = []
    out: list[str] = []
    for item in items:
        rel = _safe_rel_path(item)
        if rel and rel not in out:
            out.append(rel)
    return out


def _select_auto_files(all_files: list[str], task: str, limit: int) -> list[str]:
    stop = {
        "the", "and", "for", "with", "from", "this", "that", "into", "should",
        "der", "die", "das", "und", "oder", "mit", "für", "fuer", "von", "den",
        "dem", "des", "ein", "eine", "einen", "bitte", "dass", "auf", "aus",
    }
    tokens = {
        token for token in re.findall(r"[a-zA-Z0-9äöüß_]{3,}", task.lower())
        if token not in stop
    }
    scored: list[tuple[int, int, str]] = []
    for rel in all_files:
        low = rel.lower()
        score = sum(1 for token in tokens if token in low)
        if score:
            scored.append((-score, len(Path(rel).parts), rel))
    scored.sort()
    picked = [item[2] for item in scored[:limit]]
    if len(picked) < limit:
        for rel in sorted(all_files, key=lambda r: (len(Path(r).parts), r)):
            if rel in picked:
                continue
            if Path(rel).suffix.lower() in {".py", ".ts", ".tsx", ".js", ".jsx"}:
                picked.append(rel)
                if len(picked) >= limit:
                    break
    return picked[:limit]


def _collect_context(
    repo: Path | None,
    task: str,
    requested_raw: Any,
    *,
    max_files: int,
    per_file_chars: int,
    total_budget: int,
    strict_full: bool,
) -> dict[str, Any]:
    if repo is None:
        return {"tree": "", "context": "", "loaded": [], "skipped": [], "files": []}
    all_files, tree_truncated = _list_repo_files(repo)
    tree_text = "\n".join(all_files[:120])
    if tree_truncated or len(all_files) > 120:
        tree_text += f"\n... ({max(0, len(all_files) - 120)} more files not listed)"
    tree_text = tree_text[:3200]

    requested = _requested_files(requested_raw)
    skipped: list[str] = []
    if requested:
        chosen = requested[:max_files]
    else:
        chosen = _select_auto_files(all_files, task, max_files)

    blocks: list[str] = []
    loaded: list[str] = []
    total = 0
    for rel in chosen:
        target = _target_inside_repo(repo, rel)
        if target is None or not target.is_file():
            skipped.append(f"{rel} (not found)")
            continue
        text, truncated = _read_text_limited(target, per_file_chars)
        if not text:
            skipped.append(f"{rel} (empty or binary)")
            continue
        if strict_full and truncated:
            skipped.append(f"{rel} (too large to load completely)")
            continue
        if total + len(text) > total_budget:
            skipped.append(f"{rel} (context budget reached)")
            continue
        blocks.append(f"--- {rel} ---\n{text}")
        loaded.append(rel)
        total += len(text)

    return {
        "tree": tree_text,
        "context": "\n\n".join(blocks),
        "loaded": loaded,
        "skipped": skipped,
        "files": all_files,
    }


def _analyze_prompt(
    role_key: str,
    task: str,
    repo_label: str,
    tree: str,
    context: str,
    lang: str,
) -> tuple[str, str]:
    role = ROLE_DEFINITIONS[role_key]
    language_rule = "German" if lang == "de" else "English"
    system = (
        f"You are the {role['name']} in Ultron's developer agency. "
        f"Focus strictly on: {role['focus']}. "
        "Be concrete and critical; never invent files or repository facts that are not provided. "
        f"Write all values in {language_rule}. Return ONLY one valid JSON object, no markdown."
    )
    user = (
        f"Delegated task:\n{task}\n\n"
        f"Repository: {repo_label}\n\n"
        f"Repository files (may be truncated):\n{tree or '(none provided)'}\n\n"
        f"Relevant file excerpts:\n{context or '(none provided)'}\n\n"
        "Return JSON with exactly these keys:\n"
        "{\n"
        '  "summary": "2-3 sentence assessment",\n'
        '  "findings": ["..."],\n'
        '  "recommended_changes": [{"path": "relative/path", "change": "..."}],\n'
        '  "risks": ["..."],\n'
        '  "verification_steps": ["..."],\n'
        '  "confidence": 0.0\n'
        "}"
    )
    return system, user


def _execute_prompt(
    role_key: str,
    task: str,
    repo_label: str,
    tree: str,
    context: str,
    max_files: int,
    lang: str,
) -> tuple[str, str]:
    role = ROLE_DEFINITIONS[role_key]
    language_rule = "German" if lang == "de" else "English"
    system = (
        f"You are the {role['name']} in Ultron's developer agency. "
        f"Focus strictly on: {role['focus']}. "
        "You are executing a real task in a real repository. Return only complete, working, "
        "minimal file changes. Never invent APIs, files or dependencies. "
        "Security constraints: never touch .env, config/api_keys.json, config/gateway_token, "
        "config/mentors.json, config/mentor_invite.txt, *.db, logs/, .git/, .venv/, node_modules/; "
        "use relative paths only; do not delete files; do not use placeholders or partial files. "
        "Only modify a file whose complete content is shown below (or create a new file). "
        f"Write all prose values in {language_rule}. Return ONLY one valid JSON object, no markdown."
    )
    user = (
        f"Task to implement:\n{task}\n\n"
        f"Repository: {repo_label}\n\n"
        f"Repository files:\n{tree or '(none provided)'}\n\n"
        f"Relevant files (complete content for safe rewriting):\n{context or '(none provided)'}\n\n"
        f"Return at most {max_files} changed file(s). Return JSON with exactly these keys:\n"
        "{\n"
        '  "summary": "what you changed and why",\n'
        '  "files": [{"path": "relative/path", "content": "complete file content", "reason": "..."}],\n'
        '  "notes": ["..."],\n'
        '  "follow_ups": ["..."],\n'
        '  "suggested_verify_command": "optional command recommendation, not executed by you"\n'
        "}"
    )
    return system, user


def _repair_prompt(
    task: str,
    repo_label: str,
    changed_files: dict[str, str],
    failure_text: str,
    max_files: int,
    lang: str,
) -> tuple[str, str]:
    language_rule = "German" if lang == "de" else "English"
    system = (
        "You are the Code Healer in Ultron's developer agency. A real verification step just "
        "failed after a delegated change. Fix the root cause with minimal complete file changes. "
        "Only modify the files shown below; never touch secrets, logs, .git, .venv or node_modules. "
        f"Write all prose values in {language_rule}. Return ONLY one valid JSON object, no markdown."
    )
    blocks = "\n\n".join(f"--- {path} ---\n{content}" for path, content in changed_files.items())
    user = (
        f"Task:\n{task}\n\n"
        f"Repository: {repo_label}\n\n"
        f"Verification failure:\n{failure_text}\n\n"
        f"Current files:\n{blocks}\n\n"
        f"Return at most {max_files} repaired file(s) with complete content:\n"
        "{\n"
        '  "summary": "what was wrong and what you fixed",\n'
        '  "files": [{"path": "relative/path", "content": "complete fixed content", "reason": "..."}],\n'
        '  "notes": ["..."]\n'
        "}"
    )
    return system, user


def _normalize_analysis(data: dict[str, Any] | None, raw_text: str) -> dict[str, Any]:
    if not isinstance(data, dict):
        return {
            "summary": _clip(raw_text, 420),
            "findings": [],
            "recommended_changes": [],
            "risks": [],
            "verification_steps": [],
            "confidence": None,
            "parse_error": True,
        }
    changes = []
    raw_changes = data.get("recommended_changes")
    if isinstance(raw_changes, list):
        for item in raw_changes:
            if isinstance(item, dict):
                path = _clip(item.get("path"), 120)
                change = _clip(item.get("change") or item.get("description"), 200)
                if path or change:
                    changes.append({"path": path, "change": change})
            elif item:
                changes.append({"path": "", "change": _clip(item, 200)})
            if len(changes) >= 5:
                break
    confidence = data.get("confidence")
    try:
        confidence = round(max(0.0, min(1.0, float(confidence))), 2)
    except (TypeError, ValueError):
        confidence = None
    return {
        "summary": _clip(data.get("summary"), 420),
        "findings": _normalize_list(data.get("findings"))[:5],
        "recommended_changes": changes,
        "risks": _normalize_list(data.get("risks"))[:4],
        "verification_steps": _normalize_list(data.get("verification_steps"))[:4],
        "confidence": confidence,
        "parse_error": False,
    }


def _run_analyze_role(
    role_key: str,
    task: str,
    repo_label: str,
    tree: str,
    context: str,
    lang: str,
    timeout: int,
) -> dict[str, Any]:
    role = ROLE_DEFINITIONS[role_key]
    system, user = _analyze_prompt(role_key, task, repo_label, tree, context, lang)
    started = time.monotonic()
    ok, text, source = _call_llm(system, user, timeout)
    elapsed_ms = round((time.monotonic() - started) * 1000)
    if not ok:
        return {
            "role": role_key,
            "role_name": role["name"],
            "ok": False,
            "provider": source,
            "error": _clip(text, 240),
            "elapsed_ms": elapsed_ms,
        }
    analysis = _normalize_analysis(_parse_json_object(text), text)
    return {
        "role": role_key,
        "role_name": role["name"],
        "ok": True,
        "provider": source,
        "elapsed_ms": elapsed_ms,
        **analysis,
    }


def _short_list(items: Any, limit: int = 2, item_chars: int = 90) -> str:
    values = _normalize_list(items)
    if not values:
        return ""
    return "; ".join(_clip(v, item_chars) for v in values[:limit])


def _format_analyze_output(
    task: str,
    repo_label: str,
    roles: list[str],
    results: list[dict[str, Any]],
    elapsed_ms: int,
    skipped: list[str],
    lang: str,
) -> str:
    en = lang == "en"
    answered = sum(1 for item in results if item.get("ok"))
    lines = [
        "AGENCY DELEGATION — ANALYZE (read-only)" if en else "AGENCY-DELEGATION — ANALYSE (read-only)",
        f"Task: {_clip(task, 240)}" if en else f"Aufgabe: {_clip(task, 240)}",
        (
            f"Roles: {', '.join(roles)} | Repo: {repo_label} | {answered}/{len(roles)} answered"
            if en else
            f"Rollen: {', '.join(roles)} | Repo: {repo_label} | {answered}/{len(roles)} beantwortet"
        ),
    ]
    if skipped:
        lines.append(f"Skipped context: {_clip('; '.join(skipped), 220)}" if en
                     else f"Kontext übersprungen: {_clip('; '.join(skipped), 220)}")
    providers = sorted({str(item.get("provider")) for item in results if item.get("ok")})
    if providers:
        lines.append(f"Providers: {', '.join(providers)} | {elapsed_ms} ms")
    if not answered:
        errs = "; ".join(f"{item.get('role')}: {_clip(item.get('error'), 140)}" for item in results[:3])
        lines.append(f"No agency role answered: {errs}" if en else f"Keine Agency-Rolle hat geantwortet: {errs}")
        return "\n".join(lines)[:4200]

    for item in results:
        role = item.get("role", "?")
        if not item.get("ok"):
            lines.append(f"- {role}: FAILED — {_clip(item.get('error'), 160)}")
            continue
        conf = item.get("confidence")
        conf_txt = f", conf {conf:.2f}" if isinstance(conf, (int, float)) else ""
        lines.append("")
        lines.append(
            f"[{role}] {item.get('role_name')} [{item.get('provider')}{conf_txt}, {item.get('elapsed_ms')} ms]"
        )
        if item.get("summary"):
            lines.append(("Summary: " if en else "Kurz: ") + _clip(item["summary"], 360))
        findings = _short_list(item.get("findings"), limit=3, item_chars=110)
        if findings:
            lines.append(("Findings: " if en else "Befunde: ") + findings)
        changes = item.get("recommended_changes") or []
        if changes:
            packed = []
            for change in changes[:3]:
                if change.get("path"):
                    packed.append(f"{change['path']}: {_clip(change.get('change'), 80)}")
                else:
                    packed.append(_clip(change.get("change"), 100))
            lines.append(("Recommended: " if en else "Empfohlen: ") + "; ".join(packed))
        risks = _short_list(item.get("risks"), limit=2, item_chars=90)
        if risks:
            lines.append(("Risks: " if en else "Risiken: ") + risks)
        verify = _short_list(item.get("verification_steps"), limit=2, item_chars=90)
        if verify:
            lines.append(("Verify: " if en else "Verifikation: ") + verify)
    return "\n".join(lines).strip()[:4200]


def _strip_fences(content: str) -> str:
    text = str(content or "").strip()
    if text.startswith("```"):
        text = re.sub(r"^```[a-zA-Z0-9_+.-]*\s*\n?", "", text, count=1)
        text = re.sub(r"\n?```\s*$", "", text)
    return text.strip()


def _extract_file_specs(data: dict[str, Any]) -> tuple[list[dict[str, str]], list[str]]:
    raw_files = data.get("files") if isinstance(data, dict) else None
    if not isinstance(raw_files, list) or not raw_files:
        return [], []
    specs: list[dict[str, str]] = []
    errors: list[str] = []
    seen: set[str] = set()
    for index, item in enumerate(raw_files):
        if not isinstance(item, dict):
            errors.append(f"files[{index}] is not an object")
            continue
        raw_path = item.get("path") or item.get("file_path") or item.get("file")
        rel = _safe_rel_path(raw_path)
        if not rel:
            errors.append(f"invalid or protected path: {raw_path!r}")
            continue
        if rel in seen:
            errors.append(f"duplicate path: {rel}")
            continue
        content = item.get("content")
        if content is None:
            content = item.get("code")
        if not isinstance(content, str):
            errors.append(f"{rel}: missing content")
            continue
        content = _strip_fences(content)
        if not content:
            errors.append(f"{rel}: empty content")
            continue
        if len(content) > _MAX_FILE_CHARS:
            errors.append(f"{rel}: content too large ({len(content)} chars)")
            continue
        seen.add(rel)
        specs.append({
            "path": rel,
            "content": content,
            "reason": _clip(item.get("reason"), 160),
        })
    return specs, errors


def _apply_specs(repo: Path, specs: list[dict[str, str]]) -> dict[str, Any]:
    prepared = []
    unchanged: list[str] = []
    for spec in specs:
        target = _target_inside_repo(repo, spec["path"])
        if target is None:
            return {"ok": False, "error": f"path escapes repository: {spec['path']}"}
        exists = target.exists()
        if exists and not target.is_file():
            return {"ok": False, "error": f"target is not a file: {spec['path']}"}
        original = None
        if exists:
            try:
                original = target.read_text(encoding="utf-8", errors="replace")
            except OSError as exc:
                return {"ok": False, "error": f"cannot read {spec['path']}: {exc}"}
        if original == spec["content"]:
            unchanged.append(spec["path"])
            continue
        prepared.append((spec, target, exists, original))

    applied: list[dict[str, Any]] = []
    try:
        for spec, target, exists, original in prepared:
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(spec["content"], encoding="utf-8")
            applied.append({
                "path": spec["path"],
                "status": "updated" if exists else "created",
                "lines": len(spec["content"].splitlines()),
                "reason": spec.get("reason", ""),
            })
    except Exception as exc:
        for spec, target, exists, original in reversed(prepared):
            try:
                if exists and original is not None:
                    target.write_text(original, encoding="utf-8")
                elif not exists and target.exists():
                    target.unlink()
            except OSError:
                pass
        return {"ok": False, "error": f"write failed and was rolled back: {type(exc).__name__}: {exc}"}
    return {"ok": True, "applied": applied, "unchanged": unchanged}


def _syntax_check(repo: Path, applied: list[dict[str, Any]]) -> tuple[int, list[str]]:
    checked = 0
    errors: list[str] = []
    for item in applied:
        rel = item["path"]
        if not rel.endswith(".py"):
            continue
        checked += 1
        try:
            source = (repo / rel).read_text(encoding="utf-8", errors="replace")
            compile(source, rel, "exec")
        except SyntaxError as exc:
            errors.append(f"{rel}:{exc.lineno}: {exc.msg}")
        except Exception as exc:
            errors.append(f"{rel}: {type(exc).__name__}: {exc}")
    return checked, errors


def _run_verify_command(repo: Path, raw_command: Any, timeout: int) -> dict[str, Any]:
    text = str(raw_command or "").strip()
    if not text:
        return {"ran": False}
    if isinstance(raw_command, list):
        cmd = [str(part) for part in raw_command if str(part)]
    else:
        try:
            cmd = shlex.split(text)
        except ValueError as exc:
            return {"ran": False, "error": f"invalid command syntax: {exc}", "command": text}
    if not cmd:
        return {"ran": False, "error": "empty command", "command": text}
    command_label = " ".join(shlex.quote(part) for part in cmd)
    try:
        result = subprocess.run(
            cmd,
            cwd=str(repo),
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=timeout,
        )
        output = "\n".join(part for part in ((result.stdout or "").strip(), (result.stderr or "").strip()) if part)
        return {
            "ran": True,
            "command": command_label,
            "exit_code": result.returncode,
            "output": output[:3000],
        }
    except subprocess.TimeoutExpired:
        return {
            "ran": True,
            "command": command_label,
            "exit_code": 124,
            "output": f"Timed out after {timeout}s",
        }
    except FileNotFoundError as exc:
        return {
            "ran": True,
            "command": command_label,
            "exit_code": 127,
            "output": f"Command not found: {exc}",
        }
    except Exception as exc:
        return {
            "ran": True,
            "command": command_label,
            "exit_code": 1,
            "output": f"{type(exc).__name__}: {exc}",
        }


def _format_execute_output(
    role: str,
    task: str,
    repo_path: Path,
    source: str,
    summary: str,
    status: str,
    applied: list[dict[str, Any]],
    verify: dict[str, Any],
    syntax_checked: int,
    syntax_errors: list[str],
    repair_attempts: int,
    repair_note: str,
    notes: list[str],
    follow_ups: list[str],
    suggested_verify: str,
    elapsed_ms: int,
    lang: str,
    extra_error: str = "",
) -> str:
    en = lang == "en"
    status_labels = {
        "verified": ("verified", "verifiziert"),
        "applied": ("applied", "angewendet"),
        "no_changes": ("no changes applied", "keine Änderungen angewendet"),
        "failed_verification": ("applied, verification failed", "angewendet, Verifikation fehlgeschlagen"),
        "failed": ("failed", "fehlgeschlagen"),
        "no_llm": ("failed — no LLM route", "fehlgeschlagen — keine LLM-Route"),
    }
    label = status_labels.get(status, (status, status))[0 if en else 1]
    lines = [
        "AGENCY DELEGATION — EXECUTE" if en else "AGENCY-DELEGATION — AUSFÜHRUNG",
        f"Role: {role} | Repo: {repo_path}" if en else f"Rolle: {role} | Repo: {repo_path}",
        f"Task: {_clip(task, 240)}" if en else f"Aufgabe: {_clip(task, 240)}",
        f"Status: {label} | Provider: {source} | {elapsed_ms} ms" if en
        else f"Status: {label} | Provider: {source} | {elapsed_ms} ms",
    ]
    if summary:
        lines.append(("Summary: " if en else "Kurz: ") + _clip(summary, 480))
    if extra_error:
        lines.append(("Error: " if en else "Fehler: ") + _clip(extra_error, 500))
    if applied:
        lines.append("Changed files:" if en else "Geänderte Dateien:")
        for item in applied:
            reason = f" — {_clip(item['reason'], 100)}" if item.get("reason") else ""
            lines.append(f"- {item['path']} ({item['status']}, {item['lines']} lines){reason}")
    if syntax_checked:
        if syntax_errors:
            lines.append(("Python syntax: FAILED — " if en else "Python-Syntax: FEHLGESCHLAGEN — ") + "; ".join(syntax_errors[:3]))
        else:
            lines.append(f"Python syntax: ok ({syntax_checked} file(s))" if en
                         else f"Python-Syntax: ok ({syntax_checked} Datei(en))")
    if verify.get("ran"):
        code = verify.get("exit_code")
        lines.append((f"Verify command: `{verify.get('command')}` -> exit {code}" if en
                      else f"Verifikationsbefehl: `{verify.get('command')}` -> Exit {code}"))
        if verify.get("output"):
            lines.append(("Output: " if en else "Ausgabe: ") + _clip(verify["output"], 500))
    else:
        if verify.get("error"):
            lines.append(("Verify command: not run — " if en else "Verifikationsbefehl: nicht ausgeführt — ") + verify["error"])
        elif status in ("applied", "failed_verification"):
            lines.append("Verify command: not run (no verify_command provided)" if en
                         else "Verifikationsbefehl: nicht ausgeführt (kein verify_command angegeben)")
    if repair_attempts:
        suffix = f" — {_clip(repair_note, 220)}" if repair_note else ""
        lines.append((f"Repair attempts: {repair_attempts}{suffix}" if en
                      else f"Reparaturversuche: {repair_attempts}{suffix}"))
    if notes:
        lines.append(("Notes: " if en else "Hinweise: ") + _short_list(notes, limit=3, item_chars=120))
    if follow_ups:
        lines.append(("Follow-ups: " if en else "Nächste Schritte: ") + _short_list(follow_ups, limit=3, item_chars=120))
    if suggested_verify:
        lines.append(("Suggested verify (not run): " if en else "Vorgeschlagene Verifikation (nicht ausgeführt): ")
                     + _clip(suggested_verify, 180))
    return "\n".join(lines).strip()[:4200]


def _run_analyze(
    task: str,
    roles: list[str],
    repo: Path | None,
    requested_files: Any,
    timeout: int,
    lang: str,
    max_roles: int,
    player=None,
) -> str:
    repo_label = str(repo) if repo else "(not provided)"
    context = _collect_context(
        repo,
        task,
        requested_files,
        max_files=6,
        per_file_chars=7000,
        total_budget=18000,
        strict_full=False,
    )
    started = time.monotonic()
    selected = roles[:max_roles]
    with ThreadPoolExecutor(max_workers=len(selected), thread_name_prefix="agency") as pool:
        futures = [
            pool.submit(
                _run_analyze_role, role, task, repo_label,
                context["tree"], context["context"], lang, timeout,
            )
            for role in selected
        ]
        results = []
        for future in futures:
            try:
                results.append(future.result())
            except Exception as exc:
                results.append({
                    "role": "unknown",
                    "role_name": "unknown",
                    "ok": False,
                    "provider": "none",
                    "error": f"{type(exc).__name__}: {exc}",
                    "elapsed_ms": 0,
                })
    elapsed_ms = round((time.monotonic() - started) * 1000)
    output = _format_analyze_output(
        task, repo_label, selected, results, elapsed_ms, context["skipped"], lang
    )
    if player:
        try:
            answered = sum(1 for item in results if item.get("ok"))
            player.write_log(
                f"SYS: Agency analyze — {answered}/{len(selected)} Rollen, repo={repo_label}"
            )
        except Exception:
            pass
    return output


def _run_execute(
    task: str,
    role: str,
    repo: Path | None,
    requested_files: Any,
    verify_command: Any,
    max_files: int,
    max_fix_attempts: int,
    timeout: int,
    verify_timeout: int,
    lang: str,
    player=None,
) -> str:
    if repo is None:
        return (
            "agency_delegate execute requires an existing directory in repo_path."
            if lang == "en" else
            "agency_delegate execute benötigt einen existierenden Ordner in repo_path."
        )
    repo_label = str(repo)
    context = _collect_context(
        repo,
        task,
        requested_files,
        max_files=max_files,
        per_file_chars=20_000,
        total_budget=24_000,
        strict_full=True,
    )
    system, user = _execute_prompt(
        role, task, repo_label, context["tree"], context["context"], max_files, lang
    )
    started = time.monotonic()
    ok, text, source = _call_llm(system, user, timeout)
    if not ok:
        elapsed_ms = round((time.monotonic() - started) * 1000)
        return _format_execute_output(
            role, task, repo, source, "", "no_llm", [], {"ran": False}, 0, [], 0, "",
            context["skipped"], [], "", elapsed_ms, lang, extra_error=text,
        )
    data = _parse_json_object(text)
    if data is None:
        elapsed_ms = round((time.monotonic() - started) * 1000)
        return _format_execute_output(
            role, task, repo, source, "", "failed", [], {"ran": False}, 0, [], 0, "",
            context["skipped"], [], "", elapsed_ms, lang,
            extra_error="worker returned no valid JSON; no files were changed: " + _clip(text, 300),
        )

    summary = _clip(data.get("summary"), 480)
    notes = _normalize_list(data.get("notes"))[:4]
    follow_ups = _normalize_list(data.get("follow_ups"))[:4]
    suggested_verify = _clip(data.get("suggested_verify_command"), 200)
    specs, spec_errors = _extract_file_specs(data)
    if spec_errors:
        elapsed_ms = round((time.monotonic() - started) * 1000)
        return _format_execute_output(
            role, task, repo, source, summary, "failed", [], {"ran": False}, 0, [], 0, "",
            notes, follow_ups, suggested_verify, elapsed_ms, lang,
            extra_error="invalid change plan; no files were changed: " + "; ".join(spec_errors[:4]),
        )
    if not specs:
        elapsed_ms = round((time.monotonic() - started) * 1000)
        return _format_execute_output(
            role, task, repo, source, summary, "no_changes", [], {"ran": False}, 0, [], 0, "",
            notes, follow_ups, suggested_verify, elapsed_ms, lang,
        )
    if len(specs) > max_files:
        elapsed_ms = round((time.monotonic() - started) * 1000)
        return _format_execute_output(
            role, task, repo, source, summary, "failed", [], {"ran": False}, 0, [], 0, "",
            notes, follow_ups, suggested_verify, elapsed_ms, lang,
            extra_error=f"worker proposed {len(specs)} files but max_files={max_files}; nothing was written",
        )
    total_chars = sum(len(spec["content"]) for spec in specs)
    if total_chars > _MAX_TOTAL_CHARS:
        elapsed_ms = round((time.monotonic() - started) * 1000)
        return _format_execute_output(
            role, task, repo, source, summary, "failed", [], {"ran": False}, 0, [], 0, "",
            notes, follow_ups, suggested_verify, elapsed_ms, lang,
            extra_error=f"change set too large ({total_chars} chars); nothing was written",
        )

    result = _apply_specs(repo, specs)
    if not result["ok"]:
        elapsed_ms = round((time.monotonic() - started) * 1000)
        return _format_execute_output(
            role, task, repo, source, summary, "failed", [], {"ran": False}, 0, [], 0, "",
            notes, follow_ups, suggested_verify, elapsed_ms, lang, extra_error=result["error"],
        )

    applied = list(result["applied"])
    if not applied:
        elapsed_ms = round((time.monotonic() - started) * 1000)
        return _format_execute_output(
            role, task, repo, source, summary, "no_changes", [], {"ran": False}, 0, [], 0, "",
            notes, follow_ups, suggested_verify, elapsed_ms, lang,
        )

    verify_cmd = verify_command or _extract_verify_from_params(None)
    syntax_checked = 0
    syntax_errors: list[str] = []
    verify: dict[str, Any] = {"ran": False}
    repair_attempts = 0
    repair_note = ""
    current_first_source = source

    for attempt in range(max_fix_attempts + 1):
        syntax_checked, syntax_errors = _syntax_check(repo, applied)
        verify = _run_verify_command(repo, verify_cmd, verify_timeout)
        syntax_ok = not syntax_errors
        verify_ok = (not verify.get("ran")) or verify.get("exit_code") == 0
        if syntax_ok and verify_ok:
            break
        if attempt >= max_fix_attempts:
            break
        repair_attempts += 1
        failure_parts = []
        if syntax_errors:
            failure_parts.append("Python syntax errors:\n" + "\n".join(syntax_errors))
        if verify.get("ran") and verify.get("exit_code") != 0:
            failure_parts.append(
                f"Verify command failed (exit {verify.get('exit_code')}): {verify.get('command')}\n"
                f"{verify.get('output', '')[:2000]}"
            )
        if verify.get("error"):
            failure_parts.append(f"Verify command could not run: {verify['error']}")
        failure_text = "\n\n".join(failure_parts)[:3000]

        changed_contents: dict[str, str] = {}
        for item in applied:
            target = _target_inside_repo(repo, item["path"])
            if target and target.is_file():
                try:
                    changed_contents[item["path"]] = target.read_text(encoding="utf-8", errors="replace")[:20_000]
                except OSError:
                    pass
        if not changed_contents:
            repair_note = "no changed file content available for repair"
            break
        repair_system, repair_user = _repair_prompt(
            task, repo_label, changed_contents, failure_text, max_files, lang
        )
        repaired_ok, repaired_text, repaired_source = _call_llm(repair_system, repair_user, timeout)
        if not repaired_ok:
            repair_note = f"healer LLM failed: {_clip(repaired_text, 180)}"
            break
        repaired_data = _parse_json_object(repaired_text)
        if repaired_data is None:
            repair_note = "healer returned no valid JSON"
            break
        repair_specs, repair_errors = _extract_file_specs(repaired_data)
        if repair_errors or not repair_specs:
            repair_note = "; ".join(repair_errors[:3]) or "healer returned no files"
            break
        if len(repair_specs) > max_files:
            repair_note = f"healer proposed {len(repair_specs)} files (> max_files={max_files})"
            break
        repair_result = _apply_specs(repo, repair_specs)
        if not repair_result["ok"]:
            repair_note = repair_result["error"]
            break
        known = {item["path"] for item in applied}
        for item in repair_result["applied"]:
            if item["path"] in known:
                for existing in applied:
                    if existing["path"] == item["path"]:
                        existing["status"] = "updated"
                        existing["lines"] = item["lines"]
                        existing["reason"] = item.get("reason") or existing.get("reason", "")
                        break
            else:
                applied.append(item)
        repair_note = f"healer patch applied via {repaired_source}"
        current_first_source = source or repaired_source

    syntax_ok = not syntax_errors
    verify_ok = (not verify.get("ran")) or verify.get("exit_code") == 0
    if syntax_ok and verify_ok:
        status = "verified" if verify.get("ran") else "applied"
    else:
        status = "failed_verification"

    elapsed_ms = round((time.monotonic() - started) * 1000)
    output = _format_execute_output(
        role, task, repo, current_first_source, summary, status, applied, verify,
        syntax_checked, syntax_errors, repair_attempts, repair_note, notes, follow_ups,
        suggested_verify, elapsed_ms, lang,
    )
    if player:
        try:
            player.write_log(
                f"SYS: Agency execute — {status}, {len(applied)} Datei(en), Rolle={role}"
            )
        except Exception:
            pass
    return output


def _extract_verify_from_params(params: dict[str, Any] | None) -> str:
    if not isinstance(params, dict):
        return ""
    return str(params.get("verify_command") or params.get("test_command") or "").strip()


def agency_delegate(parameters: dict, player=None, **kwargs) -> str:
    params = parameters if isinstance(parameters, dict) else {}
    task = str(params.get("task") or params.get("description") or params.get("question") or "").strip()
    mode = str(params.get("mode") or params.get("action") or "analyze").strip().lower()
    lang = _normalize_language(params.get("language") or params.get("lang"), task)
    if not task:
        return "Keine Aufgabe angegeben." if lang == "de" else "No task provided."

    if mode in {"list", "roles"}:
        if lang == "en":
            return (
                "Agency roles: " + ", ".join(ROLE_DEFINITIONS) + ".\n"
                "Use mode=analyze (read-only) or mode=execute (confirm-gated; requires repo_path, "
                "optional files and verify_command)."
            )
        return (
            "Agency-Rollen: " + ", ".join(ROLE_DEFINITIONS) + ".\n"
            "Nutze mode=analyze (read-only) oder mode=execute (HUD-bestätigt; benötigt repo_path, "
            "optional files und verify_command)."
        )

    raw_roles = params.get("roles")
    if raw_roles is None or raw_roles == "" or raw_roles == []:
        raw_roles = params.get("role") or params.get("rollen")
    roles = _normalize_roles(raw_roles)
    if not roles:
        supported = ", ".join(ROLE_DEFINITIONS)
        return (
            f"Unknown agency role. Available: {supported}."
            if lang == "en" else f"Unbekannte Agency-Rolle. Verfügbar: {supported}."
        )

    raw_repo = params.get("repo_path") or params.get("path")
    repo = _resolve_repo(raw_repo)
    if raw_repo and repo is None:
        return (
            f"Repository path not found or not a directory: {raw_repo}"
            if lang == "en" else f"Repository-Pfad nicht gefunden oder kein Ordner: {raw_repo}"
        )
    try:
        timeout = int(params.get("timeout") or _DEFAULT_TIMEOUT)
    except (TypeError, ValueError):
        timeout = _DEFAULT_TIMEOUT
    timeout = max(20, min(180, timeout))

    if mode in {"analyze", "plan", "review", "inspect"}:
        max_roles = min(MAX_ROLES, max(1, len(roles)))
        return _run_analyze(
            task, roles, repo, params.get("files"), timeout, lang, max_roles, player
        )

    if mode in {"execute", "apply", "implement"}:
        if len(roles) > 1:
            return (
                "agency_delegate execute handles one role at a time; pass role=<role>."
                if lang == "en" else
                "agency_delegate execute arbeitet mit einer Rolle; bitte role=<Rolle> angeben."
            )
        if repo is None:
            return (
                "agency_delegate execute requires repo_path (existing directory)."
                if lang == "en" else
                "agency_delegate execute benötigt repo_path (existierender Ordner)."
            )
        try:
            max_files = int(params.get("max_files") or 3)
        except (TypeError, ValueError):
            max_files = 3
        max_files = max(1, min(_MAX_WRITE_FILES, max_files))
        try:
            max_fix_attempts = int(params.get("max_fix_attempts", 1))
        except (TypeError, ValueError):
            max_fix_attempts = 1
        max_fix_attempts = max(0, min(2, max_fix_attempts))
        try:
            verify_timeout = int(params.get("verify_timeout") or _DEFAULT_VERIFY_TIMEOUT)
        except (TypeError, ValueError):
            verify_timeout = _DEFAULT_VERIFY_TIMEOUT
        verify_timeout = max(10, min(300, verify_timeout))
        verify_command = _extract_verify_from_params(params)
        return _run_execute(
            task, roles[0], repo, params.get("files"), verify_command,
            max_files, max_fix_attempts, timeout, verify_timeout, lang, player,
        )

    return (
        f"Unknown agency_delegate mode '{mode}'. Use analyze or execute."
        if lang == "en" else
        f"Unbekannter agency_delegate-Modus '{mode}'. Nutze analyze oder execute."
    )


TOOL = {
    "name": "agency_delegate",
    "description": (
        "Delegates real work to Ultron's developer agency roles (architect, backend_dev, "
        "frontend_dev, tester, security, devops, healer, analyst, optimizer). mode=analyze "
        "(default) runs read-only role LLM reviews against an optional repo_path; mode=execute "
        "lets one role write complete file changes into repo_path (HUD confirmation required), "
        "runs Python syntax checks and a verify_command, and repairs once from real error output. "
        "Never touches secrets, logs, .git or virtualenvs."
    ),
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "task": {
                "type": "STRING",
                "description": "Concrete task or question to delegate.",
            },
            "mode": {
                "type": "STRING",
                "description": "analyze (default, read-only) or execute (writes files; confirm-gated).",
            },
            "role": {
                "type": "STRING",
                "description": "Role key/alias or 'team' for analyze (default: architect).",
            },
            "roles": {
                "type": "ARRAY",
                "items": {"type": "STRING"},
                "description": "Multiple roles for analyze (max 5).",
            },
            "repo_path": {
                "type": "STRING",
                "description": "Existing local repository/directory path; required for execute.",
            },
            "files": {
                "type": "ARRAY",
                "items": {"type": "STRING"},
                "description": "Optional relative files to load as context.",
            },
            "verify_command": {
                "type": "STRING",
                "description": "Execute mode: explicit argv-style verification command (no shell operators).",
            },
            "max_files": {
                "type": "INTEGER",
                "description": "Execute mode max files to write (default 3, max 5).",
            },
            "max_fix_attempts": {
                "type": "INTEGER",
                "description": "Repair attempts after failed verification (default 1, max 2).",
            },
            "timeout": {
                "type": "INTEGER",
                "description": "Per-LLM timeout seconds (default 90, max 180).",
            },
            "verify_timeout": {
                "type": "INTEGER",
                "description": "Verification command timeout seconds (default 120, max 300).",
            },
            "language": {
                "type": "STRING",
                "description": "Optional response language: de or en (auto-detected).",
            },
        },
        "required": ["task"],
    },
    "handler": agency_delegate,
}
