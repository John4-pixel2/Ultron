#!/usr/bin/env python3
"""
Project Inventory Scanner
=========================
Klassifiziert ALLE .py-Dateien des Projekts per Import-Graph-Analyse:

- entrypoint : hat `if __name__ == "__main__"` (direkt lauffähig)
- library    : wird von anderen Dateien importiert
- demo_test  : Pfad-/Dateiname-Marker (test_, demo_, phase, experiment, ...)
- orphan     : kein Importer, kein entrypoint -> tot

Ausgabe:
- data/project_inventory.json  (maschinenlesbar)
- docs/project_inventory.md    (menschenlesbar)
"""

import ast
import json
import os
import subprocess
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import List, Set

PROJECT_ROOT = Path(__file__).resolve().parent.parent
OUT_JSON = PROJECT_ROOT / "data" / "project_inventory.json"
OUT_MD = PROJECT_ROOT / "docs" / "project_inventory.md"

# Only skip venvs, caches, external project checkouts and pure data dirs.
# ALL real source dirs (src, core, swarm, pages, tests, examples, ...) must be
# scanned, otherwise importers in those dirs are invisible -> false "orphan" tier.
SKIP_DIRS = {
    # Python environments
    ".venv", ".venv_backup", ".venv_crewai", "venv_ai_core",
    "crewai_env", "venv_masterschool", "venv_streamlit", "venv_feedback",
    "temp_venv", "venv_sommelier", "rag_env", "notegpt_env", "venv",
    "venv_deepagents", "shannon_env",
    # JS / build / caches
    "node_modules", ".next", "__pycache__", ".pytest_cache", "dist", "instance",
    # VCS / IDE / agent tool dirs
    ".git", ".idea", ".vscode", ".streamlit", ".sandbox", "archive",
    ".evolutionary_lab", "evolver_workspace", ".harvester_data", ".ai_backups",
    ".improvement_engine", ".knowledge", ".unified_knowledge", ".sommelier_weinregal",
    ".sommelier_plans", ".sommelier_learning", ".learning", ".milestones",
    ".production", ".knowledge_base", ".predictive_cache", ".neural_cache",
    ".bayesian_models", ".ai_memory", ".standards", ".windsurf", ".claude",
    ".agents", ".codebuddy", ".continue", ".junie", ".kiro", ".zencoder",
    ".github", ".codemap_cache",
    # External project checkouts / sub-projects (own codebases)
    "freellmapi", "auto-browser", "github.com-notegpt-clone", "ai-dashboard",
    "ai_command_center_frontend", "ai_command_center_pwa", "frontend",
    "github_tool", "chroma_db", "multica", "paperclip", "hotel", "bots",
    "notegpt_clone", "hybrid-deployment", "replit_api", "neo_swarm",
    "research_lab", "simulation", "system-prompts-and-models-of-ai-tools",
    "comprehensive_swarm_garage", "integrations",
    # Pure data / artifact dirs (no meaningful .py importers)
    "data", "assets", "uploads", "training_datasets", "test_data",
    "terminal_data", "learning_data", "logs", "temp", "touch",
    "ai_testing_sandbox", "masterschool_cache", "masterschool_data",
    "masterschool_logs", "masterschool_screenshots", "real_masterschool_data",
    "hyperframes_output", "observation_data", "performance_results",
    "taskforce_reports", "vision_screenshots", "screenshots",
    "chroma_db", "memory", "knowledge_base", "metrics", "feedback",
    "blueprints", "nginx", "supabase", "static", "templates", "reports",
    "navigation_patterns", "queue", "smart_models", "success_tracker",
    "unified_screenshot_system", "monitoring", "models",
}

