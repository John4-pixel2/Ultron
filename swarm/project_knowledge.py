"""Read-only project knowledge and environment state for the Master Sommelier.

The curated project map lives in ``docs/PROJECT_KNOWLEDGE.md`` (DE) and
``docs/PROJECT_KNOWLEDGE_EN.md`` (EN). In addition to that static documentation,
this module gathers a small live snapshot (local port
checks, dashboard PID, git branch, harvester data files) so the chat can answer
mentor questions about architecture, projects, integrations and dashboard states
without inventing facts.
"""

from __future__ import annotations

import json
import os
import re
import shutil
import socket
import subprocess
from datetime import datetime
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Tuple

from swarm.i18n import DEFAULT_LANGUAGE, normalize_language

PROJECT_KNOWLEDGE_RELPATH = Path("docs") / "PROJECT_KNOWLEDGE.md"
PROJECT_KNOWLEDGE_EN_RELPATH = Path("docs") / "PROJECT_KNOWLEDGE_EN.md"
MAX_KNOWLEDGE_CHARS = 40000

# Locally documented services/dashboards. The probe is read-only (TCP connect)
# and only covers the loopback interface; it never starts or changes anything.
DASHBOARD_PROBES: List[Dict[str, Any]] = [
    {
        "port": 8501,
        "label": "Swarm Control Center (aktives Dashboard)",
        "label_en": "Swarm Control Center (active dashboard)",
        "path": "scripts/swarm_dashboard.py",
    },
    {
        "port": 8502,
        "label": "Banking / Hall of Agents (dokumentiert)",
        "label_en": "Banking / Hall of Agents (documented)",
        "path": "pages/ai_agents.py",
    },
    {
        "port": 8503,
        "label": "Harvester Dashboard (dokumentiert)",
        "label_en": "Harvester Dashboard (documented)",
        "path": "pages/harvester_dashboard.py",
    },
    {
        "port": 8504,
        "label": "AI Research Lab / Navigation Hub (dokumentiert)",
        "label_en": "AI Research Lab / Navigation Hub (documented)",
        "path": "research_lab/dashboard.py, pages/navigation_hub.py",
    },
    {
        "port": 3001,
        "label": "FreeLLM-Proxy",
        "label_en": "FreeLLM proxy",
        "path": "freellmapi/",
    },
]


def load_project_knowledge(
    project_root: Path, language: str = DEFAULT_LANGUAGE
) -> str:
    """Load the curated project knowledge map for the selected language."""
    lang = normalize_language(language)
    relpath = (
        PROJECT_KNOWLEDGE_EN_RELPATH
        if lang == "en"
        else PROJECT_KNOWLEDGE_RELPATH
    )
    path = Path(project_root) / relpath
    try:
        text = path.read_text(encoding="utf-8").strip()
    except Exception:
        if lang == "en":
            return (
                "### Project knowledge\n"
                f"(The curated file `{relpath}` is missing. Answer only with "
                "verified information from the page map and system state and "
                "point to the missing project knowledge file.)"
            )
        return (
            f"### Projektwissen\n"
            f"(Die kuratierte Datei `{relpath}` fehlt. "
            "Antworte nur mit verifizierten Angaben aus Seitenkarte und "
            "Systemzustand und verweise auf die fehlende Projektwissensdatei.)"
        )
    if not text:
        if lang == "en":
            return f"### Project knowledge\n(The file `{relpath}` is empty.)"
        return (
            f"### Projektwissen\n"
            f"(Die Datei `{relpath}` ist leer.)"
        )
    if len(text) > MAX_KNOWLEDGE_CHARS:
        suffix = "\n…(project knowledge truncated)" if lang == "en" else "\n…(Projektwissen gekürzt)"
        text = text[:MAX_KNOWLEDGE_CHARS].rstrip() + suffix
    if lang == "en":
        return (
            f"### Project knowledge (source: `{relpath.as_posix()}`)\n"
            f"{text}"
        )
    return (
        f"### Projektwissen (Quelle: `{relpath.as_posix()}`)\n"
        f"{text}"
    )


def _read_json(path: Path) -> Optional[Dict[str, Any]]:
    try:
        return json.loads(Path(path).read_text(encoding="utf-8"))
    except Exception:
        return None


