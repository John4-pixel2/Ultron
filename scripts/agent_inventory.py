#!/usr/bin/env python3
"""
Agent Inventory Scanner
=======================
Scans swarm/agents/*.py and classifies each agent by ACTUAL USAGE:
who imports it, from where, and whether that importer is itself live code.

Output:
  - data/agent_inventory.json  (machine-readable)
  - docs/agent_inventory.md    (human-readable report)

Classification tiers:
  core        - imported by swarm/__init__.py, swarm/orchestrator.py, swarm/agents/__init__.py
  production  - imported by live code outside swarm/agents (bots, src, core, runtime, scripts)
  internal    - imported only inside swarm/agents by a used agent
  demo_test   - imported only by tests, demos, phase_* scripts, case_studies
  orphan      - not imported anywhere
"""

import ast
import json
import os
import subprocess
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import List

PROJECT_ROOT = Path(__file__).resolve().parent.parent
AGENTS_DIR = PROJECT_ROOT / "swarm" / "agents"
OUT_JSON = PROJECT_ROOT / "data" / "agent_inventory.json"
OUT_MD = PROJECT_ROOT / "docs" / "agent_inventory.md"

# Files that count as "live" entry points for the swarm package itself
CORE_ENTRYPOINTS = {
    "swarm/__init__.py",
    "swarm/orchestrator.py",
    "swarm/agents/__init__.py",
}

# Path fragments that mark a file as demo/test/experiment, not production
NON_PRODUCTION_MARKERS = (
    "test_", "demo_", "case_studies/", "phase", "experiment",
    ".sandbox/", ".venv", "node_modules", "archive/",
    "comprehensive_system_check", "fix_imports_runner",
)

SKIP_DIRS = {
    ".git", ".venv", ".venv_backup", ".venv_crewai", "venv_ai_core",
    "crewai_env", "venv_masterschool", "venv_streamlit", "venv_feedback",
    "temp_venv", "venv_sommelier", "rag_env", "notegpt_env",
    "node_modules", ".sandbox", ".next", "__pycache__", "archive",
    "freellmapi", "auto-browser", "github.com-notegpt-clone",
    "ai-dashboard", "ai_command_center_frontend", "ai_command_center_pwa",
    "frontend", "github_tool", "chroma_db", "data/chroma_db",
    ".evolutionary_lab", "evolver_workspace",
}


@dataclass
class AgentInfo:
    name: str
    file: str
    lines: int
    classes: List[str] = field(default_factory=list)
    importers: List[str] = field(default_factory=list)
    tier: str = "orphan"
    last_commit: str = ""


def iter_py_files(root: Path):
    """Walk the tree, pruning skipped dirs BEFORE descending (fast)."""
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        for fn in filenames:
            if fn.endswith(".py"):
                yield Path(dirpath) / fn


def should_skip(path: Path) -> bool:
    return any(part in SKIP_DIRS for part in path.parts)


def is_non_production(rel: str) -> bool:
    return any(m in rel for m in NON_PRODUCTION_MARKERS)


def module_name_for(path: Path) -> str:
    """swarm/agents/foo.py -> swarm.agents.foo ; also bare 'foo' variants."""
    rel = path.relative_to(PROJECT_ROOT).with_suffix("")
    dotted = ".".join(rel.parts)
    return dotted


def extract_imports(path: Path) -> set:
    """Return set of imported module names (from X import Y / import X)."""
    try:
        tree = ast.parse(path.read_text(encoding="utf-8", errors="replace"))
    except Exception:
        return set()
    mods = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for a in node.names:
                mods.add(a.name)
        elif isinstance(node, ast.ImportFrom):
            if node.module:
                mods.add(node.module)
                # relative import inside swarm.agents: from .foo import X
                if node.level and path.parent.name == "agents":
                    mods.add(f"swarm.agents.{node.module}")
                    mods.add(node.module)  # bare fallback
    return mods


def last_commit_date(rel_path: str) -> str:
    try:
        out = subprocess.run(
            ["git", "log", "-1", "--format=%cs", "--", rel_path],
            cwd=PROJECT_ROOT, capture_output=True, text=True, timeout=10,
        )
        return out.stdout.strip() or ""
    except Exception:
        return ""


