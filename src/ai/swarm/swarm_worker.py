"""Real tool-backed workers for the MOE swarm coordinator.

Workers inspect real repository files, optionally run an explicitly supplied
verification command, call a real LLM provider and report honest failures
instead of simulated success.
"""

from __future__ import annotations

import asyncio
import json
import logging
import os
import re
import shlex
import time
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

logger = logging.getLogger(__name__)

try:
    from dotenv import load_dotenv

    load_dotenv(Path(__file__).resolve().parents[3] / ".env")
except Exception:
    pass

_BLOCKED_DIRS = {
    ".git", ".hg", ".svn", ".venv", "venv", "env", "node_modules",
    "__pycache__", ".pytest_cache", ".mypy_cache", ".ruff_cache",
    "logs", "data", "dist", "build", ".next", ".idea", ".vscode",
}
_BLOCKED_NAMES = {
    ".env", "api_keys.json", "gateway_token", "mentors.json",
    "mentor_invite.txt", "freeapi.db", "credentials.json",
    "id_rsa", "id_ed25519",
}
_BLOCKED_SUFFIXES = (".bak", ".db", ".sqlite", ".sqlite3", ".pem", ".key", ".p12", ".pfx", ".pyc")
_ALLOWED_SUFFIXES = {
    ".py", ".md", ".txt", ".json", ".yaml", ".yml", ".toml", ".ini", ".cfg",
    ".ts", ".tsx", ".js", ".jsx", ".html", ".css", ".sql", ".sh",
}

_ROLE_PROMPTS = {
    "learning": (
        "You are the Learning and Research expert in a real software swarm. "
        "Use only the supplied repository evidence and problem statement. Identify verified "
        "facts, gaps and unknowns. Never invent file contents or test results."
    ),
    "technical": (
        "You are the Technical Implementation expert in a real software swarm. "
        "Use only the supplied repository evidence and problem statement. Propose concrete, "
        "minimal implementation steps and risks. Never claim code was changed."
    ),
    "validation": (
        "You are the QA and Validation expert in a real software swarm. "
        "Use only the supplied repository evidence, problem statement and any real verification "
        "result. Never invent test outcomes."
    ),
    "integration": (
        "You are the Integration expert in a real software swarm. "
        "Use only the supplied repository evidence and problem statement. Identify affected "
        "modules, dependencies, rollout and rollback considerations."
    ),
}

_JSON_CONTRACT = (
    "Return ONLY valid JSON with these keys:\n"
    '{"summary": string, "findings": [string], "evidence": [string], '
    '"recommended_changes": [{"path": string, "change": string}], '
    '"risks": [string], "verification_steps": [string], "confidence": number 0..1}'
)


def _is_sensitive_name(name: str) -> bool:
    lower = name.lower()
    return lower in _BLOCKED_NAMES or lower.startswith(".env.") or lower.endswith(_BLOCKED_SUFFIXES)


def _is_safe_rel_path(repo: Path, rel: str) -> Optional[Path]:
    if not rel or Path(rel).is_absolute():
        return None
    candidate = (repo / rel).resolve()
    try:
        candidate.relative_to(repo)
    except ValueError:
        return None
    if any(part.lower() in _BLOCKED_DIRS for part in candidate.relative_to(repo).parts):
        return None
    if _is_sensitive_name(candidate.name):
        return None
    return candidate


def _read_excerpt(path: Path, max_chars: int) -> Optional[str]:
    try:
        if path.stat().st_size > 300_000:
            return None
        text = path.read_text(encoding="utf-8", errors="ignore")
    except OSError:
        return None
    return text[:max_chars]


