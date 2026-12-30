"""
AI Context Builder
This module is the "memory database" for the AI. It gathers and formats
the necessary information (context) for different user roles before
sending it to the Groq API.
"""

import json
import os
from pathlib import Path
from typing import TYPE_CHECKING, Any, Dict, List

if TYPE_CHECKING:
    from src.core.banking_system import BankingSystem


def _read_file_content(file_path: Path) -> str:
    """A robust helper to read file content with error handling."""
    if not file_path.is_file():
        return f"File '{file_path.name}' not found."
    try:
        return file_path.read_text(encoding="utf-8")
    except Exception as e:
        return f"Error reading file '{file_path.name}': {e}"


def _read_json_file(file_path: Path) -> Dict[str, Any]:
    """A robust helper to read and parse a JSON file."""
    content = _read_file_content(file_path)
    if "not found" in content or "Error reading" in content:
        return {"error": content}
    try:
        return json.loads(content)
    except json.JSONDecodeError:
        return {"error": f"Invalid JSON in file: {file_path.name}"}


def get_project_structure(root_dir: Path) -> str:
    """
    Generates a high-level summary of the project's file structure,
    listing top-level files and directories.
    """
    structure = ["Project Root Structure:"]
    try:
        if not root_dir.is_dir():
            return "Provided root path is not a valid directory."
        ignored_items = {".git", ".idea", ".venv", "__pycache__", "logs", ".DS_Store"}
        filtered_items = [
            item for item in root_dir.iterdir() if item.name not in ignored_items
        ]
        for item in sorted(filtered_items, key=lambda p: (p.is_file(), p.name)):
            if item.is_dir():
                structure.append(f"  - {item.name}/")
            elif item.is_file():
                structure.append(f"  - {item.name}")
        if not filtered_items:
            structure.append("  (No relevant files or directories found at the root.)")
    except FileNotFoundError:
        return "Could not list project structure for the given root directory."
    except Exception as e:
        return f"An error occurred while analyzing project structure: {e}"
    return "\n".join(structure)


def get_developer_context(project_root: Path) -> Dict[str, Any]:
    """
    Prepares an intelligent, summarized context for the Developer AI assistant.
    """
    return {
        "guideline_document": _read_file_content(project_root / "README.md"),
        "project_structure_summary": get_project_structure(project_root),
        "instruction": "This is a summary. You can request to read specific files using their path for more details.",
    }


def get_manager_context(
    banking_system: "BankingSystem", project_root: Path
) -> Dict[str, Any]:
    """Prepares a comprehensive context for the Manager AI assistant."""
    all_accounts = banking_system.list_all_accounts()
    banking_summary = {
        "total_accounts": len(all_accounts),
        "total_balance_eur": sum((acc.get_total_balance() for acc in all_accounts)),
        "accounts_summary": [
            {
                "owner": acc.owner,
                "customer_number": acc.customer_number,
                "balance_eur": acc.get_total_balance(),
            }
            for acc in all_accounts
        ],
    }
    project_status = _read_json_file(project_root / "project_status.json")
    feature_status = _read_json_file(project_root / "features.json")
    if "untested_or_incomplete_files" in project_status:
        existing_files: List[str] = []
        for f_path_str in project_status.get("untested_or_incomplete_files", []):
            if (project_root / f_path_str).exists():
                existing_files.append(f_path_str)
            else:
                if "analysis_notes" not in project_status:
                    project_status["analysis_notes"] = []
                project_status["analysis_notes"].append(
                    f"Stale reference: The file '{f_path_str}' is listed as problematic but no longer exists. This may indicate a 'ghost import' in another file that needs to be removed."
                )
        project_status["untested_or_incomplete_files"] = existing_files
    return {
        "banking_system_overview": banking_summary,
        "project_health_status": project_status,
        "feature_toggle_status": feature_status,
    }