def _probe_port(port: int, host: str = "127.0.0.1", timeout: float = 0.15) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except OSError:
        return False


def _dashboard_pid_state(project_root: Path) -> Tuple[Optional[int], bool]:
    pid_file = Path(project_root) / "logs" / "swarm" / "dashboard.pid"
    try:
        pid = int(pid_file.read_text(encoding="utf-8").strip())
    except Exception:
        return None, False
    try:
        os.kill(pid, 0)
        return pid, True
    except PermissionError:
        return pid, True
    except OSError:
        return pid, False


def _git_info(project_root: Path) -> Tuple[Optional[str], Optional[str]]:
    root = Path(project_root)
    branch: Optional[str] = None
    remote: Optional[str] = None
    try:
        head = (root / ".git" / "HEAD").read_text(encoding="utf-8").strip()
        if head.startswith("ref: refs/heads/"):
            branch = head[len("ref: refs/heads/") :]
        elif head:
            branch = f"detached@{head[:12]}"
    except Exception:
        pass
    try:
        config = (root / ".git" / "config").read_text(encoding="utf-8")
        match = re.search(
            r'\[remote "origin"\][^\n]*\n(?:\s+[^\n]*\n)*?\s*url\s*=\s*(\S+)',
            config,
        )
        if match:
            remote = match.group(1)
    except Exception:
        pass
    return branch, remote


def _harvester_data_state(
    project_root: Path, language: str = DEFAULT_LANGUAGE
) -> str:
    en = normalize_language(language) == "en"
    data_dir = Path(project_root) / ".harvester_data" / "github_research"
    try:
        if not data_dir.is_dir():
            return "present=no" if en else "vorhanden=nein"
        files = sorted(
            (p for p in data_dir.iterdir() if p.is_file()),
            key=lambda p: p.stat().st_mtime,
            reverse=True,
        )
        if not files:
            return "present=yes, files=0" if en else "vorhanden=ja, Dateien=0"
        if en:
            return f"present=yes, files={len(files)}, newest={files[0].name}"
        return f"vorhanden=ja, Dateien={len(files)}, neueste={files[0].name}"
    except Exception:
        return "present=unknown" if en else "vorhanden=unbekannt"


def _launchagent_state(
    label: str, language: str = DEFAULT_LANGUAGE
) -> Optional[str]:
    """Read-only launchd state on macOS; None when launchctl is unavailable."""
    en = normalize_language(language) == "en"
    launchctl = shutil.which("launchctl")
    if not launchctl:
        return None
    try:
        proc = subprocess.run(
            [launchctl, "print", f"gui/{os.getuid()}/{label}"],
            capture_output=True,
            text=True,
            timeout=1.0,
        )
    except Exception:
        return "unknown" if en else "unbekannt"
    if proc.returncode != 0:
        return "not loaded" if en else "nicht geladen"
    state = ""
    for line in proc.stdout.splitlines():
        stripped = line.strip()
        if stripped.startswith("state = "):
            state = stripped.split("=", 1)[1].strip()
            break
    if state == "running":
        return "loaded, running" if en else "geladen, läuft"
    if en:
        return "loaded, currently inactive (e.g. interval job)"
    return "geladen, aktuell nicht aktiv (z. B. Intervall-Job)"