def inspect_repository(
    problem: str,
    repo_path: Optional[str] = None,
    files: Optional[List[str]] = None,
    max_files: int = 6,
    max_chars: int = 1400,
) -> Dict[str, Any]:
    """Read real, non-sensitive files from the target repository."""
    repo = Path(repo_path).expanduser().resolve() if repo_path else Path(__file__).resolve().parents[3]
    if not repo.is_dir():
        return {"ok": False, "repo": str(repo), "files": [], "error": "Repository path does not exist"}

    selected: List[Dict[str, Any]] = []
    seen: set[str] = set()

    def add_file(path: Path) -> None:
        if len(selected) >= max_files:
            return
        try:
            rel = path.resolve().relative_to(repo).as_posix()
        except ValueError:
            return
        if rel in seen or _is_sensitive_name(path.name):
            return
        if path.suffix.lower() and path.suffix.lower() not in _ALLOWED_SUFFIXES:
            return
        excerpt = _read_excerpt(path, max_chars)
        if excerpt is None:
            return
        seen.add(rel)
        selected.append({"path": rel, "chars": len(excerpt), "excerpt": excerpt})

    if files:
        for rel in files:
            if not isinstance(rel, str):
                continue
            candidate = _is_safe_rel_path(repo, rel)
            if candidate and candidate.is_file():
                add_file(candidate)
        return {"ok": True, "repo": str(repo), "files": selected, "mode": "explicit"}

    tokens = {
        token for token in re.findall(r"[A-Za-z0-9_]{4,}", problem.lower())
        if token not in {"this", "that", "with", "from", "into", "what", "should", "swarm", "create", "erstelle", "einen", "fuer", "über", "oder", "und"}
    }
    scored: List[Tuple[float, Path]] = []
    scanned = 0
    for root, dirs, names in os.walk(repo):
        dirs[:] = [d for d in dirs if d.lower() not in _BLOCKED_DIRS]
        for name in names:
            if scanned >= 600 or len(scored) >= 80:
                break
            path = Path(root) / name
            if _is_sensitive_name(name):
                continue
            suffix = path.suffix.lower()
            if suffix and suffix not in _ALLOWED_SUFFIXES:
                continue
            scanned += 1
            rel_lower = path.relative_to(repo).as_posix().lower()
            score = 0.0
            if name.lower().startswith("readme"):
                score += 2.0
            for token in tokens:
                if token in rel_lower:
                    score += 3.0
            try:
                if path.stat().st_size <= 300_000:
                    content = path.read_text(encoding="utf-8", errors="ignore").lower()
                    score += sum(1.0 for token in tokens if token in content)
            except OSError:
                continue
            if score > 0:
                scored.append((score, path))

    for _score, path in sorted(scored, key=lambda item: (-item[0], str(item[1]))):
        if len(selected) >= max_files:
            break
        add_file(path)

    return {"ok": True, "repo": str(repo), "files": selected, "mode": "search", "scanned": scanned}


async def run_verification_command(
    command: Any, cwd: str, timeout: int = 60
) -> Dict[str, Any]:
    """Run an explicitly supplied argv-style command without a shell."""
    if isinstance(command, list):
        argv = [str(part) for part in command if str(part)]
    else:
        try:
            argv = shlex.split(str(command or ""))
        except ValueError as exc:
            return {"ok": False, "error": f"Invalid verify command: {exc}", "exit_code": None}
    if not argv:
        return {"ok": False, "error": "Empty verify command", "exit_code": None}

    started = time.perf_counter()
    try:
        proc = await asyncio.create_subprocess_exec(
            *argv,
            cwd=str(cwd),
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
        )
        stdout_b, stderr_b = await asyncio.wait_for(proc.communicate(), timeout=timeout)
    except asyncio.TimeoutError:
        try:
            proc.kill()
            await proc.wait()
        except Exception:
            pass
        return {
            "ok": False,
            "command": argv,
            "exit_code": None,
            "error": f"Verify command timed out after {timeout}s",
            "duration": round(time.perf_counter() - started, 3),
        }
    except Exception as exc:
        return {
            "ok": False,
            "command": argv,
            "exit_code": None,
            "error": str(exc),
            "duration": round(time.perf_counter() - started, 3),
        }

    stdout = stdout_b.decode("utf-8", errors="replace")[-2000:]
    stderr = stderr_b.decode("utf-8", errors="replace")[-2000:]
    return {
        "ok": proc.returncode == 0,
        "command": argv,
        "exit_code": proc.returncode,
        "stdout": stdout,
        "stderr": stderr,
        "duration": round(time.perf_counter() - started, 3),
    }


