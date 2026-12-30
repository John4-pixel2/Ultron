"""
Module for gathering project context, such as file structure and contents.
"""

import os
from pathlib import Path
from typing import Optional


class ProjectContextGatherer:
    """Gathers project context (structure and file contents) for AI analysis."""

    def __init__(self, project_root: Path):
        self.project_root = project_root
        self.ignored_dirs = {
            ".idea",
            ".venv",
            "__pycache__",
            "build",
            "dist",
            "experiments",
            "logs",
            "knowledge_base",
            "tools",
        }
        self.ignored_files = {
            "bank_accounts.json",
            ".aiexclude",
            "project_status.json",
            "refactoring_plan.json",
            "rejected_fixes.json",
            "ai_analysis_context.md",
            ".session_memory_customer_2.json",
            ".session_memory_manager.json",
        }

    def _get_project_structure(self) -> str:
        """
        Creates a string representation of the CORE project's directory structure.
        Scans for key root files first, then specific subdirectories for relevant context.
        """
        structure_lines = []
        for item in self.project_root.iterdir():
            if item.is_file() and item.name in [
                "README.md",
                "requirements.txt",
                "supervisor.py",
            ]:
                if item.name not in self.ignored_files:
                    structure_lines.append(item.name)
        core_dirs_to_scan = [
            self.project_root / "src",
            self.project_root / "templates",
            self.project_root / "tests",
        ]
        for core_dir in core_dirs_to_scan:
            if not core_dir.is_dir():
                continue
            for root, dirs, files in os.walk(core_dir, topdown=True):
                dirs[:] = [d for d in dirs if d not in self.ignored_dirs]
                level = len(Path(root).relative_to(self.project_root).parts)
                indent = " " * 4 * level
                structure_lines.append(f"{indent}{os.path.basename(root)}/")
                sub_indent = " " * 4 * (level + 1)
                for f in files:
                    if f not in self.ignored_files and (not f.endswith(".log")):
                        structure_lines.append(f"{sub_indent}{f}")
        return f"{os.path.basename(self.project_root)}/\n" + "\n".join(structure_lines)

    def get_single_file_content(self, relative_path_str: str) -> Optional[str]:
        """
        Reads the content of a single file, checking it's within the project root for security.
        """
        try:
            clean_path = relative_path_str.strip()
            target_path = (self.project_root / clean_path).resolve()
            if (
                self.project_root.resolve() in target_path.parents
                or self.project_root.resolve() == target_path.parent
            ):
                if target_path.is_file():
                    with open(target_path, "r", encoding="utf-8") as f:
                        return f.read()
        except Exception:
            return None
        return None
