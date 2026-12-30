"""
System Context Provider
=======================
Lädt maschinenverifizierte Systemdaten (Inventare, Audit-Registry)
und stellt sie als kompakten Kontext für Expert-Analysen bereit.

Quellen:
- data/project_inventory.json  (scripts/project_inventory.py)
- data/agent_inventory.json    (scripts/agent_inventory.py)
- .system_audit_registry.json  (SystemAuditOrchestrator)
"""

import json
import subprocess
from pathlib import Path
from typing import Any, Dict, Optional

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent


def _load_json(path: Path) -> Optional[Dict[str, Any]]:
    try:
        if path.exists():
            return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        pass
    return None


def _git_commit_count() -> int:
    try:
        out = subprocess.run(
            ["git", "rev-list", "--count", "HEAD"],
            cwd=PROJECT_ROOT, capture_output=True, text=True, timeout=5,
        )
        return int(out.stdout.strip()) if out.returncode == 0 else 0
    except Exception:
        return 0


def load_system_context() -> Dict[str, Any]:
    """
    Baut einen kompakten, datengestützten System-Kontext.
    Gibt ein leeres Dict zurück, wenn keine Inventar-Daten vorliegen.
    """
    ctx: Dict[str, Any] = {"available": False}

    proj = _load_json(PROJECT_ROOT / "data" / "project_inventory.json")
    agent = _load_json(PROJECT_ROOT / "data" / "agent_inventory.json")
    audit = _load_json(PROJECT_ROOT / ".system_audit_registry.json")

    if proj:
        s = proj.get("summary", {})
        ctx["project"] = {
            "total_py_files": proj.get("total_py_files_scanned", 0),
            "root_files": proj.get("root_files_classified", 0),
            "entrypoints": s.get("entrypoint", 0),
            "entrypoint_library": s.get("entrypoint+library", 0),
            "libraries": s.get("library", 0),
            "demo_test": s.get("demo_test", 0),
            "orphans": s.get("orphan", 0),
            "script_collection_ratio": round(
                (s.get("entrypoint", 0) + s.get("entrypoint+library", 0))
                / max(proj.get("root_files_classified", 1), 1), 2
            ),
        }

    if agent:
        s = agent.get("summary", {})
        ctx["agents"] = {
            "core": s.get("core", 0),
            "production": s.get("production", 0),
            "internal": s.get("internal", 0),
            "demo_test": s.get("demo_test", 0),
            "orphan": s.get("orphan", 0),
        }

    if audit:
        cats = audit.get("categories", {})
        ctx["audit"] = {
            "total_entries": audit.get("metadata", {}).get("total_entries", 0),
            "insights": len(cats.get("insights", {})),
            "paths": len(cats.get("paths", {})),
            "systems": len(cats.get("systems", {})),
        }

    ctx["git_commits"] = _git_commit_count()
    ctx["available"] = bool(ctx.get("project") or ctx.get("agents"))
    return ctx


def format_context_for_prompt(ctx: Dict[str, Any]) -> str:
    """Formatiert den Kontext als kompakten Text für Prompts/Analysen."""
    if not ctx.get("available"):
        return ""
    lines = ["SYSTEM-KONTEXT (verifizierte Inventar-Daten):"]
    if "project" in ctx:
        p = ctx["project"]
        lines.append(
            f"- Root-Level .py: {p['root_files']} | Entry-Points: {p['entrypoints']} "
            f"| Libraries: {p['libraries']} | Demo/Test: {p['demo_test']} "
            f"| Verwaist: {p['orphans']} | Skript-Quote: {p['script_collection_ratio']:.0%}"
        )
    if "agents" in ctx:
        a = ctx["agents"]
        lines.append(
            f"- swarm/agents: {a['core']} core, {a['production']} production, "
            f"{a['internal']} internal, {a['demo_test']} demo, {a['orphan']} orphan"
        )
    if "audit" in ctx:
        au = ctx["audit"]
        lines.append(
            f"- Audit-Registry: {au['total_entries']} Einträge "
            f"({au['insights']} insights, {au['paths']} paths, {au['systems']} systems)"
        )
    lines.append(f"- Git-Commits gesamt: {ctx.get('git_commits', 0)}")
    return "\n".join(lines)
