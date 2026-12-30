import json
import os
from datetime import datetime
from typing import Any, Dict, List


class LearningSystem:

    def __init__(self, storage_path: str = "data/learning"):
        self.storage_path = storage_path
        os.makedirs(storage_path, exist_ok=True)
        self.knowledge_base = self._load_knowledge()

    def _load_knowledge(self) -> Dict:
        """Load knowledge from disk"""
        try:
            with open(f"{self.storage_path}/knowledge_base.json", "r") as f:
                return json.load(f)
        except FileNotFoundError:
            return {"patterns": [], "solutions": {}}

    def _save_knowledge(self):
        """Save knowledge to disk"""
        with open(f"{self.storage_path}/knowledge_base.json", "w") as f:
            json.dump(self.knowledge_base, f, indent=2)

    async def learn_from_experience(
        self, pattern: Dict[str, Any], solution: Dict[str, Any]
    ) -> str:
        """Learn from a new experience"""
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
                    "confidence": 0.8,
                }
        return None
