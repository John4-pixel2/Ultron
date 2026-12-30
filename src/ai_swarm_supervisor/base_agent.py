"""
Base Agent Class for Code Healing Swarm

Provides the foundation for all specialized agents in the swarm.
"""

import logging
from abc import ABC, abstractmethod
from typing import Dict, Optional


class BaseAgent(ABC):
    """
    Base class for all code healing agents.

    Each specialized agent inherits from this class and implements
    the specific logic for handling their domain of issues.
    """

    def __init__(self, agent_id: str):
        self.agent_id = agent_id
        self.logger = logging.getLogger(f"agent.{agent_id}")
        self.metrics = {
            "issues_attempted": 0,
            "issues_fixed": 0,
            "average_confidence": 0.0,
            "strategies_used": {},
        }

    @abstractmethod
    async def fix_issue(self, issue, strategy: str = None) -> bool:
        """
        Fix a specific code issue.

        Args:
            issue: The code issue to fix
            strategy: Optional strategy to use for fixing

        Returns:
            True if fix was successful, False otherwise
        """
        pass

    async def calculate_confidence(self, issue, strategy: str) -> float:
        """
        Calculate confidence level for a potential fix.

        Args:
            issue: The issue to be fixed
            strategy: The strategy being used

        Returns:
            Confidence score between 0.0 and 1.0
        """
        base_confidence = 0.7
        if hasattr(issue, "complexity_score"):
            base_confidence *= 1.0 - issue.complexity_score * 0.3
        if hasattr(issue, "fix_attempts"):
            base_confidence *= 1.0 - issue.fix_attempts * 0.2
        return max(0.1, min(1.0, base_confidence))

    def update_metrics(self, success: bool, strategy: str, confidence: float):
        """Update agent performance metrics"""
        self.metrics["issues_attempted"] += 1
        if success:
            self.metrics["issues_fixed"] += 1
        if strategy not in self.metrics["strategies_used"]:
            self.metrics["strategies_used"][strategy] = 0
        self.metrics["strategies_used"][strategy] += 1
        total = self.metrics["issues_attempted"]
        current_avg = self.metrics["average_confidence"]
        self.metrics["average_confidence"] = (
            current_avg * (total - 1) + confidence
        ) / total

    def get_performance_summary(self) -> Dict:
        """Get summary of agent performance"""
        success_rate = self.metrics["issues_fixed"] / max(
            self.metrics["issues_attempted"], 1
        )
        return {
            "agent_id": self.agent_id,
            "success_rate": success_rate,
            "total_issues": self.metrics["issues_attempted"],
            "average_confidence": self.metrics["average_confidence"],
            "favorite_strategy": (
                max(self.metrics["strategies_used"].items(), key=lambda x: x[1])[0]
                if self.metrics["strategies_used"]
                else None
            ),
        }
