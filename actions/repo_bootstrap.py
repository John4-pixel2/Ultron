"""actions/repo_bootstrap.py — deterministic bootstrap for existing/forked git repos.

Clones (or uses a local path), detects the stack, creates a venv, installs
dependencies, copies .env.example -> .env, runs tests and optionally starts the
app for a health check. Saves verified commands to the playbook. Every run is
gated by the HUD confirmation (policy: always confirm).
"""
from __future__ import annotations

import json
import os
import re
import shlex
import shutil
import signal
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

_BASE_DIR = Path(__file__).resolve().parent.parent
if str(_BASE_DIR) not in sys.path:
    sys.path.insert(0, str(_BASE_DIR))

from core.agent_memory import Playbook, extract_error_signals  # noqa: E402


def _repo_root() -> Path:
    return Path(os.environ.get("ULTRON_REPO_ROOT") or (Path.home() / "Projects")).expanduser()


def _compact(text: str, limit: int = 700) -> str:
    clean = " ".join(str(text or "").split())
    return clean if len(clean) <= limit else clean[: limit - 1] + "…"


def _run_cmd(cmd: list[str], cwd: Path, timeout: int = 120, env: dict | None = None) -> dict:
    try:
        res = subprocess.run(
            cmd,
            cwd=str(cwd),
            capture_output=True,
            text=True,
            timeout=timeout,
            env=env,
            encoding="utf-8",
            errors="replace",
        )
        out = (res.stdout or "").strip()
        err = (res.stderr or "").strip()
        return {"exit_code": res.returncode, "stdout": out, "stderr": err}
    except subprocess.TimeoutExpired:
        return {"exit_code": 124, "stdout": "", "stderr": f"Timeout nach {timeout}s"}
    except FileNotFoundError as e:
        return {"exit_code": 127, "stdout": "", "stderr": f"Kommando nicht gefunden: {e}"}
    except Exception as e:
        return {"exit_code": 1, "stdout": "", "stderr": f"{type(e).__name__}: {e}"}


def _step(steps: list[dict], name: str, status: str, *, exit_code: int | None = None,
          output: str = "", cmd: str = "") -> dict:
    rec = {
        "step": name,
        "status": status,
        "exit_code": exit_code,
        "output": _compact(output),
    }
    if cmd:
        rec["cmd"] = _compact(cmd, 240)
    steps.append(rec)
    return rec


def _run_step(steps: list[dict], name: str, cmd: list[str], cwd: Path,
              timeout: int = 120, env: dict | None = None, shell_cmd: str | None = None) -> dict:
    res = _run_cmd(cmd, cwd, timeout=timeout, env=env)
    raw = ""
    if res["exit_code"] != 0:
        raw = res["stderr"] or res["stdout"] or f"exit code {res['exit_code']}"
    else:
        raw = res["stdout"] or res["stderr"]
    rec = _step(
        steps,
        name,
        "ok" if res["exit_code"] == 0 else "failed",
        exit_code=res["exit_code"],
        output=raw,
        cmd=shell_cmd or " ".join(cmd),
    )
    signals = extract_error_signals(raw)
    if signals:
        rec["signals"] = signals
    return rec


def _repo_name_from_url(url: str) -> str:
    raw = url.strip().rstrip("/")
    raw = re.sub(r"\.git$", "", raw, flags=re.IGNORECASE)
    return raw.split("/")[-1].split(":")[-1] or "repo"


def _valid_source(url: str) -> bool:
    u = url.strip()
    if u.startswith(("https://", "http://", "ssh://", "git@")):
        return True
    return Path(u).expanduser().exists()


def _read_text_limited(path: Path, limit: int = 6000) -> str:
    try:
        return path.read_text(encoding="utf-8", errors="replace")[:limit]
    except Exception:
        return ""