async def _call_ollama(system_prompt: str, user_prompt: str, timeout: float) -> Tuple[bool, str, str, str]:
    try:
        import aiohttp
    except ImportError:
        return False, "aiohttp not installed", "ollama", ""
    base = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434").rstrip("/")
    model = os.getenv("OLLAMA_MODEL", "qwen3.5:2b")
    payload = {
        "model": model,
        "stream": False,
        "options": {"temperature": 0.3},
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
    }
    try:
        async with aiohttp.ClientSession() as session:
            async with session.post(
                f"{base}/api/chat", json=payload, timeout=aiohttp.ClientTimeout(total=timeout)
            ) as response:
                if response.status != 200:
                    return False, f"Ollama HTTP {response.status}", "ollama", model
                data = await response.json()
        content = ((data.get("message") or {}).get("content") or "").strip()
        if not content:
            return False, "Ollama returned empty content", "ollama", model
        return True, content, "ollama", model
    except Exception as exc:
        return False, str(exc), "ollama", model


async def call_llm(system_prompt: str, user_prompt: str, timeout: float = 45.0) -> Tuple[bool, str, str, str]:
    """Call a real LLM route. Never returns simulated content as success."""
    try:
        from src.ai.unified_llm_client import UnifiedLLMClient

        client = UnifiedLLMClient(simulation_mode=False, enable_cost_tracking=False)
        result = await asyncio.wait_for(client.get_text_response(system_prompt, user_prompt), timeout=timeout)
        provider = str(result.get("provider") or "unknown")
        model = str(result.get("model_used") or result.get("model") or "")
        content = result.get("content")
        if isinstance(content, (dict, list)):
            content = json.dumps(content, ensure_ascii=False)
        content = str(content or "").strip()
        if (
            result.get("success")
            and not result.get("simulated")
            and provider not in {"simulation", "none", ""}
            and content
            and not content.startswith("[SIMULATION]")
        ):
            return True, content, provider, model
        error = str(result.get("error") or "LLM provider unavailable")
    except Exception as exc:
        error = str(exc)

    ok, content, provider, model = await _call_ollama(system_prompt, user_prompt, timeout)
    if ok:
        return True, content, provider, model
    return False, f"{error}; {content}", "none", ""


def _parse_json_response(raw: str) -> Optional[Dict[str, Any]]:
    text = raw.strip()
    fenced = re.search(r"```(?:json)?\s*(.*?)```", text, re.DOTALL | re.IGNORECASE)
    if fenced:
        text = fenced.group(1).strip()
    start = text.find("{")
    end = text.rfind("}")
    if start == -1 or end <= start:
        return None
    try:
        parsed = json.loads(text[start:end + 1])
    except json.JSONDecodeError:
        return None
    return parsed if isinstance(parsed, dict) else None


def _string_list(value: Any, limit: int = 8) -> List[str]:
    if isinstance(value, str):
        value = [value]
    if not isinstance(value, list):
        return []
    return [str(item).strip() for item in value if str(item).strip()][:limit]


def _change_list(value: Any, limit: int = 6) -> List[Dict[str, str]]:
    if not isinstance(value, list):
        return []
    changes: List[Dict[str, str]] = []
    for item in value[:limit]:
        if isinstance(item, dict):
            changes.append({
                "path": str(item.get("path") or "").strip(),
                "change": str(item.get("change") or item.get("instruction") or "").strip(),
            })
        elif str(item).strip():
            changes.append({"path": "", "change": str(item).strip()})
    return changes


