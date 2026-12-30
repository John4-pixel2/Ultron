#!/usr/bin/env python3
"""
Registriert die Ergebnisse von agent_inventory.py + project_inventory.py
als Audit-Einträge im SystemAuditOrchestrator (.system_audit_registry.json).
"""
import json
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from src.core.system_audit_orchestrator import SystemAuditOrchestrator


def main():
    audit = SystemAuditOrchestrator()

    # Agent Inventory
    agent_path = PROJECT_ROOT / "data" / "agent_inventory.json"
    if agent_path.exists():
        data = json.loads(agent_path.read_text())
        summary = data.get("summary", {})
        audit.add_insight(
            name="Agent Inventory 2026-12-01",
            insight=(
                f"Swarm-Agenten-Inventar: {summary.get('core',0)} core, "
                f"{summary.get('production',0)} production, "
                f"{summary.get('internal',0)} internal, "
                f"{summary.get('demo_test',0)} demo_test, "
                f"{summary.get('orphan',0)} orphan. "
                f"19 verwaiste Agenten nach archive/agents_dead/ archiviert."
            ),
            description="Import-Graph-Analyse aller swarm/agents/*.py via scripts/agent_inventory.py",
            status="active",
            metadata={
                "source": "scripts/agent_inventory.py",
                "report": "docs/agent_inventory.md",
                "data": "data/agent_inventory.json",
                "summary": summary,
            },
        )
        audit.add_path(
            name="Agent Inventory Report",
            path="docs/agent_inventory.md",
            description="Maschinenverifizierter Agenten-Inventar (Import-Graph)",
            status="active",
            metadata={"generated_by": "scripts/agent_inventory.py"},
        )
        audit.add_path(
            name="Dead Agents Archive",
            path="archive/agents_dead/",
            description="19 verwaiste Agenten + Backups, reversibel archiviert",
            status="deprecated",
            metadata={"count": 21, "reason": "orphan - kein Importer"},
        )

    # Project Inventory
    proj_path = PROJECT_ROOT / "data" / "project_inventory.json"
    if proj_path.exists():
        data = json.loads(proj_path.read_text())
        summary = data.get("summary", {})
        total = data.get("root_files_classified", 0)
        audit.add_insight(
            name="Project Structure Analysis 2026-12-01",
            insight=(
                f"Root-Level Analyse: {total} .py-Dateien. "
                f"{summary.get('entrypoint',0)} entrypoints, "
                f"{summary.get('entrypoint+library',0)} entrypoint+library, "
                f"{summary.get('library',0)} library, "
                f"{summary.get('demo_test',0)} demo_test, "
                f"{summary.get('orphan',0)} orphan. "
                f"Projekt ist strukturell eine Skript-Sammlung, kein Library-System."
            ),
            description="Import-Graph-Analyse aller Root-Level .py-Dateien via scripts/project_inventory.py",
            status="active",
            metadata={
                "source": "scripts/project_inventory.py",
                "report": "docs/project_inventory.md",
                "data": "data/project_inventory.json",
                "summary": summary,
                "total_scanned": data.get("total_py_files_scanned", 0),
            },
        )
        audit.add_path(
            name="Project Inventory Report",
            path="docs/project_inventory.md",
            description="Klassifizierung aller Root-Level Python-Dateien",
            status="active",
            metadata={"generated_by": "scripts/project_inventory.py"},
        )

    print("\n✅ Audit-Registry aktualisiert")


if __name__ == "__main__":
    main()