def detect_stack(repo: Path) -> dict:
    names = {p.name for p in repo.iterdir()} if repo.is_dir() else set()
    language = "unknown"
    if names & {"pyproject.toml", "requirements.txt", "setup.py", "Pipfile", "manage.py", "setup.cfg"} or any(
        n.endswith(".py") for n in names
    ):
        language = "python"
    elif "package.json" in names:
        language = "node"
    elif "Cargo.toml" in names:
        language = "rust"
    elif "go.mod" in names:
        language = "go"
    elif "Gemfile" in names:
        language = "ruby"
    elif names & {"pom.xml", "build.gradle"}:
        language = "java"

    info: dict = {
        "language": language,
        "has_requirements": "requirements.txt" in names,
        "has_pyproject": "pyproject.toml" in names,
        "has_setup_py": "setup.py" in names,
        "has_package_json": "package.json" in names,
        "has_package_lock": "package-lock.json" in names,
        "env_example": next(
            (n for n in (".env.example", ".env.sample", ".env.template") if n in names), None
        ),
        "has_env": ".env" in names,
        "run_hints": [],
        "python_version": None,
        "node_test_cmd": None,
        "node_start_cmd": None,
    }

    version_file = repo / ".python-version"
    if version_file.exists():
        ver = _read_text_limited(version_file, 20).strip().splitlines()
        if ver and re.match(r"^3\.\d+", ver[0].strip()):
            info["python_version"] = ver[0].strip()

    if info["has_package_json"]:
        try:
            pkg = json.loads(_read_text_limited(repo / "package.json", 60000))
            scripts = pkg.get("scripts") if isinstance(pkg, dict) else {}
            if isinstance(scripts, dict):
                test_script = str(scripts.get("test") or "")
                if test_script and "no test specified" not in test_script:
                    info["node_test_cmd"] = "npm test"
                if "start" in scripts:
                    info["node_start_cmd"] = "npm start"
                elif "dev" in scripts:
                    info["node_start_cmd"] = "npm run dev"
        except Exception:
            pass

    readme = ""
    for cand in ("README.md", "README.rst", "readme.md", "README"):
        if (repo / cand).exists():
            readme = _read_text_limited(repo / cand)
            break
    hints: list[str] = []
    for rx in (
        r"(uvicorn\s+[\w\.]+:[\w]+(?:\s+--[\w\-]+(?:\s+\S+)?)*)",
        r"(streamlit\s+run\s+\S+)",
        r"(python3?\s+[\w/\.\-]+\.py)",
        r"(flask\s+run(?:\s+--[\w\-]+)*)",
    ):
        for m in re.findall(rx, readme):
            m = m.strip()
            if m.startswith("python ") or m.startswith("python3 "):
                pass
            elif not m.startswith(("python", "python3")):
                m = f"python -m {m}" if m.startswith(("uvicorn", "flask")) else m
            if m not in hints:
                hints.append(m)
    if info.get("node_start_cmd") and info["node_start_cmd"] not in hints:
        hints.append(info["node_start_cmd"])
    info["run_hints"] = hints[:3]
    return info


def _pick_python(repo: Path, info: dict) -> str:
    ver = info.get("python_version")
    if ver:
        major_minor = ".".join(ver.split(".")[:2])
        cand = shutil.which(f"python{major_minor}")
        if cand:
            return cand
    if not ver and info.get("has_pyproject"):
        try:
            text = _read_text_limited(repo / "pyproject.toml", 8000)
            m = re.search(r"requires-python\s*=\s*[\"']>=\s*(3\.\d+)", text)
            if m:
                cand = shutil.which(f"python{m.group(1)}")
                if cand:
                    return cand
        except Exception:
            pass
    return shutil.which("python3") or sys.executable


def _python_test_target(repo: Path, info: dict) -> bool:
    if (repo / "tests").is_dir() or (repo / "test").is_dir():
        return True
    if any(repo.glob("test_*.py")) or any(repo.glob("*_test.py")):
        return True
    if (repo / "pytest.ini").exists() or (repo / "tox.ini").exists():
        return True
    return False