def build_environment_summary(
    project_root: Path,
    port_probe: Optional[Callable[[int], bool]] = None,
    language: str = DEFAULT_LANGUAGE,
) -> str:
    """Return a compact, read-only snapshot of the live local environment."""
    en = normalize_language(language) == "en"
    project_root = Path(project_root)
    probe = port_probe or _probe_port
    port_cache: Dict[int, bool] = {}
    if en:
        lines: List[str] = [
            f"Timestamp of live check: {datetime.now().isoformat(timespec='seconds')}"
        ]
    else:
        lines = [
            f"Zeitpunkt der Live-Prüfung: {datetime.now().isoformat(timespec='seconds')}"
        ]

    branch, remote = _git_info(project_root)
    if branch or remote:
        unknown = "unknown" if en else "unbekannt"
        lines.append(
            "Git: "
            f"branch={branch or unknown}, "
            f"origin={remote or unknown}"
        )

    lines.append(
        "Local port check (read-only, 127.0.0.1):"
        if en else "Lokale Port-Prüfung (read-only, 127.0.0.1):"
    )
    for item in DASHBOARD_PROBES:
        port = int(item["port"])
        if port not in port_cache:
            try:
                port_cache[port] = bool(probe(port))
            except Exception:
                port_cache[port] = False
        label = item.get("label_en") if en else item["label"]
        status = (
            ("open/reachable" if port_cache[port] else "closed/unreachable")
            if en
            else ("offen/erreichbar" if port_cache[port] else "geschlossen/nicht erreichbar")
        )
        path_label = "Path" if en else "Pfad"
        lines.append(
            f"- Port {port} ({label}): {status} | {path_label}: {item['path']}"
        )

    pid, alive = _dashboard_pid_state(project_root)
    if pid is not None:
        if en:
            lines.append(
                f"Swarm dashboard PID (logs/swarm/dashboard.pid): {pid} "
                f"({'process alive' if alive else 'process not active'})"
            )
        else:
            lines.append(
                f"Swarm-Dashboard-PID (logs/swarm/dashboard.pid): {pid} "
                f"({'Prozess lebt' if alive else 'Prozess nicht aktiv'})"
            )
    else:
        lines.append(
            "Swarm dashboard PID: no PID file present"
            if en else "Swarm-Dashboard-PID: keine PID-Datei vorhanden"
        )

    templates = [
        "deploy/launchd/com.sommelier.freellm.plist",
        "deploy/launchd/com.sommelier.swarm.plist",
    ]
    present_templates = [
        rel for rel in templates if (project_root / rel).is_file()
    ]
    lines.append(
        ("LaunchAgent templates: " if en else "LaunchAgent-Templates: ")
        + (
            ", ".join(present_templates)
            if present_templates
            else ("none found" if en else "keine gefunden")
        )
    )

    installed = []
    launch_agents_dir = Path.home() / "Library" / "LaunchAgents"
    for name in ("com.sommelier.freellm.plist", "com.sommelier.swarm.plist"):
        if (launch_agents_dir / name).is_file():
            installed.append(name)
    lines.append(
        (
            "Installed LaunchAgents in ~/Library/LaunchAgents: "
            if en else "Installierte LaunchAgents in ~/Library/LaunchAgents: "
        )
        + (
            ", ".join(installed)
            if installed
            else ("none found" if en else "keine gefunden")
        )
    )
    agent_states = []
    for label in ("com.sommelier.freellm", "com.sommelier.swarm"):
        state = _launchagent_state(label, language="en" if en else "de")
        if state is not None:
            agent_states.append(f"{label}={state}")
    if agent_states:
        lines.append(
            (
                "LaunchAgent status (launchctl, read-only): "
                if en else "LaunchAgent-Status (launchctl, read-only): "
            )
            + "; ".join(agent_states)
        )

    health_snapshot = _read_json(
        project_root / ".knowledge" / "dashboard_health.json"
    )
    if isinstance(health_snapshot, dict) and health_snapshot.get("last_update"):
        if en:
            lines.append(
                "Dashboard health snapshot `.knowledge/dashboard_health.json`: "
                f"last_update={health_snapshot.get('last_update')} "
                "(historical snapshot, do not treat as live state)"
            )
        else:
            lines.append(
                "Dashboard-Health-Snapshot `.knowledge/dashboard_health.json`: "
                f"last_update={health_snapshot.get('last_update')} "
                "(historischer Snapshot, nicht als Live-Zustand werten)"
            )
    else:
        lines.append(
            "Dashboard health snapshot `.knowledge/dashboard_health.json`: not present"
            if en else
            "Dashboard-Health-Snapshot `.knowledge/dashboard_health.json`: nicht vorhanden"
        )

    lines.append(
        (
            "Harvester data `.harvester_data/github_research`: "
            if en else "Harvester-Daten `.harvester_data/github_research`: "
        )
        + _harvester_data_state(project_root, language="en" if en else "de")
    )
    return "\n".join(lines)
