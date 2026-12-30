"""
Fix Repository - Knowledge base for successful code fixes

Stores and retrieves successful fix strategies to improve
future healing attempts.
"""

import json
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional


class FixRepository:
    """
    Repository for storing and retrieving successful fix strategies.
    """

    def __init__(self, repo_path: Optional[Path] = None):
        if repo_path is None:
            repo_path = Path.home() / ".code_healing_repository.json"
        self.repo_path = repo_path
        self.repository = self._load_repository()

    def _load_repository(self) -> Dict:
        """Load repository from disk"""
        if self.repo_path.exists():
            try:
                with open(self.repo_path, "r") as f:
                    return json.load(f)
            except:
                return self._create_empty_repository()
        else:
            return self._create_empty_repository()

    def _create_empty_repository(self) -> Dict:
        """Create empty repository structure"""
        return {
            "version": "1.0",
            "created_at": datetime.now().isoformat(),
            "strategies": {},
            "patterns": {},
            "success_rates": {},
            "last_updated": datetime.now().isoformat(),
        }

    def _save_repository(self):
        """Save repository to disk"""
        self.repository["last_updated"] = datetime.now().isoformat()
        with open(self.repo_path, "w") as f:
            json.dump(self.repository, f, indent=2)

    async def store_pattern(self, pattern: str):
        """Store a learned pattern"""
        if "patterns" not in self.repository:
            self.repository["patterns"] = {}
        if pattern not in self.repository["patterns"]:
            self.repository["patterns"][pattern] = {
                "first_seen": datetime.now().isoformat(),
                "usage_count": 0,
                "success_count": 0,
            }
        self.repository["patterns"][pattern]["usage_count"] += 1
        self._save_repository()

    async def record_success(self, strategy: str, error_type: str):
        """Record a successful fix"""
        if "success_rates" not in self.repository:
            self.repository["success_rates"] = {}
        key = f"{strategy}:{error_type}"
        if key not in self.repository["success_rates"]:
            self.repository["success_rates"][key] = {
                "successes": 0,
                "attempts": 0,
                "first_success": datetime.now().isoformat(),
            }
        self.repository["success_rates"][key]["successes"] += 1
        self.repository["success_rates"][key]["attempts"] += 1
        self._save_repository()

    async def record_attempt(self, strategy: str, error_type: str):
        """Record a fix attempt"""
        if "success_rates" not in self.repository:
            self.repository["success_rates"] = {}
        key = f"{strategy}:{error_type}"
        if key not in self.repository["success_rates"]:
            self.repository["success_rates"][key] = {
                "successes": 0,
                "attempts": 0,
                "first_attempt": datetime.now().isoformat(),
            }
        self.repository["success_rates"][key]["attempts"] += 1
        self._save_repository()

    async def get_best_strategy(self, error_type: str, error_message: str) -> str:
        """
        Get the best strategy based on historical success rates.

        Returns:
            Recommended strategy
        """
        default_strategies = {
            "indentation": "normalize_spaces",
            "encoding": "fix_curly_quotes",
            "structural": "fix_missing_keywords",
            "docstring": "fix_docstrings",
            "syntax": "comprehensive_rewrite",
        }
        best_strategy = None
        best_success_rate = 0.0
        for key, stats in self.repository.get("success_rates", {}).items():
            strategy, strategy_error_type = key.split(":", 1)
            if strategy_error_type == error_type:
                success_rate = stats["successes"] / max(stats["attempts"], 1)
                if success_rate > best_success_rate:
                    best_success_rate = success_rate
                    best_strategy = strategy
        return best_strategy or default_strategies.get(
            error_type, "comprehensive_rewrite"
        )

    def get_repository_stats(self) -> Dict:
        """Get repository statistics"""
        return {
            "total_patterns": len(self.repository.get("patterns", {})),
            "total_strategies": len(self.repository.get("success_rates", {})),
            "last_updated": self.repository.get("last_updated"),
            "repository_age": datetime.now().isoformat(),
        }