def _venv_env(repo: Path) -> dict:
    env = dict(os.environ)
    bin_dir = repo / ".venv" / "bin"
    if bin_dir.is_dir():
        env["VIRTUAL_ENV"] = str(repo / ".venv")
        env["PATH"] = f"{bin_dir}:{env.get('PATH', '')}"
    return env


def _start_verify(repo: Path, start_command: str, verify_url: str | None,
                  verify_seconds: int, steps: list[dict]) -> dict:
    cmd = shlex.split(start_command)
    if not cmd:
        return _step(steps, "verify_start", "skipped", output="Kein Startbefehl.")
    env = _venv_env(repo)
    try:
        proc = subprocess.Popen(
            cmd,
            cwd=str(repo),
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            env=env,
            start_new_session=True,
        )
    except Exception as e:
        return _step(steps, "verify_start", "failed", exit_code=1,
                     output=f"Start fehlgeschlagen: {e}", cmd=start_command)

    health_ok = None
    deadline = time.monotonic() + max(1, int(verify_seconds))
    alive = True
    while time.monotonic() < deadline:
        if proc.poll() is not None:
            alive = False
            break
        if verify_url:
            try:
                req = urllib.request.Request(verify_url, method="GET")
                with urllib.request.urlopen(req, timeout=1.5) as resp:
                    if 200 <= getattr(resp, "status", 200) < 400:
                        health_ok = True
                        break
            except Exception:
                pass
        time.sleep(0.3)

    if proc.poll() is None:
        try:
            os.killpg(os.getpgid(proc.pid), signal.SIGTERM)
        except Exception:
            try:
                proc.terminate()
            except Exception:
                pass
        try:
            proc.wait(timeout=2)
        except Exception:
            try:
                os.killpg(os.getpgid(proc.pid), signal.SIGKILL)
            except Exception:
                pass
    try:
        output, _ = proc.communicate(timeout=2)
    except Exception:
        output = ""

    if verify_url:
        ok = bool(health_ok)
        status = "ok" if ok else "failed"
        detail = (f"Healthcheck {verify_url}: "
                  + ("ok" if ok else "keine 2xx-Antwort innerhalb der Wartezeit"))
        if not alive:
            detail += f" (Prozess endete mit Code {proc.returncode})"
    else:
        ok = alive
        status = "ok" if ok else "failed"
        detail = f"Prozess lief {verify_seconds}s ohne Abbruch" if alive else f"Prozess endete mit Code {proc.returncode}"
    rec = _step(steps, "verify_start", status, exit_code=proc.returncode, output=detail + " " + (output or ""),
                cmd=start_command)
    rec["health_ok"] = health_ok
    return rec