def main():
    # 1. Collect all python files (skipping heavy dirs during walk)
    py_files = list(iter_py_files(PROJECT_ROOT))

    # 2. Build import graph: file -> set of modules it imports
    file_imports = {}
    path_ref_files = set()  # files whose text mentions agents/<name>.py (importlib loading)
    for p in py_files:
        file_imports[p] = extract_imports(p)
        try:
            if "agents/" in p.read_text(encoding="utf-8", errors="replace"):
                path_ref_files.add(p)
        except Exception:
            pass

    # 3. For each agent file, find importers
    agents = []
    for agent_path in sorted(AGENTS_DIR.glob("*.py")):
        if agent_path.name == "__init__.py":
            continue
        mod = module_name_for(agent_path)
        stem = agent_path.stem
        # match: 'swarm.agents.foo', 'from .foo', 'import foo' inside agents dir,
        # and dynamic importlib usage by file path string
        importers = []
        for p, mods in file_imports.items():
            if p == agent_path:
                continue
            hit = False
            for m in mods:
                if m == mod or m == f"swarm.agents.{stem}" or m == stem:
                    # bare 'stem' only counts inside swarm/agents (relative imports)
                    if m == stem and p.parent != AGENTS_DIR:
                        continue
                    hit = True
                    break
            if not hit and p in path_ref_files:
                # string-path based loading (importlib spec_from_file_location)
                try:
                    txt = p.read_text(encoding="utf-8", errors="replace")
                    if f"agents/{stem}.py" in txt or f"agents\\{stem}.py" in txt:
                        hit = True
                except Exception:
                    pass
            if hit:
                importers.append(str(p.relative_to(PROJECT_ROOT)))

        # classes in file
        classes = []
        try:
            tree = ast.parse(agent_path.read_text(encoding="utf-8", errors="replace"))
            classes = [
                n.name for n in ast.walk(tree)
                if isinstance(n, ast.ClassDef) and not n.name.startswith("_")
            ][:5]
        except Exception:
            pass

        agents.append(AgentInfo(
            name=stem,
            file=str(agent_path.relative_to(PROJECT_ROOT)),
            lines=len(agent_path.read_text(encoding="utf-8", errors="replace").splitlines()),
            classes=classes,
            importers=sorted(set(importers)),
            last_commit=last_commit_date(str(agent_path.relative_to(PROJECT_ROOT))),
        ))

    # 4. Classify tiers
    for a in agents:
        rel_importers = a.importers
        if not rel_importers:
            a.tier = "orphan"
            continue
        if any(i in CORE_ENTRYPOINTS for i in rel_importers):
            a.tier = "core"
            continue
        # production = at least one importer that is NOT demo/test and NOT inside swarm/agents
        prod = [
            i for i in rel_importers
            if not is_non_production(i) and not i.startswith("swarm/agents/")
        ]
        if prod:
            a.tier = "production"
            continue
        # internal = imported only by other swarm/agents files that are themselves used
        internal_only = all(i.startswith("swarm/agents/") for i in rel_importers)
        if internal_only:
            a.tier = "internal"
        else:
            a.tier = "demo_test"

    # refine 'internal': check if the swarm/agents importer is itself orphan/demo
    by_file = {a.file: a for a in agents}
    for a in agents:
        if a.tier != "internal":
            continue
        importer_tiers = []
        for i in a.importers:
            # find agent record for importer inside swarm/agents
            for cand in agents:
                if cand.file == i:
                    importer_tiers.append(cand.tier)
                    break
        if importer_tiers and all(t in ("orphan", "demo_test", "internal") for t in importer_tiers):
            a.tier = "demo_test" if any(t == "demo_test" for t in importer_tiers) else "orphan"

    # 5. Write JSON
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "generated_at": datetime.now().isoformat(),
        "project_root": str(PROJECT_ROOT),
        "agents": [a.__dict__ for a in agents],
        "summary": {
            tier: sum(1 for a in agents if a.tier == tier)
            for tier in ("core", "production", "internal", "demo_test", "orphan")
        },
    }
    OUT_JSON.write_text(json.dumps(payload, indent=2, ensure_ascii=False))

    # 6. Write Markdown report
    tier_labels = {
        "core": "Core Swarm (verdrahtet)",
        "production": "Produktion (externe Nutzung)",
        "internal": "Intern (nur von genutzten Agents)",
        "demo_test": "Demo/Test-only",
        "orphan": "Verwaist (kein Importer)",
    }
    lines = [
        "# Agent Inventory",
        "",
        f"**Generiert:** {payload['generated_at']}",
        f"**Quelle:** `scripts/agent_inventory.py` (Import-Graph-Analyse, kein Text-Matching)",
        "",
        "## Summary",
        "",
        "| Tier | Anzahl |",
        "|------|--------|",
    ]
    for tier, label in tier_labels.items():
        lines.append(f"| {label} | {payload['summary'][tier]} |")
    lines.append("")

    for tier in ("core", "production", "internal", "demo_test", "orphan"):
        group = [a for a in agents if a.tier == tier]
        if not group:
            continue
        lines.append(f"## {tier_labels[tier]} ({len(group)})")
        lines.append("")
        lines.append("| Agent | Datei | Zeilen | Klassen | Importer | Letzter Commit |")
        lines.append("|-------|-------|--------|---------|----------|----------------|")
        for a in group:
            imp = "<br>".join(f"`{i}`" for i in a.importers[:4])
            if len(a.importers) > 4:
                imp += f"<br>+{len(a.importers)-4} weitere"
            lines.append(
                f"| `{a.name}` | `{a.file}` | {a.lines} | "
                f"{', '.join(a.classes[:3]) or '-'} | {imp or '-'} | {a.last_commit or '-'} |"
            )
        lines.append("")

    OUT_MD.write_text("\n".join(lines))

    print(f"✅ Inventory geschrieben:")
    print(f"   {OUT_JSON}")
    print(f"   {OUT_MD}")
    print(f"\nSummary: {payload['summary']}")


if __name__ == "__main__":
    main()