def _build_user_prompt(problem: str, task: Dict[str, Any], inspection: Dict[str, Any], verification: Optional[Dict[str, Any]]) -> str:
    parts = [
        f"Problem: {problem}",
        f"Assigned task: {task.get('description', '')} (priority: {task.get('priority', 'medium')})",
        _JSON_CONTRACT,
        "Repository evidence (real files read by the worker):",
    ]
    files = inspection.get("files") or []
    if files:
        for entry in files:
            parts.append(f"--- FILE {entry['path']} (truncated {entry.get('chars', 0)} chars) ---")
            parts.append(entry.get("excerpt", ""))
    else:
        parts.append("(no matching repository files found)")
    if verification is not None:
        parts.append("Real verification command result:")
        parts.append(json.dumps(verification, ensure_ascii=False, default=str))
    else:
        parts.append("Real verification command: none supplied.")
    return "\n".join(parts)[:14000]


async def execute_swarm_task(
    swarm_type: str,
    task: Dict[str, Any],
    problem: str,
    context: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """Execute one swarm task with real tools and a real LLM."""
    context = context or {}
    started = time.perf_counter()
    repo_path = context.get("repo_path") or context.get("project_root")
    files = context.get("files")
    inspection = inspect_repository(problem, repo_path=repo_path, files=files)

    verification = None
    verify_command = context.get("verify_command")
    if verify_command:
        verification = await run_verification_command(
            verify_command,
            cwd=inspection.get("repo") or str(Path(__file__).resolve().parents[3]),
            timeout=int(context.get("verify_timeout", 60)),
        )

    system_prompt = f"{_ROLE_PROMPTS.get(swarm_type, _ROLE_PROMPTS['technical'])}\n\n{_JSON_CONTRACT}"
    user_prompt = _build_user_prompt(problem, task, inspection, verification)
    ok, content, provider, model = await call_llm(system_prompt, user_prompt, timeout=float(context.get("llm_timeout", 45)))

    if not ok:
        return {
            "success": False,
            "error": content,
            "provider": provider,
            "model": model,
            "tools": {"repo_inspection": inspection, "verification": verification},
            "execution_time": round(time.perf_counter() - started, 3),
        }

    parsed = _parse_json_response(content)
    tools_evidence = [
        f"repo:{entry['path']}" for entry in (inspection.get("files") or [])
    ]
    if verification is not None:
        tools_evidence.append(
            f"verify:exit={verification.get('exit_code')} duration={verification.get('duration')}s"
        )

    if parsed:
        summary = str(parsed.get("summary") or "").strip() or content[:400]
        findings = _string_list(parsed.get("findings"))
        evidence = tools_evidence + _string_list(parsed.get("evidence"))
        recommended_changes = _change_list(parsed.get("recommended_changes"))
        risks = _string_list(parsed.get("risks"))
        verification_steps = _string_list(parsed.get("verification_steps"))
        try:
            confidence = max(0.0, min(1.0, float(parsed.get("confidence", 0.5))))
        except (TypeError, ValueError):
            confidence = 0.5
        parsed_json = True
    else:
        summary = content[:600]
        findings = [content[:600]]
        evidence = tools_evidence
        recommended_changes = []
        risks = []
        verification_steps = []
        confidence = 0.5
        parsed_json = False

    result = {
        "success": True,
        "summary": summary,
        "findings": findings,
        "evidence": evidence,
        "recommended_changes": recommended_changes,
        "risks": risks,
        "verification_steps": verification_steps,
        "confidence": confidence,
        "quality_score": confidence,
        "parsed_json": parsed_json,
        "provider": provider,
        "model": model,
        "tools": {"repo_inspection": inspection, "verification": verification},
        "execution_time": round(time.perf_counter() - started, 3),
    }
    if verification is not None and not verification.get("ok"):
        result["verification_failed"] = True
    return result
