"""
Log-Sammler für AI-Analyse

Dieses Skript sammelt relevante Logs und Aktivitätsdaten und bereitet sie
für die Analyse durch eine KI vor.

Verwendung:
    python ai_log_collector.py [--days DAYS] [--modules MODULE1 MODULE2 ...] [--output OUTPUT_FILE]
"""

import argparse
import datetime
import glob
import os
import re
from collections import defaultdict
from typing import Dict, List, Optional, Tuple

from app_utils.ai_logging import setup_logging

script_logger = setup_logging("ai_log_collector_script")

# --- Refactored Helper Functions for collect_logs ---


def _find_log_files() -> List[str]:
    """Finds all potential log files in the project."""
    log_dir = "logs"
    patterns = [
        os.path.join(log_dir, "*.log"),
        os.path.join(log_dir, "**", "*.log"),
        os.path.join("src", log_dir, "*.log"),
        os.path.join("src", log_dir, "**", "*.log"),
    ]
    found_files = set()
    for pattern in patterns:
        for log_file in glob.glob(pattern, recursive=True):
            if os.path.isfile(log_file):
                found_files.add(log_file)
    return list(found_files)


def _parse_log_filename(log_file_path: str) -> Tuple[str, Optional[str]]:
    """Parses a log filename to extract module name and date."""
    file_name = os.path.basename(log_file_path)
    match = re.match("([a-zA-Z0-9._-]+?)(?:__|_)(\\d{8})(?:_?\\d{6})?\\.log", file_name)
    if match:
        return match.group(1), match.group(2)

    # Fallback for filenames without date
    module_name = file_name.replace(".log", "")
    return module_name, None


def _is_log_file_relevant(
    log_file_path: str, cutoff_date: datetime.datetime, modules: Optional[List[str]]
) -> bool:
    """Checks if a log file is within the date range and matches the specified modules."""
    module_name, date_str = _parse_log_filename(log_file_path)

    # Date check
    file_date = None
    if date_str:
        try:
            file_date = datetime.datetime.strptime(date_str, "%Y%m%d")
        except ValueError:
            pass  # Fallback to modification time

    if not file_date:
        try:
            file_mod_time = datetime.datetime.fromtimestamp(
                os.path.getmtime(log_file_path)
            )
            if file_mod_time < cutoff_date:
                return False
        except Exception:
            return False  # Cannot determine date
    elif file_date < cutoff_date:
        return False

    # Module check
    if modules:
        is_relevant = any(
            mod in module_name or module_name.endswith(mod.replace(".py", ""))
            for mod in modules
        )
        if not is_relevant:
            return False

    return True


def collect_logs(days=7, modules=None):
    """
    Sammelt Logs der letzten X Tage für bestimmte Module.
    """
    cutoff_date = datetime.datetime.now() - datetime.timedelta(days=days)
    collected_logs = defaultdict(list)
    log_files = _find_log_files()

    for log_file_path in log_files:
        if not _is_log_file_relevant(log_file_path, cutoff_date, modules):
            continue

        module_name, date_str = _parse_log_filename(log_file_path)
        if not date_str:
            date_str = datetime.datetime.fromtimestamp(
                os.path.getmtime(log_file_path)
            ).strftime("%Y%m%d")

        try:
            with open(log_file_path, "r", encoding="utf-8", errors="replace") as f:
                log_content = f.read()
                collected_logs[module_name].append(
                    {
                        "date": date_str,
                        "content": log_content,
                        "source_file": log_file_path,
                    }
                )
                script_logger.debug(
                    f"Log erfolgreich hinzugefügt für Modul '{module_name}' vom {date_str}"
                )
        except Exception as e:
            script_logger.error(
                f"Fehler beim Lesen der Log-Datei '{log_file_path}': {e}"
            )

    return collected_logs


# --- Other functions remain the same ---


def collect_experiment_results():
    # ... (implementation unchanged)
    pass


def collect_source_code():
    # ... (implementation unchanged)
    pass


def generate_ai_analysis_file(logs, experiment_results, output_file):
    # ... (implementation unchanged)
    pass


def main():
    # ... (implementation unchanged)
    pass


if __name__ == "__main__":
    main()