def bootstrap_repo(parameters: dict, player=None, **kwargs) -> str:
    params = parameters or {}
    action = str(params.get("action") or "bootstrap").strip().lower()
    url = str(params.get("url") or "").strip()
    raw_path = str(params.get("path") or "").strip()
    name = str(params.get("name") or "").strip()

    def _truthy(val, default=True) -> bool:
        if val is None or val == "":
            return default
        if isinstance(val, bool):
            return val
        return str(val).strip().lower() in ("1", "true", "yes", "ja", "on")

    install = _truthy(params.get("install"), True)
    run_tests = _truthy(params.get("run_tests"), True)
    start_command = str(params.get("start_command") or "").strip()
    verify_url = str(params.get("verify_url") or "").strip() or None
    try:
        verify_seconds = max(1, min(int(params.get("verify_seconds") or 6), 60))
    except (TypeError, ValueError):
        verify_seconds = 6
    try:
        timeout = max(15, min(int(params.get("timeout") or 180), 900))
    except (TypeError, ValueError):
        timeout = 180

    steps: list[dict] = []

    # ── target resolution ──────────────────────────────────────────────────
    if raw_path:
        target = Path(raw_path).expanduser()
        if not target.is_absolute():
            target = _repo_root() / target
    elif url and _valid_source(url):
        target = _repo_root() / (name or _repo_name_from_url(url))
    else:
        return json.dumps(
            {"status": "error", "error": "Kein gültiges url oder path angegeben."},
            ensure_ascii=False,
        )

    if action == "detect":
        if not target.is_dir():
            return json.dumps(
                {"status": "error", "error": f"Repo-Pfad existiert nicht: {target}"},
                ensure_ascii=False,
            )
        stack = detect_stack(target)
        pb = Playbook()
        key = Playbook.key_for(url=url or None, path=target, name=name or None)
        return json.dumps(
            {
                "status": "ok",
                "action": "detect",
                "repo": str(target),
                "playbook_key": key,
                "stack": stack,
                "playbook_previous": pb.lookup(key),
            },
            ensure_ascii=False,
        )

    if action not in ("bootstrap", "setup", "run_repo"):
        return json.dumps(
            {"status": "error", "error": f"Unbekannte Aktion: {action} (bootstrap|detect)"},
            ensure_ascii=False,
        )

    # ── 1) clone / open ────────────────────────────────────────────────────
    cloned = False
    if url:
        if not _valid_source(url):
            return json.dumps(
                {"status": "error", "error": f"Ungültige Repo-URL: {url}"},
                ensure_ascii=False,
            )
        if target.exists():
            if (target / ".git").exists():
                _step(steps, "clone", "skipped", output=f"Repo existiert bereits: {target}")
            elif target.is_dir() and not any(target.iterdir()):
                pass
            else:
                return json.dumps(
                    {
                        "status": "error",
                        "error": f"Zielordner existiert und ist kein Git-Repo: {target}",
                        "repo": str(target),
                        "steps": steps,
                    },
                    ensure_ascii=False,
                )
        if not target.exists():
            target.parent.mkdir(parents=True, exist_ok=True)
            rec = _run_step(
                steps, "clone", ["git", "clone", "--depth", "1", url, str(target)],
                target.parent, timeout=min(timeout * 2, 600),
            )
            if rec["status"] != "ok":
                return _finalize("error", target, url, None, steps, player,
                                 error="git clone fehlgeschlagen")
            cloned = True
    elif not target.is_dir():
        return json.dumps(
            {
                "status": "error",
                "error": f"Repo-Pfad existiert nicht: {target}",
                "steps": steps,
            },
            ensure_ascii=False,
        )

    stack = detect_stack(target)
    language = stack["language"]
    pb = Playbook()
    key = Playbook.key_for(url=url or None, path=target, name=name or None)
    previous = pb.lookup(key)
    if previous:
        _step(steps, "playbook", "ok", output=f"Bekannter Eintrag gefunden: {_compact(json.dumps(previous, ensure_ascii=False))}")

    # ── 2) install ─────────────────────────────────────────────────────────
    install_ok = True
    install_commands: list[str] = []
    test_command = None

    if install and language == "python":
        py = _pick_python(target, stack)
        venv_py = target / ".venv" / "bin" / "python"
        if not venv_py.exists():
            rec = _run_step(steps, "venv", [py, "-m", "venv", ".venv"], target, timeout=120)
            if rec["status"] != "ok":
                install_ok = False
        if venv_py.exists():
            venv_py_s = str(venv_py)
            if stack["has_requirements"]:
                cmd = [venv_py_s, "-m", "pip", "install", "-r", "requirements.txt"]
                rec = _run_step(steps, "install", cmd, target, timeout=max(timeout, 300))
                if rec["status"] == "ok":
                    install_commands.append(" ".join(cmd[1:]))
                else:
                    install_ok = False
            elif stack["has_pyproject"] or stack["has_setup_py"]:
                cmd = [venv_py_s, "-m", "pip", "install", "-e", "."]
                rec = _run_step(steps, "install", cmd, target, timeout=max(timeout, 300))
                if rec["status"] == "ok":
                    install_commands.append(" ".join(cmd[1:]))
                else:
                    cmd2 = [venv_py_s, "-m", "pip", "install", "."]
                    rec2 = _run_step(steps, "install_plain", cmd2, target, timeout=max(timeout, 300))
                    if rec2["status"] == "ok":
                        install_commands.append(" ".join(cmd2[1:]))
                    else:
                        install_ok = False
            else:
                _step(steps, "install", "skipped", output="Keine requirements.txt/pyproject.toml gefunden.")
    elif install and language == "node":
        npm = shutil.which("npm")
        if not npm:
            _step(steps, "install", "failed", exit_code=127, output="npm nicht gefunden.")
            install_ok = False
        else:
            cmd = [npm, "ci"] if stack["has_package_lock"] else [npm, "install"]
            rec = _run_step(steps, "install", cmd, target, timeout=max(timeout, 300))
            if rec["status"] == "ok":
                install_commands.append(" ".join(cmd[1:]))
            else:
                install_ok = False
    elif install:
        _step(steps, "install", "skipped", output=f"Kein Installer für Sprache '{language}'.")

    # ── 3) .env from example ───────────────────────────────────────────────
    if stack["env_example"] and not stack["has_env"]:
        try:
            shutil.copyfile(target / stack["env_example"], target / ".env")
            _step(steps, "env", "ok", output=f"{stack['env_example']} → .env kopiert (Platzhalter ausfüllen).")
        except Exception as e:
            _step(steps, "env", "failed", exit_code=1, output=f"Kopieren fehlgeschlagen: {e}")

    # ── 4) tests ───────────────────────────────────────────────────────────
    test_status = "skipped"
    if run_tests and language == "python" and (target / ".venv" / "bin" / "python").exists():
        if _python_test_target(target, stack):
            venv_py_s = str(target / ".venv" / "bin" / "python")
            cmd = [venv_py_s, "-m", "pytest", "-q"]
            rec = _run_step(steps, "tests", cmd, target, timeout=max(timeout, 240))
            if rec["status"] != "ok" and "No module named pytest" in (rec.get("output") or ""):
                irec = _run_step(steps, "install_pytest", [venv_py_s, "-m", "pip", "install", "pytest"],
                                 target, timeout=180)
                if irec["status"] == "ok":
                    rec = _run_step(steps, "tests", cmd, target, timeout=max(timeout, 240))
            test_status = rec["status"]
            if rec["status"] == "ok":
                test_command = "python -m pytest -q"
        else:
            _step(steps, "tests", "skipped", output="Keine Testdateien gefunden.")
    elif run_tests and language == "node" and stack.get("node_test_cmd"):
        rec = _run_step(steps, "tests", ["npm", "test"], target, timeout=max(timeout, 240),
                        env={**_venv_env(target), "CI": "1"})
        test_status = rec["status"]
        if rec["status"] == "ok":
            test_command = "npm test"
    elif run_tests:
        _step(steps, "tests", "skipped", output="Kein Testkommando erkannt.")

    # ── 5) optional start + verify ─────────────────────────────────────────
    run_cmd_used = None
    if start_command or verify_url:
        if not start_command and verify_url:
            try:
                with urllib.request.urlopen(verify_url, timeout=2) as resp:
                    ok = 200 <= getattr(resp, "status", 200) < 400
                _step(steps, "verify_url", "ok" if ok else "failed", output=f"Healthcheck {verify_url}: {ok}")
            except Exception as e:
                _step(steps, "verify_url", "failed", output=f"Healthcheck {verify_url} fehlgeschlagen: {e}")
        else:
            rec = _start_verify(target, start_command, verify_url, verify_seconds, steps)
            if rec["status"] == "ok":
                run_cmd_used = start_command
    elif stack["run_hints"]:
        _step(steps, "run_hint", "skipped",
              output="Startbefehl erkannt: " + " | ".join(stack["run_hints"]))

    # ── 6) playbook ────────────────────────────────────────────────────────
    failed = [s for s in steps if s["status"] == "failed"]
    if not failed and install_ok:
        status = "ok"
    elif failed and any(s["step"] == "clone" for s in failed):
        status = "error"
    else:
        status = "partial"
    if previous and not install_ok:
        status = "partial"

    entry = {
        "url": url or None,
        "path": str(target),
        "language": language,
        "install_commands": install_commands or (previous or {}).get("install_commands") or [],
        "test_command": test_command or (previous or {}).get("test_command"),
        "run_hints": stack.get("run_hints") or (previous or {}).get("run_hints") or [],
        "status": status,
        "notes": [
            f"env_from_example={stack['env_example']}" if stack.get("env_example") else None,
            f"tests={test_status}",
        ],
    }
    entry = {k: v for k, v in entry.items() if v is not None}
    saved = False
    if status in ("ok", "partial") and target.is_dir():
        saved = pb.remember(key, entry) is not None

    return _finalize(status, target, url, language, steps, player,
                     extra={
                         "playbook_key": key,
                         "playbook_saved": saved,
                         "playbook_previous": previous,
                         "install_ok": install_ok,
                         "test_status": test_status,
                         "cloned": cloned,
                         "run_hints": stack.get("run_hints", []),
                         "run_command_verified": run_cmd_used,
                         "next_hint": (
                             "Status ok – nutze run_hints für den Start."
                             if status == "ok" else
                             "Schritte mit status=failed prüfen, Fehler beheben und erneut bootstrappen."
                         ),
                     })