# Root-level .py files are the focus; we still index ALL scanned files as
# potential importers, but only classify files directly in PROJECT_ROOT.
NON_PRODUCTION_MARKERS = (
    "test_", "_test", "demo_", "_demo", "case_studies/", "phase",
    "experiment", "backup", ".bak", "fix_", "debug_", "check_",
    "validate_", "verify_", "analyze_", "analysis", "report",
    "quick_", "simple_", "minimal_", "mock_", "example_",
    "scratch", "tmp", "temp_", "old_", "new_", "final_",
    "working_", "stable_", "robust_", "enhanced_", "improved_",
    "ultimate_", "perfect_", "comprehensive_", "intelligent_",
    "advanced_", "smart_", "dynamic_", "adaptive_", "automated_",
    "autonomous_", "real_", "live_", "evolved_", "evolver_",
    "fluent_", "interactive_", "iterative_", "layered_",
    "multi_", "parallel_", "production_", "proactive_",
    "predictive_", "reactive_", "self_", "super_", "hyper_",
    "mega_", "micro_", "macro_", "meta_", "neo_", "proto_",
    "alpha_", "beta_", "gamma_", "delta_", "omega_",
)


@dataclass
class FileInfo:
    path: str
    lines: int
    has_main: bool
    classes: List[str] = field(default_factory=list)
    importers: List[str] = field(default_factory=list)
    tier: str = "orphan"
    last_commit: str = ""


def iter_py_files(root: Path):
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        for fn in filenames:
            if fn.endswith(".py"):
                yield Path(dirpath) / fn


def extract_imports(path: Path) -> Set[str]:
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
            elif node.level:
                mods.add("." * node.level)
    return mods


def has_main_guard(path: Path) -> bool:
    try:
        tree = ast.parse(path.read_text(encoding="utf-8", errors="replace"))
    except Exception:
        return False
    for node in ast.walk(tree):
        if isinstance(node, ast.If):
            try:
                if isinstance(node.test, ast.Compare):
                    left = node.test.left
                    if isinstance(left, ast.Name) and left.id == "__name__":
                        for comp in node.test.comparators:
                            if isinstance(comp, ast.Constant) and comp.value == "__main__":
                                return True
            except Exception:
                pass
    return False


def get_classes(path: Path) -> List[str]:
    try:
        tree = ast.parse(path.read_text(encoding="utf-8", errors="replace"))
    except Exception:
        return []
    return [
        n.name for n in ast.walk(tree)
        if isinstance(n, ast.ClassDef) and not n.name.startswith("_")
    ][:5]


def last_commit_date(rel_path: str) -> str:
    try:
        out = subprocess.run(
            ["git", "log", "-1", "--format=%cs", "--", rel_path],
            cwd=PROJECT_ROOT, capture_output=True, text=True, timeout=5,
        )
        return out.stdout.strip() if out.returncode == 0 else ""
    except Exception:
        return ""


def is_non_production(rel_path: str) -> bool:
    lower = rel_path.lower()
    return any(m in lower for m in NON_PRODUCTION_MARKERS)


def module_name_for(path: Path) -> str:
    rel = path.relative_to(PROJECT_ROOT)
    parts = list(rel.with_suffix("").parts)
    if parts[-1] == "__init__":
        parts = parts[:-1]
    return ".".join(parts)


