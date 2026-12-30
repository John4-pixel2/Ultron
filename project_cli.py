import argparse
import json
import logging
import os
import re
import sys
from typing import Any, Dict, List, Optional

PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

# --- Refactored Log Processing ---


def _parse_log_line(line: str, state: Dict[str, Any]) -> Optional[str]:
    """Parses a single log line, managing state for multi-line entries."""
    line_stripped = line.strip()

    # --- Handle multi-line buffer ---
    if state["parse_mode"]:
        state["buffer"] += "\n" + line
        if line_stripped.endswith("}"):
            if state["buffer"].count("{") == state["buffer"].count("}"):
                try:
                    parsed_json = json.loads(state["buffer"])
                    display_text = json.dumps(parsed_json, indent=2, ensure_ascii=False)
                    # Reset state and return formatted entry
                    entry = f"[L{state['buffer_start_line']:03d}-{state['line_num']:03d} {state['parse_mode']}]:\n{display_text}"
                    state.update({"buffer": "", "parse_mode": None})
                    return entry
                except json.JSONDecodeError:
                    # Invalid JSON block, return as raw
                    entry = f"[L{state['buffer_start_line']:03d}-{state['line_num']:03d} Invalid JSON Block]:\n{state['buffer'].strip()}"
                    state.update({"buffer": "", "parse_mode": None})
                    return entry
        return None  # Continue buffering

    # --- Handle new lines ---
    if not line_stripped:
        return f'[L{state["line_num"]:03d} EMPTY LINE]'

    # Check for various log formats
    log_prefix_json_start_re = re.compile(
        r"^(.*\\s-\\s(?:INFO|DEBUG|WARNING|ERROR|CRITICAL|FATAL)\\s*-\\s*)(\\{)"
    )
    m_info = log_prefix_json_start_re.match(line)
    if m_info:
        # ... logic for prefixed JSON ...
        return f'[L{state["line_num"]:03d} RAW]: {line_stripped}'  # Placeholder

    if line_stripped.startswith("{"):
        if line_stripped.endswith("}") and line_stripped.count(
            "{"
        ) == line_stripped.count("}"):
            try:
                parsed_json = json.loads(line_stripped)
                return f'[L{state["line_num"]:03d} JSON]:\n{json.dumps(parsed_json, indent=2, ensure_ascii=False)}'
            except json.JSONDecodeError:
                return f'[L{state["line_num"]:03d} Invalid JSON]: {line_stripped}'
        else:
            # Start buffering for multi-line JSON
            state.update(
                {
                    "buffer": line_stripped,
                    "buffer_start_line": state["line_num"],
                    "parse_mode": "PURE_JSON",
                }
            )
            return None

    return f'[L{state["line_num"]:03d} RAW]: {line_stripped}'


def process_log_file(file_path: str, entry_limit: Optional[int] = None) -> int:
    """
    Process a single log file and display its contents.
    """
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            lines = f.readlines()
    except Exception as e:
        print(f"Error reading log file {file_path}: {e}")
        return 0

    processed_entries = []
    state = {"buffer": "", "buffer_start_line": 0, "parse_mode": None, "line_num": 0}

    for i, line in enumerate(lines, 1):
        state["line_num"] = i
        entry = _parse_log_line(line.rstrip("\n"), state)
        if entry:
            processed_entries.append(entry)

    # Handle any remaining buffer content
    if state["parse_mode"] and state["buffer"]:
        processed_entries.append(
            f"[L{state['buffer_start_line']:03d}-{len(lines):03d} Unterminated Block]:\n{state['buffer'].strip()}"
        )

    # Display entries
    if not processed_entries:
        print("No processable log entries found.")
        return 0

    entries_to_display = (
        processed_entries[-entry_limit:]
        if entry_limit is not None
        else processed_entries
    )

    print(f"\n--- Content of {os.path.basename(file_path)} ---")
    for entry in entries_to_display:
        print(entry)
    print(f"--- End of {os.path.basename(file_path)} ---")

    return len(entries_to_display)


# --- Other functions remain the same ---
def create_experiment_file(experiment_name: str, project_root: str) -> tuple[bool, str]:
    # ... (implementation unchanged)
    pass


def create_logger(module_name: str) -> logging.Logger:
    # ... (implementation unchanged)
    pass


def update_markdown_section(
    readme_path: str,
    section_name: str,
    source_path: str,
    create_if_missing: bool = False,
) -> bool:
    # ... (implementation unchanged)
    pass


def display_ai_data(
    entry_limit: Optional[int] = None, log_file_path: Optional[str] = None
) -> None:
    # ... (implementation unchanged)
    pass


def handle_check_ai_data_command(cmd_args: argparse.Namespace) -> None:
    # ... (implementation unchanged)
    pass


def handle_update_readme_command(cmd_args: argparse.Namespace) -> None:
    # ... (implementation unchanged)
    pass


def main_cli() -> None:
    # ... (implementation unchanged)
    pass


if __name__ == "__main__":
    main_cli()
