"""
Automated AI Debugger

This script creates a feedback loop:
1. Runs the test suite using ai_test_runner.
2. If tests pass, it runs a linter to check for code quality issues.
3. It groups linting issues by file, sorts them by severity (least issues first).
4. It sends the first issue from the "easiest" file to an AI assistant for a fix.
5. It applies the AI's suggested fix and repeats the cycle.
"""

import argparse
import json
import os
import re
import subprocess
import sys
from datetime import datetime
from io import StringIO
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional

from dotenv import load_dotenv
from pylint import lint
from pylint.reporters.text import TextReporter

load_dotenv()
PROJECT_ROOT = Path(__file__).parent.resolve()
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))
from src.utils.test_runner import run_tests_in_sandbox

from app_utils.i18n.get_text import get_text

# --- Helper Functions for Lint Fixes ---


def _fix_missing_final_newline(lines: List[str]) -> List[str]:
    if not "".join(lines).endswith("\n"):
        lines.append("\n")
    return lines


def _fix_trailing_whitespace(lines: List[str], line_num: int) -> List[str]:
    if line_num - 1 < len(lines):
        lines[line_num - 1] = lines[line_num - 1].rstrip() + "\n"
    return lines


def _fix_missing_module_docstring(lines: List[str], file_path: str) -> List[str]:
    try:
        from src.ai.agent_factory import AgentFactory, AgentType

        factory = AgentFactory()
        agents = factory.create_agents()
        developer_ai = agents.get(AgentType.DEVELOPER)
        if developer_ai:
            print(f"  - [AI Fix] Generating docstring for {file_path}...")
            content = "".join(lines)
            docstring = developer_ai.generate_docstring(content)
            lines.insert(0, f"{docstring}\n\n")
    except Exception as e:
        print(f"--- ❌ AI Docstring Generation Error for {file_path}: {e} ---")
    return lines


def _fix_import_order(full_path: Path) -> bool:
    try:
        subprocess.run(
            [sys.executable, "-m", "isort", str(full_path)],
            check=True,
            capture_output=True,
        )
        return True
    except (subprocess.CalledProcessError, FileNotFoundError) as e:
        print(f"--- ❌ isort-Fehler für {full_path}: {e} ---")
    return False


def _fix_invalid_constant_name(
    lines: List[str], line_num: int, issue_message: str
) -> List[str]:
    var_name_match = re.search('Constant name \\"(.*?)\\"', issue_message)
    if var_name_match and line_num - 1 < len(lines):
        var_name = var_name_match.group(1)
        lines[line_num - 1] = lines[line_num - 1].replace(var_name, var_name.upper())
    return lines


def _fix_line_too_long(full_path: Path) -> bool:
    try:
        subprocess.run(
            [sys.executable, "-m", "black", str(full_path)],
            check=True,
            capture_output=True,
        )
        return True
    except (subprocess.CalledProcessError, FileNotFoundError) as e:
        print(f"--- ❌ black-Fehler für {full_path}: {e.stderr or e} ---")
    return False


def _fix_unused_variable(
    lines: List[str], line_num: int, issue_message: str
) -> List[str]:
    var_name_match = re.search("Unused variable '([^']*)'", issue_message)
    if var_name_match and line_num - 1 < len(lines):
        var_name = var_name_match.group(1)
        if (
            f"as {var_name}" in lines[line_num - 1]
            and "except" in lines[line_num - 1].strip()
        ):
            lines[line_num - 1] = lines[line_num - 1].replace(f"as {var_name}", "as _")
    return lines


# --- Main Functions ---


def _handle_simple_lint_issues_directly(issue: dict, file_path: str) -> Optional[str]:
    """
    Behebt einfache, häufige Pylint-Fehler direkt durch Delegation an Helper-Funktionen.
    """
    issue_code = issue.get("code")
    line_num = issue.get("line")
    issue_message = issue.get("message", "")

    if not all([issue_code, line_num, issue_message]):
        return None

    fix_handlers: Dict[str, Callable] = {
        "missing-final-newline": lambda lines, **kwargs: _fix_missing_final_newline(
            lines
        ),
        "trailing-whitespace": lambda lines, **kwargs: _fix_trailing_whitespace(
            lines, line_num
        ),
        "missing-module-docstring": lambda lines, **kwargs: _fix_missing_module_docstring(
            lines, file_path
        ),
        "wrong-import-position": lambda **kwargs: _fix_import_order(
            PROJECT_ROOT / file_path
        ),
        "wrong-import-order": lambda **kwargs: _fix_import_order(
            PROJECT_ROOT / file_path
        ),
        "invalid-name": lambda lines, **kwargs: (
            _fix_invalid_constant_name(lines, line_num, issue_message)
            if "Constant name" in issue_message
            else lines
        ),
        "line-too-long": lambda **kwargs: _fix_line_too_long(PROJECT_ROOT / file_path),
        "unused-variable": lambda lines, **kwargs: _fix_unused_variable(
            lines, line_num, issue_message
        ),
    }

    handler = fix_handlers.get(issue_code)
    if not handler:
        return None

    try:
        full_path = PROJECT_ROOT / file_path
        with open(full_path, "r", encoding="utf-8") as f:
            original_lines = f.readlines()

        # Some handlers operate on the file path directly
        if issue_code in [
            "wrong-import-position",
            "wrong-import-order",
            "line-too-long",
        ]:
            if handler():
                return issue_code
            return None

        # Other handlers operate on the file content
        modified_lines = handler(lines=list(original_lines))

        if modified_lines != original_lines:
            with open(full_path, "w", encoding="utf-8") as f:
                f.writelines(modified_lines)
            return issue_code

    except Exception as e:
        print(f"--- ❌ Internal Fixer Error for {file_path} ({issue_code}): {e} ---")

    return None


# ... (The rest of the file remains the same) ...


def get_current_git_branch() -> str | None:
    # ...
    pass


def switch_to_dev_branch(dev_branch_name: str = "dev/ai-refactoring") -> bool:
    # ...
    pass


def _extract_failure_details(traceback_str: str, test_name: str) -> dict:
    # ...
    pass


def run_tests_and_get_results() -> dict:
    # ...
    pass


def find_and_report_empty_packages(target_dir: Path) -> list[str]:
    # ...
    pass


def run_linter_and_get_results(target_path_str: str) -> dict:
    # ...
    pass


def parse_pylint_report(
    report: str, issues_to_ignore: set[str]
) -> dict[str, list[dict]]:
    # ...
    pass


def run_internal_quick_fixes(
    issues_by_file: dict[str, list[dict]]
) -> tuple[int, dict[str, list[dict]]]:
    # ...
    pass


def update_project_status(
    linting_results: dict,
    test_results: dict,
    skipped_file_paths: list[str],
    unresolvable_issues: dict[str, list[dict]],
) -> Optional[Path]:
    # ...
    pass


def pre_flight_check(
    issues_by_file: dict[str, list[dict]]
) -> tuple[dict[str, list[dict]], list[str]]:
    # ...
    pass


def run_batch_refactoring_with_ai(
    issues_by_file: dict[str, list[dict]], mission: "Mission", agents: dict
) -> dict:
    # ...
    pass


def run_full_refactoring_cycle(target_path: str):
    # ...
    pass


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Run the AI Debugger on a specific target."
    )
    parser.add_argument(
        "target",
        nargs="?",
        default="src",
        help="The target directory or file to analyze (e.g., 'src' or 'experiments/my_feature.py'). Defaults to 'src'.",
    )
    args = parser.parse_args()
    run_full_refactoring_cycle(args.target)
