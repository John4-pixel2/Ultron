"""
Task Suite Registry – Phase 2

Registry for benchmark suites defined in benchmark_catalog.yaml.
Provides lookup by suite name and task type, and bridges the YAML
definition to the dataset_loader.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, List, Optional

try:
    import yaml
    _YAML_AVAILABLE = True
except ImportError:
    _YAML_AVAILABLE = False

from evaluation_framework.benchmarks.dataset_loader import load_jsonl, DatasetLoadError
from evaluation_framework.metrics.schemas import BenchmarkTask, TaskType


# Default paths relative to this file
_FRAMEWORK_ROOT = Path(__file__).parent.parent
_DEFAULT_CATALOG = _FRAMEWORK_ROOT / "config" / "benchmark_catalog.yaml"
_DEFAULT_SUITES_DIR = Path(__file__).parent / "suites"

# Project root (one level above evaluation_framework)
_PROJECT_ROOT = _FRAMEWORK_ROOT.parent


# ──────────────────────────────────────────────────────────────
# SuiteEntry
# ──────────────────────────────────────────────────────────────

@dataclass
class SuiteEntry:
    """Parsed entry from benchmark_catalog.yaml."""
    suite_id: str
    name: str
    task_type: TaskType
    description: str
    priority: str
    dataset_file: str
    evaluation_criteria: List[Dict[str, Any]] = field(default_factory=list)
    candidate_models: List[str] = field(default_factory=list)
    target_agents: List[str] = field(default_factory=list)
    stop_criteria: Dict[str, Any] = field(default_factory=dict)
    status: str = "defined"

    @property
    def resolved_dataset_path(self) -> Path:
        """Resolve dataset_file relative to the project root."""
        p = Path(self.dataset_file)
        if p.is_absolute():
            return p
        # Try relative to project root first, then suites dir
        candidate = _PROJECT_ROOT / p
        if candidate.exists():
            return candidate
        return _DEFAULT_SUITES_DIR / p.name

    def to_dict(self) -> Dict[str, Any]:
        return {
            "suite_id": self.suite_id,
            "name": self.name,
            "task_type": self.task_type.value,
            "description": self.description,
            "priority": self.priority,
            "dataset_file": self.dataset_file,
            "evaluation_criteria": self.evaluation_criteria,
            "candidate_models": self.candidate_models,
            "status": self.status,
        }


# ──────────────────────────────────────────────────────────────
# TaskSuiteRegistry
# ──────────────────────────────────────────────────────────────

class TaskSuiteRegistry:
    """
    Central registry for benchmark suites.

    Loads from benchmark_catalog.yaml by default; also allows
    programmatic registration of additional suites.

    Usage:
        registry = TaskSuiteRegistry.from_catalog()
        suite = registry.get("code_generation")
        tasks = registry.load_tasks("code_generation", max_samples=10)
    """

    def __init__(self, entries: Optional[Dict[str, SuiteEntry]] = None):
        self._entries: Dict[str, SuiteEntry] = entries or {}

    # ------------------------------------------------------------------
    # Factories
    # ------------------------------------------------------------------

    @classmethod
    def from_catalog(
        cls,
        catalog_path: Optional[Path] = None,
    ) -> "TaskSuiteRegistry":
        """
        Build the registry from benchmark_catalog.yaml.

        Falls back to a minimal hardcoded registry if yaml is not available.
        """
        catalog_path = catalog_path or _DEFAULT_CATALOG

        if not _YAML_AVAILABLE:
            return cls._hardcoded_fallback()

        if not catalog_path.exists():
            return cls._hardcoded_fallback()

        with open(catalog_path, "r") as fh:
            catalog = yaml.safe_load(fh) or {}

        suites_raw = catalog.get("suites", {})
        entries: Dict[str, SuiteEntry] = {}

        for name, cfg in suites_raw.items():
            try:
                entry = SuiteEntry(
                    suite_id=cfg.get("id", f"bench-{name}-001"),
                    name=name,
                    task_type=TaskType(cfg["task_type"]),
                    description=cfg.get("description", ""),
                    priority=cfg.get("priority", "MEDIUM"),
                    dataset_file=cfg.get("dataset_file", f"benchmarks/suites/{name}.jsonl"),
                    evaluation_criteria=cfg.get("evaluation_criteria", []),
                    candidate_models=cfg.get("candidate_models", []),
                    target_agents=cfg.get("target_agents", []),
                    stop_criteria=cfg.get("stop_criteria", {}),
                    status=cfg.get("status", "defined"),
                )
                entries[name] = entry
            except (KeyError, ValueError) as exc:
                # Skip malformed entries; they should not block the registry
                continue

        return cls(entries)

    @classmethod
    def _hardcoded_fallback(cls) -> "TaskSuiteRegistry":
        """Minimal registry when catalog YAML is unavailable."""
        entries = {
            "code_generation": SuiteEntry(
                suite_id="bench-cg-001",
                name="code_generation",
                task_type=TaskType.CODE_GENERATION,
                description="Code generation benchmark suite.",
                priority="HIGH",
                dataset_file="benchmarks/suites/code_generation.jsonl",
            ),
            "analysis": SuiteEntry(
                suite_id="bench-an-001",
                name="analysis",
                task_type=TaskType.ANALYSIS,
                description="Analysis benchmark suite.",
                priority="HIGH",
                dataset_file="benchmarks/suites/analysis.jsonl",
            ),
        }
        return cls(entries)

    # ------------------------------------------------------------------
    # Lookup API
    # ------------------------------------------------------------------

    def get(self, name: str) -> Optional[SuiteEntry]:
        """Return the SuiteEntry for a given suite name, or None."""
        return self._entries.get(name)

    def list_names(self) -> List[str]:
        return list(self._entries.keys())

    def list_by_task_type(self, task_type: TaskType) -> List[SuiteEntry]:
        return [e for e in self._entries.values() if e.task_type == task_type]

    def list_by_priority(self, priority: str) -> List[SuiteEntry]:
        return [e for e in self._entries.values() if e.priority.upper() == priority.upper()]

    def register(self, name: str, entry: SuiteEntry) -> None:
        """Add or replace a suite entry programmatically."""
        self._entries[name] = entry

    # ------------------------------------------------------------------
    # Loading tasks
    # ------------------------------------------------------------------

    def load_tasks(
        self,
        suite_name: str,
        max_samples: Optional[int] = None,
        tags_filter: Optional[List[str]] = None,
        difficulty_filter: Optional[str] = None,
    ) -> List[BenchmarkTask]:
        """
        Load benchmark tasks for a named suite.

        Args:
            suite_name:       Suite name (must be registered).
            max_samples:      Truncate to this many samples.
            tags_filter:      Only tasks with these tags.
            difficulty_filter: Only tasks with this difficulty.

        Returns:
            List of BenchmarkTask objects.

        Raises:
            KeyError:          Suite name not found in registry.
            DatasetLoadError:  Dataset file missing or malformed.
        """
        entry = self._entries.get(suite_name)
        if entry is None:
            raise KeyError(
                f"Suite '{suite_name}' not found in registry. "
                f"Available: {self.list_names()}"
            )

        dataset_path = entry.resolved_dataset_path
        return load_jsonl(
            file_path=dataset_path,
            task_type_override=entry.task_type,
            max_samples=max_samples,
            tags_filter=tags_filter,
            difficulty_filter=difficulty_filter,
        )

    def is_loadable(self, suite_name: str) -> bool:
        """Return True if the suite's dataset file exists and is loadable."""
        entry = self._entries.get(suite_name)
        if entry is None:
            return False
        return entry.resolved_dataset_path.exists()

    def to_dict(self) -> Dict[str, Any]:
        return {name: entry.to_dict() for name, entry in self._entries.items()}
