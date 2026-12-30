"""
Dataset Loader – Phase 2

Loads benchmark task suites from .jsonl files and returns
validated BenchmarkTask lists.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List, Optional

from evaluation_framework.metrics.schemas import BenchmarkTask, TaskType


# Default location of benchmark suites relative to this file
_DEFAULT_SUITES_DIR = Path(__file__).parent / "suites"


class DatasetLoadError(Exception):
    """Raised when a .jsonl file cannot be loaded or is malformed."""


def load_jsonl(
    file_path: Path,
    task_type_override: Optional[TaskType] = None,
    max_samples: Optional[int] = None,
    tags_filter: Optional[List[str]] = None,
    difficulty_filter: Optional[str] = None,
) -> List[BenchmarkTask]:
    """
    Load benchmark tasks from a .jsonl file.

    Each line must be a valid JSON object with at least:
      - task_id (str)
      - task_type (str matching TaskType enum values)
      - prompt (str)

    Optional fields are passed through to BenchmarkTask.from_dict().

    Args:
        file_path:          Path to the .jsonl file.
        task_type_override: If set, override the task_type in every record.
        max_samples:        Truncate to this many samples (None = all).
        tags_filter:        Only return tasks whose tags overlap this list.
        difficulty_filter:  Only return tasks matching this difficulty level.

    Returns:
        List of validated BenchmarkTask objects.

    Raises:
        DatasetLoadError: If the file does not exist, is unreadable, or
                          a line contains invalid JSON / missing required fields.
    """
    path = Path(file_path)
    if not path.exists():
        raise DatasetLoadError(f"Dataset file not found: {path}")

    tasks: List[BenchmarkTask] = []
    errors: List[str] = []

    with open(path, "r", encoding="utf-8") as fh:
        for line_no, raw_line in enumerate(fh, start=1):
            line = raw_line.strip()
            if not line or line.startswith("#"):
                continue  # skip blank lines and comments

            try:
                record: Dict[str, Any] = json.loads(line)
            except json.JSONDecodeError as exc:
                errors.append(f"Line {line_no}: invalid JSON – {exc}")
                continue

            # Apply task_type override
            if task_type_override is not None:
                record["task_type"] = task_type_override.value

            try:
                task = BenchmarkTask.from_dict(record)
            except (KeyError, ValueError) as exc:
                errors.append(f"Line {line_no}: schema error – {exc}")
                continue

            # Apply filters
            if tags_filter and not set(task.tags) & set(tags_filter):
                continue
            if difficulty_filter and task.difficulty != difficulty_filter:
                continue

            tasks.append(task)

    if errors:
        raise DatasetLoadError(
            f"Errors in '{path.name}' ({len(errors)} line(s) skipped):\n"
            + "\n".join(errors)
        )

    if max_samples is not None:
        tasks = tasks[:max_samples]

    return tasks


def load_suite(
    suite_name: str,
    suites_dir: Optional[Path] = None,
    **kwargs: Any,
) -> List[BenchmarkTask]:
    """
    Load a benchmark suite by name (without .jsonl extension).

    Args:
        suite_name:  Name of the suite file (e.g. "code_generation").
        suites_dir:  Directory containing .jsonl files; defaults to
                     evaluation_framework/benchmarks/suites/.
        **kwargs:    Forwarded to load_jsonl().

    Returns:
        List of BenchmarkTask objects.
    """
    suites_dir = suites_dir or _DEFAULT_SUITES_DIR
    file_path = suites_dir / f"{suite_name}.jsonl"
    return load_jsonl(file_path, **kwargs)


def validate_jsonl(file_path: Path) -> Dict[str, Any]:
    """
    Validate a .jsonl file without raising on individual line errors.

    Returns:
        A validation report dict with total_lines, valid_count,
        error_count, and error_details.
    """
    path = Path(file_path)
    if not path.exists():
        return {"file": str(path), "exists": False, "total_lines": 0, "valid_count": 0, "error_count": 0, "error_details": []}

    total = 0
    valid = 0
    errors: List[str] = []

    with open(path, "r", encoding="utf-8") as fh:
        for line_no, raw_line in enumerate(fh, start=1):
            line = raw_line.strip()
            if not line or line.startswith("#"):
                continue
            total += 1
            try:
                record = json.loads(line)
                BenchmarkTask.from_dict(record)
                valid += 1
            except (json.JSONDecodeError, KeyError, ValueError) as exc:
                errors.append(f"Line {line_no}: {exc}")

    return {
        "file": str(path),
        "exists": True,
        "total_lines": total,
        "valid_count": valid,
        "error_count": len(errors),
        "error_details": errors,
    }
