"""
Project Inventory Scanner – Phase 1 (Audit)

Scans the project for all LLM entry points and produces a structured
inventory with: provider, model, task_type, selection_rule, cost_source.

Gaps (missing fields) are marked explicitly as None / "UNKNOWN" so they
are visible in downstream reports rather than silently dropped.
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass, field, asdict
from pathlib import Path
from typing import Any, Dict, List, Optional

# ---------------------------------------------------------------------------
# Data model for a single LLM entry point
# ---------------------------------------------------------------------------

@dataclass
class LLMEntryPoint:
    """Represents one discovered LLM usage point in the codebase."""

    source_file: str          # Relative path from project root
    component: str            # Logical component name (agent, class, function)
    provider: Optional[str]   # e.g. "groq", "freellmapi", "openrouter"
    model: Optional[str]      # Model identifier as used in code/config
    task_type: Optional[str]  # e.g. "code_generation", "reasoning"
    selection_rule: str       # How the model is chosen: "static_mapping", "complexity_heuristic", "env_var", "fallback", "hardcoded"
    cost_source: str          # Where cost info lives: "cost_tracking_service", "none", "external_config"
    fallback_models: List[str] = field(default_factory=list)
    notes: str = ""           # Free-text for gaps, anomalies, redundancies


@dataclass
class ProjectInventoryReport:
    """Aggregated audit result for the whole project."""

    scanned_at: str
    project_root: str
    entry_points: List[LLMEntryPoint]
    redundancies: List[str]   # Descriptions of duplicated routing logic
    gaps: List[str]           # Missing metadata / uncovered paths
    summary: Dict[str, Any]   # High-level statistics


# ---------------------------------------------------------------------------
# Scanner implementation
# ---------------------------------------------------------------------------

_PROVIDER_PATTERNS: List[tuple[str, str]] = [
    (r"LLMProvider\.GROQ\b", "groq"),
    (r"LLMProvider\.SIMPLE_GROQ\b", "groq"),
    (r"LLMProvider\.FREE_LLM_API\b", "freellmapi"),
    (r"openrouter", "openrouter"),
    (r"groq\.Groq\b", "groq"),
    (r"GroqAPIClient", "groq"),
    (r"from groq import", "groq"),
    (r"pollinations", "pollinations"),
]

_MODEL_INLINE_PATTERN = re.compile(
    r"""(?:model\s*=\s*["']([^"']+)["']|"primary_model"\s*:\s*"([^"]+)")"""
)

_AGENT_NAME_FROM_ARGPARSE = re.compile(r'agent_type\s*=\s*["\']([^"\']+)["\']')


