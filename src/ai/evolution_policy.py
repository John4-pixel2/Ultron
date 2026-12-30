"""Project-oriented promotion policy for evolutionary learning."""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, List, Optional


@dataclass(frozen=True)
class EvolutionGate:
    """Evidence requirements for one evolution stage."""

    min_trials: int
    success_rate: float


@dataclass(frozen=True)
class PromotionDecision:
    """A project evolution decision based on persisted evidence."""

    level: str
    promote: bool
    reason: str
    trial_count: int
    success_count: int
    success_rate: float
    critical_failures: int


class EvolutionPolicy:
    """Load and evaluate the project's quick/intermediate/slow gates."""

    DEFAULT_CONFIG = {
        "quick": {"min_trials": 1, "success_rate": 1.0},
        "intermediate": {"min_trials": 3, "success_rate": 0.8},
        "slow": {"min_trials": 10, "success_rate": 0.9},
        "allow_slow_promotion": False,
    }

    def __init__(
        self,
        project_root: Path,
        config_path: Optional[Path] = None,
    ):
        self.project_root = Path(project_root).resolve()
        self.config_path = Path(
            config_path or self.project_root / "data" / "evolution_policy.json"
        )
        self.config = self._load_config()

    def _load_config(self) -> Dict[str, Any]:
        if not self.config_path.exists():
            return dict(self.DEFAULT_CONFIG)
        try:
            loaded = json.loads(self.config_path.read_text(encoding="utf-8"))
            config = dict(self.DEFAULT_CONFIG)
            for level in ("quick", "intermediate", "slow"):
                config[level] = {
                    **config[level],
                    **loaded.get(level, {}),
                }
            config["allow_slow_promotion"] = bool(
                loaded.get(
                    "allow_slow_promotion",
                    config["allow_slow_promotion"],
                )
            )
            return config
        except (OSError, json.JSONDecodeError):
            return dict(self.DEFAULT_CONFIG)

    def evaluate(self, trials: List[Any]) -> PromotionDecision:
        """Return the highest evidence-backed promotion stage."""
        relevant = [trial for trial in trials if getattr(trial, "agent_id", "")]
        trial_count = len(relevant)
        success_count = sum(1 for trial in relevant if trial.success)
        success_rate = success_count / trial_count if trial_count else 0.0
        critical_failures = sum(
            1
            for trial in relevant
            if not trial.success
            and (
                "critical" in " ".join(trial.errors).lower()
                or "critical" in " ".join(trial.warnings).lower()
            )
        )

        if critical_failures:
            return PromotionDecision(
                "blocked",
                False,
                "Critical failure evidence blocks promotion.",
                trial_count,
                success_count,
                success_rate,
                critical_failures,
            )

        slow = self._gate("slow")
        if (
            self.config["allow_slow_promotion"]
            and trial_count >= slow.min_trials
            and success_rate >= slow.success_rate
        ):
            return PromotionDecision(
                "slow",
                True,
                "Slow evolution gate reached.",
                trial_count,
                success_count,
                success_rate,
                critical_failures,
            )

        intermediate = self._gate("intermediate")
        if (
            trial_count >= intermediate.min_trials
            and success_rate >= intermediate.success_rate
        ):
            return PromotionDecision(
                "intermediate",
                True,
                "Intermediate evolution gate reached.",
                trial_count,
                success_count,
                success_rate,
                critical_failures,
            )

        quick = self._gate("quick")
        if (
            trial_count >= quick.min_trials
            and success_rate >= quick.success_rate
        ):
            return PromotionDecision(
                "quick",
                True,
                "Quick evolution gate reached.",
                trial_count,
                success_count,
                success_rate,
                critical_failures,
            )

        return PromotionDecision(
            "candidate",
            False,
            "More evidence is required before promotion.",
            trial_count,
            success_count,
            success_rate,
            critical_failures,
        )

    def _gate(self, level: str) -> EvolutionGate:
        gate = self.config[level]
        return EvolutionGate(
            min_trials=max(1, int(gate["min_trials"])),
            success_rate=max(0.0, min(1.0, float(gate["success_rate"]))),
        )
