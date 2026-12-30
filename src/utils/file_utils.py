"""
This module provides utility functions for file system operations, such as
listing project files and reading file content with line numbers.
"""

import os
from pathlib import Path
from typing import Any, Dict, List


def get_project_files(root_dir: Path, ignore_dirs: List[str] = None) -> Dict[str, Any]:
    """
    Recursively gets the structure of the project, ignoring specified directories.
    """
    if ignore_dirs is None:
        ignore_dirs = [".git", "__pycache__", ".idea", ".venv", "node_modules"]
    project_structure = {}
    for item in root_dir.iterdir():
        if item.name in ignore_dirs:
            continue
        if item.is_dir():
            project_structure[item.name] = get_project_files(item, ignore_dirs)
        else:
            project_structure[item.name] = "file"
    return project_structure


def get_file_content_with_line_numbers(file_path: Path) -> str:
    """
    Reads the content of a file and prepends line numbers to each line.
    Returns an error message if the file cannot be read.
    """
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            lines = f.readlines()
        numbered_lines = [f"{i + 1: >4}: {line}" for i, line in enumerate(lines)]
        return "".join(numbered_lines)
    except FileNotFoundError:
        return f"ERROR: File not found at '{file_path}'"
    except Exception as e:
        return f"ERROR: Could not read file '{file_path}'. Reason: {e}"