def main():
    # 1. Collect all python files (root + all non-skipped dirs)
    py_files = list(iter_py_files(PROJECT_ROOT))
    print(f"📦 {len(py_files)} Python-Dateien gefunden")

    # 2. Build import graph for ALL files
    file_imports: dict[Path, Set[str]] = {}
    for p in py_files:
        file_imports[p] = extract_imports(p)

    # 3. For each ROOT-level .py file, find importers
    root_files = [p for p in py_files if p.parent == PROJECT_ROOT]
    print(f"🎯 {len(root_files)} Root-Level-Dateien zu klassifizieren")

    files_info = []
    for fpath in sorted(root_files):
        rel = str(fpath.relative_to(PROJECT_ROOT))
        stem = fpath.stem
        mod = module_name_for(fpath)

        importers = []
        for p, mods in file_imports.items():
            if p == fpath:
                continue
            hit = False
            for m in mods:
                if m == mod or m == stem:
                    hit = True
                    break
                # check if module path ends with our stem (e.g. src.foo.bar imports bar)
                if m.endswith(f".{stem}"):
                    hit = True
                    break
            if hit:
                importers.append(str(p.relative_to(PROJECT_ROOT)))

        lines = len(fpath.read_text(encoding="utf-8", errors="replace").splitlines())
        files_info.append(FileInfo(
            path=rel,
            lines=lines,
            has_main=has_main_guard(fpath),
            classes=get_classes(fpath),
            importers=sorted(set(importers)),
            last_commit=last_commit_date(rel),
        ))

    # 4. Classify tiers
    for fi in files_info:
        if not fi.importers and not fi.has_main:
            fi.tier = "orphan"
        elif fi.importers and fi.has_main:
            fi.tier = "entrypoint+library"
        elif fi.has_main:
            fi.tier = "entrypoint"
        elif fi.importers:
            fi.tier = "library"
        else:
            fi.tier = "orphan"

        # refine: if all importers are non-production, downgrade
        if fi.tier in ("library", "entrypoint+library"):
            prod_importers = [i for i in fi.importers if not is_non_production(i)]
            if not prod_importers:
                fi.tier = "demo_test"

    # 5. Write JSON
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "generated_at": datetime.now().isoformat(),
        "project_root": str(PROJECT_ROOT),
        "total_py_files_scanned": len(py_files),
        "root_files_classified": len(files_info),
        "files": [fi.__dict__ for fi in files_info],
        "summary": {
            tier: sum(1 for fi in files_info if fi.tier == tier)
            for tier in ("entrypoint", "entrypoint+library", "library", "demo_test", "orphan")
        },
    }
    OUT_JSON.write_text(json.dumps(payload, indent=2, ensure_ascii=False))

    # 6. Write Markdown report
    tier_labels = {
        "entrypoint": "🚀 Entry Points (nur __main__)",
        "entrypoint+library": "🔄 Entry Point + Library",
        "library": "📚 Library (importiert)",
        "demo_test": "🧪 Demo/Test-only",
        "orphan": "💀 Verwaist (kein Importer, kein main)",
    }
    lines = [
        "# Project Inventory — Root-Level Python-Dateien",
        "",
        f"**Generiert:** {payload['generated_at']}",
        f"**Gescannt:** {len(py_files)} .py-Dateien gesamt, {len(files_info)} Root-Level klassifiziert",
        "**Methode:** AST-Import-Graph (kein Text-Matching)",
        "",
        "## Summary",
        "",
        "| Tier | Anzahl |",
        "|------|--------|",
    ]
    for tier, label in tier_labels.items():
        lines.append(f"| {label} | {payload['summary'][tier]} |")
    lines.append("")

    for tier in ("entrypoint", "entrypoint+library", "library", "demo_test", "orphan"):
        group = [fi for fi in files_info if fi.tier == tier]
        if not group:
            continue
        lines.append(f"## {tier_labels[tier]} ({len(group)})")
        lines.append("")
        lines.append("| Datei | Zeilen | Klassen | Importer | Letzter Commit |")
        lines.append("|-------|--------|---------|----------|----------------|")
        for fi in group[:50]:  # cap at 50 per tier for readability
            imp = "<br>".join(f"`{i}`" for i in fi.importers[:3])
            if len(fi.importers) > 3:
                imp += f"<br>+{len(fi.importers)-3} weitere"
            lines.append(
                f"| `{fi.path}` | {fi.lines} | "
                f"{', '.join(fi.classes[:2]) or '-'} | {imp or '-'} | {fi.last_commit or '-'} |"
            )
        if len(group) > 50:
            lines.append(f"| ... | ... | ... | ... | ... |")
            lines.append(f"| **+{len(group)-50} weitere** | | | | |")
        lines.append("")

    OUT_MD.write_text("\n".join(lines))

    print(f"\n✅ Project Inventory geschrieben:")
    print(f"   {OUT_JSON}")
    print(f"   {OUT_MD}")
    print(f"\nSummary: {payload['summary']}")


if __name__ == "__main__":
    main()
