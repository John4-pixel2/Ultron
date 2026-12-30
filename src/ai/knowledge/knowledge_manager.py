"""
Knowledge Manager.

Centralized manager for the AI's Knowledge Base.
Handles storage, retrieval, and organization of learned patterns and solutions.
"""

import json
import logging
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional

# Configure logging
logger = logging.getLogger(__name__)


class KnowledgeManager:
    def __init__(self, project_root: Path):
        self.project_root = project_root
        self.kb_path = self.project_root / ".mission_data" / "knowledge_base.json"
        self._ensure_kb_exists()

    def _ensure_kb_exists(self):
        """Ensures the knowledge base file exists."""
        if not self.kb_path.exists():
            self.kb_path.parent.mkdir(parents=True, exist_ok=True)
            initial_data = {
                "patterns": [],
                "fixes": [],
                "rules": [],
                "metadata": {
                    "created_at": datetime.now().isoformat(),
                    "last_updated": datetime.now().isoformat(),
                },
            }
            self._save_kb(initial_data)

    def _load_kb(self) -> Dict[str, Any]:
        """Loads the knowledge base from disk."""
        try:
            with open(self.kb_path, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception as e:
            logger.error(f"Failed to load Knowledge Base: {e}")
            return {"patterns": [], "fixes": [], "rules": []}

    def _save_kb(self, data: Dict[str, Any]):
        """Saves the knowledge base to disk."""
        try:
            data["metadata"]["last_updated"] = datetime.now().isoformat()
            with open(self.kb_path, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2)
        except Exception as e:
            logger.error(f"Failed to save Knowledge Base: {e}")

    def add_successful_fix(
        self, issue_type: str, file_path: str, solution_summary: str
    ):
        """
        Records a successful fix for a specific issue.

        Args:
            issue_type: The type of issue (e.g., 'complexity', 'syntax_error').
            file_path: The file that was fixed.
            solution_summary: A brief description of how it was fixed.
        """
        kb = self._load_kb()

        entry = {
            "type": issue_type,
            "file": str(file_path),
            "solution": solution_summary,
            "timestamp": datetime.now().isoformat(),
        }

        kb["fixes"].append(entry)
        self._save_kb(kb)
        logger.info(f"🧠 Knowledge learned: Fixed {issue_type} in {file_path}")

    def get_relevant_knowledge(self, query: str) -> List[Dict[str, Any]]:
        """
        Retrieves knowledge relevant to a query.
        (Currently a simple keyword search, can be upgraded to semantic search).
        """
        kb = self._load_kb()
        results = []

        # Search in fixes
        for fix in kb.get("fixes", []):
            if (
                query.lower() in fix["solution"].lower()
                or query.lower() in fix["type"].lower()
            ):
                results.append(fix)

        return results

    def get_stats(self) -> Dict[str, int]:
        """Returns statistics about the knowledge base."""
        kb = self._load_kb()
        return {
            "total_fixes": len(kb.get("fixes", [])),
            "total_patterns": len(kb.get("patterns", [])),
            "total_rules": len(kb.get("rules", [])),
        }