class ProjectInventoryScanner:
    """
    Walks the project tree and extracts every LLM usage entry point.

    Strategy
    --------
    1. Parse ``config/agent_model_mapping.json`` – static agent→model registry.
    2. Parse ``src/ai/task_complexity_classifier.py`` – complexity heuristic.
    3. Parse ``src/ai/unified_llm_client.py`` – provider fallback chain + env vars.
    4. Parse ``src/ai/cost_tracking_service.py`` – model cost config.
    5. Walk remaining *.py files for inline model references not captured above.
    """

    def __init__(self, project_root: Path):
        self.project_root = project_root.resolve()
        self.entry_points: List[LLMEntryPoint] = []
        self.redundancy_notes: List[str] = []
        self.gap_notes: List[str] = []

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def scan(self) -> ProjectInventoryReport:
        """Run full scan and return structured report."""
        from datetime import datetime

        self._scan_agent_model_mapping()
        self._scan_task_complexity_classifier()
        self._scan_unified_llm_client()
        self._scan_cost_tracking_service()
        self._scan_minimal_model_test()
        self._scan_remaining_python_files()
        self._detect_redundancies()
        self._detect_gaps()

        summary = self._build_summary()

        return ProjectInventoryReport(
            scanned_at=datetime.now().isoformat(),
            project_root=str(self.project_root),
            entry_points=self.entry_points,
            redundancies=self.redundancy_notes,
            gaps=self.gap_notes,
            summary=summary,
        )

    # ------------------------------------------------------------------
    # Individual source scanners
    # ------------------------------------------------------------------

    def _scan_agent_model_mapping(self):
        """Parse config/agent_model_mapping.json."""
        mapping_file = self.project_root / "config" / "agent_model_mapping.json"
        if not mapping_file.exists():
            self.gap_notes.append("config/agent_model_mapping.json not found")
            return

        with open(mapping_file) as f:
            data = json.load(f)

        rel_path = str(mapping_file.relative_to(self.project_root))

        # Agent-level mappings
        for agent, cfg in data.get("agent_model_mapping", {}).items():
            provider = cfg.get("provider", self._infer_provider(cfg.get("primary_model", "")))
            self.entry_points.append(LLMEntryPoint(
                source_file=rel_path,
                component=agent,
                provider=provider or "UNKNOWN",
                model=cfg.get("primary_model"),
                task_type=", ".join(cfg.get("task_types", [])) or None,
                selection_rule="static_mapping",
                cost_source="cost_tracking_service",
                fallback_models=cfg.get("fallback_models", []),
                notes=cfg.get("description", ""),
            ))

        # Complexity-level mappings
        for complexity, cfg in data.get("task_complexity_mapping", {}).items():
            models = cfg.get("models", [])
            if not models:
                continue
            self.entry_points.append(LLMEntryPoint(
                source_file=rel_path,
                component=f"task_complexity_mapping.{complexity}",
                provider=self._infer_provider(models[0]) if models else "UNKNOWN",
                model=models[0] if models else None,
                task_type=complexity,
                selection_rule="complexity_heuristic",
                cost_source="cost_tracking_service",
                fallback_models=models[1:],
                notes=cfg.get("description", ""),
            ))

    def _scan_task_complexity_classifier(self):
        """Parse src/ai/task_complexity_classifier.py for hardcoded model mapping."""
        target = self.project_root / "src" / "ai" / "task_complexity_classifier.py"
        if not target.exists():
            self.gap_notes.append("src/ai/task_complexity_classifier.py not found")
            return

        source = target.read_text()
        rel_path = str(target.relative_to(self.project_root))

        # Extract the inline model_mapping dict
        model_map_match = re.search(
            r"model_mapping\s*=\s*\{([^}]+)\}", source, re.DOTALL
        )
        if model_map_match:
            block = model_map_match.group(1)
            for complexity, model in re.findall(r'TaskComplexity\.(\w+):\s*"([^"]+)"', block):
                self.entry_points.append(LLMEntryPoint(
                    source_file=rel_path,
                    component=f"TaskComplexityClassifier._get_model_suggestion.{complexity}",
                    provider=self._infer_provider(model),
                    model=model,
                    task_type=complexity.lower(),
                    selection_rule="complexity_heuristic",
                    cost_source="none",
                    notes="Inline hardcoded model map in _get_model_suggestion()",
                ))
        else:
            self.gap_notes.append(
                "Could not extract model_mapping from task_complexity_classifier.py"
            )

    def _scan_unified_llm_client(self):
        """Parse src/ai/unified_llm_client.py for provider chain and env vars."""
        target = self.project_root / "src" / "ai" / "unified_llm_client.py"
        if not target.exists():
            self.gap_notes.append("src/ai/unified_llm_client.py not found")
            return

        source = target.read_text()
        rel_path = str(target.relative_to(self.project_root))

        # Providers detected in fallback chain
        providers_found: List[str] = []
        for pattern, provider_name in _PROVIDER_PATTERNS:
            if re.search(pattern, source):
                providers_found.append(provider_name)

        providers_found = list(dict.fromkeys(providers_found))  # deduplicate, preserve order

        # Default model
        default_model_match = re.search(r"self\.model\s*=\s*model\s*or\s*['\"]([^'\"]+)['\"]", source)
        default_model = default_model_match.group(1) if default_model_match else "UNKNOWN"

        self.entry_points.append(LLMEntryPoint(
            source_file=rel_path,
            component="UnifiedLLMClient",
            provider=", ".join(providers_found) if providers_found else "UNKNOWN",
            model=default_model,
            task_type="generic",
            selection_rule="fallback_chain + agent_mapping + env_var(PREFER_FREE_LLMAPI)",
            cost_source="cost_tracking_service",
            fallback_models=[],
            notes=(
                "Multi-provider fallback chain: PREFER_FREE_LLMAPI env → SIMPLE_GROQ → "
                "GROQ → FREE_LLM_API → SIMULATION. Agent-specific model overrides via "
                "agent_model_mapping.json when agent_type is provided."
            ),
        ))

        # Env-var driven model selection
        if "FREE_LLM_API_URL" in source or "FREE_LLM_API_KEY" in source:
            self.entry_points.append(LLMEntryPoint(
                source_file=rel_path,
                component="UnifiedLLMClient._initialize_providers (FreeLLMAPI branch)",
                provider="freellmapi",
                model="env-defined (FREE_LLM_API_URL)",
                task_type="generic",
                selection_rule="env_var",
                cost_source="none",
                notes="Model/URL injected via FREE_LLM_API_URL + FREE_LLM_API_KEY env vars",
            ))

    def _scan_cost_tracking_service(self):
        """Parse src/ai/cost_tracking_service.py for model→cost config."""
        target = self.project_root / "src" / "ai" / "cost_tracking_service.py"
        if not target.exists():
            self.gap_notes.append("src/ai/cost_tracking_service.py not found")
            return

        source = target.read_text()
        rel_path = str(target.relative_to(self.project_root))

        # Extract ModelCostConfig entries from _get_default_costs
        for model, provider in re.findall(
            r'"([^"]+)":\s*ModelCostConfig\([^,]+,\s*[\d.]+,\s*[\d.]+,\s*"([^"]+)"\)',
            source,
        ):
            self.entry_points.append(LLMEntryPoint(
                source_file=rel_path,
                component="CostTrackingService._get_default_costs",
                provider=provider,
                model=model,
                task_type=None,
                selection_rule="cost_config_only",
                cost_source="cost_tracking_service",
                notes="Static cost entry; not a routing point, records $0 free-tier models",
            ))

    def _scan_minimal_model_test(self):
        """Parse tests/minimal_model_test.py for baseline model definitions."""
        target = self.project_root / "tests" / "minimal_model_test.py"
        if not target.exists():
            self.gap_notes.append("tests/minimal_model_test.py not found")
            return

        source = target.read_text()
        rel_path = str(target.relative_to(self.project_root))

        # Extract self.models dict entries
        for model, model_type, provider in re.findall(
            r'"([^"]+)":\s*\{[^}]*"type":\s*"([^"]+)",[^}]*"provider":\s*"([^"]+)"',
            source,
        ):
            self.entry_points.append(LLMEntryPoint(
                source_file=rel_path,
                component="MinimalModelTest.models",
                provider=provider,
                model=model,
                task_type=model_type,
                selection_rule="test_fixture",
                cost_source="none",
                notes="Baseline test model – seed for benchmark suites in Phase 2/3",
            ))

    def _scan_remaining_python_files(self):
        """Walk *.py files for any remaining inline model references."""
        already_scanned = {
            "src/ai/task_complexity_classifier.py",
            "src/ai/unified_llm_client.py",
            "src/ai/cost_tracking_service.py",
            "tests/minimal_model_test.py",
        }

        for py_file in self.project_root.rglob("*.py"):
            # Skip venv / cache / framework itself
            rel = str(py_file.relative_to(self.project_root))
            if any(skip in rel for skip in [".venv", "__pycache__", "evaluation_framework"]):
                continue
            if rel in already_scanned:
                continue

            try:
                source = py_file.read_text(errors="replace")
            except Exception:
                continue

            # Look for UnifiedLLMClient or GroqAPIClient instantiation with model=
            for match in re.finditer(
                r'(?:UnifiedLLMClient|get_llm_client)\s*\([^)]*model\s*=\s*["\']([^"\']+)["\']',
                source,
            ):
                model = match.group(1)
                self.entry_points.append(LLMEntryPoint(
                    source_file=rel,
                    component="inline_llm_call",
                    provider=self._infer_provider(model),
                    model=model,
                    task_type=None,
                    selection_rule="hardcoded",
                    cost_source="cost_tracking_service",
                    notes=f"Inline hardcoded model in {rel}",
                ))

    # ------------------------------------------------------------------
    # Post-scan analysis
    # ------------------------------------------------------------------

    def _detect_redundancies(self):
        """Identify duplicated routing/model-selection logic."""
        # Same model appears in both agent_model_mapping AND complexity_classifier
        mapping_models: Dict[str, str] = {}
        classifier_models: Dict[str, str] = {}

        for ep in self.entry_points:
            if ep.source_file == "config/agent_model_mapping.json":
                if ep.model:
                    mapping_models[ep.model] = ep.component
            elif "task_complexity_classifier" in ep.source_file:
                if ep.model:
                    classifier_models[ep.model] = ep.component

        overlap = set(mapping_models) & set(classifier_models)
        if overlap:
            self.redundancy_notes.append(
                f"Models defined in both agent_model_mapping.json AND "
                f"task_complexity_classifier.py (inline): {sorted(overlap)}. "
                f"Consider consolidating into model_registry.yaml (Phase 2)."
            )

        # agent_model_mapping.json and complexity_classifier both implement
        # complexity-based routing independently
        complexity_components = [
            ep for ep in self.entry_points
            if ep.selection_rule == "complexity_heuristic"
        ]
        sources = {ep.source_file for ep in complexity_components}
        if len(sources) > 1:
            self.redundancy_notes.append(
                f"Complexity-based model selection is duplicated in {sorted(sources)}. "
                f"Both files implement independent complexity→model mappings."
            )

        # provider freellmapi described as "groq" in model_catalog
        self.redundancy_notes.append(
            "In config/agent_model_mapping.json the model_catalog lists freellmapi models "
            "under 'freellmapi_models' but labels their provider as 'groq'. "
            "Provider taxonomy is inconsistent across files."
        )

    def _detect_gaps(self):
        """Mark missing metadata explicitly."""
        unknown_providers = [
            ep for ep in self.entry_points if not ep.provider or ep.provider == "UNKNOWN"
        ]
        if unknown_providers:
            self.gap_notes.append(
                f"{len(unknown_providers)} entry point(s) have no resolved provider: "
                + ", ".join(ep.component for ep in unknown_providers[:5])
                + ("..." if len(unknown_providers) > 5 else "")
            )

        no_task_type = [
            ep for ep in self.entry_points
            if not ep.task_type and ep.selection_rule != "cost_config_only"
        ]
        if no_task_type:
            self.gap_notes.append(
                f"{len(no_task_type)} entry point(s) have no task_type: "
                + ", ".join(ep.component for ep in no_task_type[:5])
                + ("..." if len(no_task_type) > 5 else "")
            )

        no_cost = [
            ep for ep in self.entry_points
            if ep.cost_source == "none"
        ]
        if no_cost:
            self.gap_notes.append(
                f"{len(no_cost)} entry point(s) have no cost tracking: "
                + ", ".join(ep.component for ep in no_cost[:5])
                + ("..." if len(no_cost) > 5 else "")
            )

        # Check that all fallback models are also registered somewhere
        known_models = {ep.model for ep in self.entry_points if ep.model}
        all_fallbacks = {m for ep in self.entry_points for m in ep.fallback_models}
        unregistered_fallbacks = all_fallbacks - known_models
        if unregistered_fallbacks:
            self.gap_notes.append(
                f"Fallback models referenced but not individually registered "
                f"in the inventory: {sorted(unregistered_fallbacks)}"
            )

    def _build_summary(self) -> Dict[str, Any]:
        by_provider: Dict[str, int] = {}
        by_rule: Dict[str, int] = {}
        by_task: Dict[str, int] = {}

        for ep in self.entry_points:
            provider_key = ep.provider or "UNKNOWN"
            by_provider[provider_key] = by_provider.get(provider_key, 0) + 1

            by_rule[ep.selection_rule] = by_rule.get(ep.selection_rule, 0) + 1

            task_key = ep.task_type or "UNKNOWN"
            by_task[task_key] = by_task.get(task_key, 0) + 1

        return {
            "total_entry_points": len(self.entry_points),
            "total_redundancies": len(self.redundancy_notes),
            "total_gaps": len(self.gap_notes),
            "by_provider": by_provider,
            "by_selection_rule": by_rule,
            "by_task_type": by_task,
        }

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------

    @staticmethod
    def _infer_provider(model: str) -> Optional[str]:
        model_lower = (model or "").lower()
        if "groq" in model_lower or model_lower.startswith("llama") or model_lower.startswith("nemotron"):
            return "groq"
        if "openrouter" in model_lower or model_lower.startswith("nex-"):
            return "openrouter"
        if "freellmapi" in model_lower or model_lower in {"qwen3-coder", "poolside-laguna-m1"}:
            return "freellmapi"
        if "deepseek" in model_lower:
            return "freellmapi"
        if "gpt-oss" in model_lower or "pollinations" in model_lower:
            return "pollinations"
        if "openai" in model_lower or "gpt-4" in model_lower:
            return "openai"
        if "qwen" in model_lower or "glm" in model_lower or "liquid" in model_lower:
            return "freellmapi"
        return None


# ---------------------------------------------------------------------------
# Convenience function
# ---------------------------------------------------------------------------

def scan_project(project_root: Optional[Path] = None) -> ProjectInventoryReport:
    """
    Scan the project and return a structured inventory report.

    Args:
        project_root: Path to the project root. Defaults to three levels up
                      from this file (PythonProject10/).
    """
    if project_root is None:
        project_root = Path(__file__).resolve().parent.parent.parent
    scanner = ProjectInventoryScanner(project_root)
    return scanner.scan()


def report_to_dict(report: ProjectInventoryReport) -> Dict[str, Any]:
    """Serialize a ProjectInventoryReport to a plain dict."""
    return {
        "scanned_at": report.scanned_at,
        "project_root": report.project_root,
        "summary": report.summary,
        "redundancies": report.redundancies,
        "gaps": report.gaps,
        "entry_points": [asdict(ep) for ep in report.entry_points],
    }
