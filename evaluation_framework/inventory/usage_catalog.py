"""
Usage Catalog – Phase 1 (Audit)

Canonical schema for every model usage record in the evaluation framework.
All adapters and scanners write to UsageCatalogEntry; downstream report
builders consume this schema exclusively.

Design goal: one place to extend the schema; all sources feed into it.
"""

from __future__ import annotations

from dataclasses import dataclass, field, asdict
from typing import Any, Dict, List, Optional


# ---------------------------------------------------------------------------
# Controlled vocabularies
# ---------------------------------------------------------------------------

VALID_PROVIDERS = frozenset(
    ["groq", "freellmapi", "openrouter", "pollinations", "openai", "simulation", "UNKNOWN"]
)

VALID_SELECTION_RULES = frozenset(
    [
        "static_mapping",       # Model hardcoded in config per agent
        "complexity_heuristic", # Chosen by TaskComplexityClassifier
        "fallback_chain",       # UnifiedLLMClient automatic fallback
        "env_var",              # Determined at runtime from environment variable
        "hardcoded",            # Inline literal in source code
        "test_fixture",         # Only used inside test suites
        "cost_config_only",     # Present in cost DB but not a routing point
    ]
)

VALID_COST_SOURCES = frozenset(
    ["cost_tracking_service", "external_config", "none"]
)

# Core task type taxonomy (Phase 1 scope; extended in Phase 2 benchmark catalog)
TASK_TYPE_TAXONOMY = frozenset(
    [
        "code_generation", "debugging", "implementation", "fixing",
        "reasoning", "analysis", "strategy", "planning",
        "validation", "quality_check", "testing", "audit",
        "classification", "triage", "routing", "categorization",
        "summarization", "retrieval", "context", "search",
        "orchestration", "decision_making", "coordination",
        "monitoring", "health_check", "alerting",
        "learning", "pattern_recognition", "education",
        "architecture", "design", "concept_understanding",
        "ui_development", "frontend",
        "generic", "simulation",
        "simple", "medium", "complex", "critical",  # complexity levels as task_type
    ]
)


# ---------------------------------------------------------------------------
# Canonical usage catalog entry
# ---------------------------------------------------------------------------

@dataclass
class UsageCatalogEntry:
    """
    Canonical record for one model usage point discovered during audit.

    All fields from LLMEntryPoint are normalised here.
    Additional evaluation-framework metadata (status, phase) is added.
    """

    # Origin
    source_file: str
    component: str

    # Model selection
    provider: str                       # Normalised; "UNKNOWN" if unresolvable
    model: str                          # "UNKNOWN" if not determinable statically
    task_type: str                      # "UNKNOWN" if not tagged
    selection_rule: str                 # From VALID_SELECTION_RULES
    cost_source: str                    # From VALID_COST_SOURCES
    fallback_models: List[str] = field(default_factory=list)

    # Evaluation framework metadata
    registry_status: str = "unregistered"   # "registered" once in model_registry.yaml
    benchmark_coverage: str = "none"        # "none" | "partial" | "full"
    phase_target: str = "phase-1-audit"     # Phase where this entry was introduced

    # Validation flags (set by validate())
    has_provider: bool = False
    has_model: bool = False
    has_task_type: bool = False
    has_cost_tracking: bool = False
    is_redundant: bool = False

    notes: str = ""

    def validate(self) -> "UsageCatalogEntry":
        """Populate validation flags and normalise controlled-vocabulary fields."""
        self.has_provider = bool(self.provider) and self.provider != "UNKNOWN"
        self.has_model = bool(self.model) and self.model != "UNKNOWN"
        self.has_task_type = bool(self.task_type) and self.task_type != "UNKNOWN"
        self.has_cost_tracking = self.cost_source == "cost_tracking_service"

        # Normalise provider
        if self.provider not in VALID_PROVIDERS:
            self.notes += f" [provider '{self.provider}' not in taxonomy]"

        # Normalise selection_rule
        if self.selection_rule not in VALID_SELECTION_RULES:
            self.notes += f" [selection_rule '{self.selection_rule}' not in taxonomy]"

        # Normalise cost_source
        if self.cost_source not in VALID_COST_SOURCES:
            self.notes += f" [cost_source '{self.cost_source}' not in taxonomy]"

        return self

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_entry_point(cls, ep: Any) -> "UsageCatalogEntry":
        """
        Build a UsageCatalogEntry from a LLMEntryPoint dataclass instance.
        Handles None / missing values gracefully.
        """
        entry = cls(
            source_file=ep.source_file,
            component=ep.component,
            provider=ep.provider or "UNKNOWN",
            model=ep.model or "UNKNOWN",
            task_type=ep.task_type or "UNKNOWN",
            selection_rule=ep.selection_rule,
            cost_source=ep.cost_source,
            fallback_models=ep.fallback_models or [],
            notes=ep.notes or "",
        )
        return entry.validate()


# ---------------------------------------------------------------------------
# Catalog container
# ---------------------------------------------------------------------------

@dataclass
class UsageCatalog:
    """In-memory collection of all validated usage entries for the project."""

    entries: List[UsageCatalogEntry] = field(default_factory=list)

    def add(self, entry: UsageCatalogEntry) -> None:
        self.entries.append(entry)

    def add_from_entry_point(self, ep: Any) -> None:
        self.add(UsageCatalogEntry.from_entry_point(ep))

    @classmethod
    def from_inventory_report(cls, report: Any) -> "UsageCatalog":
        """Build a UsageCatalog from a ProjectInventoryReport."""
        catalog = cls()
        for ep in report.entry_points:
            catalog.add_from_entry_point(ep)
        return catalog

    # ------------------------------------------------------------------
    # Queries
    # ------------------------------------------------------------------

    def by_provider(self, provider: str) -> List[UsageCatalogEntry]:
        return [e for e in self.entries if e.provider == provider]

    def by_task_type(self, task_type: str) -> List[UsageCatalogEntry]:
        return [e for e in self.entries if task_type in (e.task_type or "")]

    def by_selection_rule(self, rule: str) -> List[UsageCatalogEntry]:
        return [e for e in self.entries if e.selection_rule == rule]

    def with_gaps(self) -> List[UsageCatalogEntry]:
        """Return entries that are missing at least one required field."""
        return [
            e for e in self.entries
            if not e.has_provider or not e.has_model or not e.has_task_type
        ]

    def without_cost_tracking(self) -> List[UsageCatalogEntry]:
        return [e for e in self.entries if not e.has_cost_tracking]

    def unique_models(self) -> List[str]:
        return sorted({e.model for e in self.entries if e.has_model})

    def unique_providers(self) -> List[str]:
        return sorted({e.provider for e in self.entries if e.has_provider})

    def statistics(self) -> Dict[str, Any]:
        total = len(self.entries)
        complete = sum(
            1 for e in self.entries
            if e.has_provider and e.has_model and e.has_task_type
        )
        return {
            "total_entries": total,
            "complete_entries": complete,
            "coverage_pct": round(complete / total * 100, 1) if total else 0.0,
            "unique_models": len(self.unique_models()),
            "unique_providers": len(self.unique_providers()),
            "entries_without_cost_tracking": len(self.without_cost_tracking()),
            "entries_with_gaps": len(self.with_gaps()),
        }

    def to_records(self) -> List[Dict[str, Any]]:
        return [e.to_dict() for e in self.entries]
