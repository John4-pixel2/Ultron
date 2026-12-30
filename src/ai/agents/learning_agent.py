import json
import os
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List


class LearningAgent:

    def __init__(self, storage_path: str = "data/learning"):
        self.storage_path = Path(storage_path)
        self.knowledge_base = self._load_knowledge()

    def _load_knowledge(self) -> Dict:
        """Load knowledge from disk"""
        knowledge_file = self.storage_path / "knowledge_base.json"
        if knowledge_file.exists():
            with open(knowledge_file, "r") as f:
                return json.load(f)
        return {"patterns": [], "solutions": {}}

    def _save_knowledge(self):
        """Save knowledge to disk"""
        self.storage_path.mkdir(parents=True, exist_ok=True)
        with open(self.storage_path / "knowledge_base.json", "w") as f:
            json.dump(self.knowledge_base, f, indent=2)

    async def learn(self, pattern: Dict[str, Any], solution: Dict[str, Any]) -> str:
        """Learn from a new pattern and solution"""
        pattern_id = str(hash(frozenset(pattern.items())))
        if pattern_id not in self.knowledge_base["solutions"]:
            self.knowledge_base["patterns"].append(
                {
                    "id": pattern_id,
                    "pattern": pattern,
                    "created_at": datetime.utcnow().isoformat(),
                    "usage_count": 0,
                }
            )
        self.knowledge_base["solutions"][pattern_id] = {
            "solution": solution,
            "last_used": datetime.utcnow().isoformat(),
            "success_count": 0,
            "failure_count": 0,
        }
        self._save_knowledge()
        return pattern_id

    async def find_solution(self, pattern: Dict[str, Any]) -> Dict:
        """Find a solution for the given pattern"""
        for p in self.knowledge_base["patterns"]:
            if all((item in pattern.items() for item in p["pattern"].items())):
                solution = self.knowledge_base["solutions"][p["id"]]
                solution["last_used"] = datetime.utcnow().isoformat()
                solution["usage_count"] = solution.get("usage_count", 0) + 1
                self._save_knowledge()
                return {
                    "solution_id": p["id"],
                    "solution": solution["solution"],
                    "confidence": self._calculate_confidence(solution),
                }
        return None

    def _calculate_confidence(self, solution: Dict) -> float:
        """Calculate confidence score based on past performance"""
        total = solution.get("success_count", 0) + solution.get("failure_count", 0)
        if total == 0:
            return 0.5
        return solution.get("success_count", 0) / total