def _finalize(status: str, target: Path, url: str, language: str | None,
              steps: list[dict], player, *, error: str | None = None,
              extra: dict | None = None) -> str:
    payload = {
        "status": status,
        "repo": str(target),
        "source": url or None,
        "language": language,
        "steps": steps,
    }
    if error:
        payload["error"] = error
    if extra:
        payload.update(extra)
    if player is not None:
        try:
            ok_n = sum(1 for s in steps if s["status"] == "ok")
            player.write_log(f"SYS: Repo-Bootstrap {target.name}: {status} ({ok_n} ok, {len(steps)} Schritte).")
        except Exception:
            pass
    return json.dumps(payload, ensure_ascii=False)


def repo_bootstrap_handler(parameters: dict, player=None, **kwargs) -> str:
    try:
        return bootstrap_repo(parameters, player=player)
    except Exception as e:
        return json.dumps({"status": "error", "error": f"{type(e).__name__}: {e}"}, ensure_ascii=False)


TOOL = {
    "name": "repo_bootstrap",
    "description": (
        "Clones or opens an existing/forked git repository, detects the stack, creates a venv, "
        "installs dependencies, copies .env.example to .env, runs tests and optionally starts the "
        "app for a health check, saving verified commands to the playbook. Use for 'Repo/Fork "
        "klonen, installieren, einrichten, starten'. Requires HUD confirmation; report only the "
        "real step results, never invent success."
    ),
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "action": {"type": "STRING", "description": "bootstrap (default) | detect"},
            "url": {"type": "STRING", "description": "Git URL to clone (https/ssh/git@)."},
            "path": {"type": "STRING", "description": "Existing local repo folder (alternative to url)."},
            "name": {"type": "STRING", "description": "Folder name under ~/Projects when cloning."},
            "install": {"type": "BOOLEAN", "description": "Install dependencies (default true)."},
            "run_tests": {"type": "BOOLEAN", "description": "Run tests after install (default true)."},
            "start_command": {"type": "STRING", "description": "Optional command to start the app for verification."},
            "verify_url": {"type": "STRING", "description": "Optional health URL to poll while the app starts."},
            "verify_seconds": {"type": "INTEGER", "description": "Seconds to wait for health (default 6)."},
            "timeout": {"type": "INTEGER", "description": "Command timeout seconds (default 180)."},
        },
        "required": [],
    },
    "handler": repo_bootstrap_handler,
}
