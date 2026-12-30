"""
Intelligenter Success Tracker für Agenten-Schwarm

Dieses Modul stellt den SuccessTracker als zentrales Lernsystem bereit,
das die Performance von KI-Agenten überwacht, Muster erkennt und
kollektive Intelligenz für den gesamten Schwarm ermöglicht.
"""

import json
import statistics
import uuid
from collections import Counter, defaultdict
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

from src.ai.knowledge_base import add_interaction, query_similar_interactions
from src.utils.agent_log import log


class SwarmIntelligence:
    """Kollektive Intelligenz-Algorithmen für den Agenten-Schwarm."""

    @staticmethod
    def calculate_agent_synergy(events: List[Dict[str, Any]]) -> Dict[str, float]:
        """Berechnet Synergie-Scores zwischen verschiedenen Agenten."""
        agent_pairs = defaultdict(list)
        for event in events:
            agent_name = event.get("details", {}).get("agent_name")
            if agent_name and event.get("success"):
                timestamp = datetime.fromisoformat(event["timestamp"])
                for other_event in events:
                    other_agent = other_event.get("details", {}).get("agent_name")
                    if (
                        other_agent
                        and other_agent != agent_name
                        and other_event.get("success")
                    ):
                        other_timestamp = datetime.fromisoformat(
                            other_event["timestamp"]
                        )
                        if abs((timestamp - other_timestamp).total_seconds()) < 300:
                            pair_key = tuple(sorted([agent_name, other_agent]))
                            agent_pairs[pair_key].append(1.0)
        return {
            f"{pair[0]}+{pair[1]}": statistics.mean(scores)
            for pair, scores in agent_pairs.items()
            if scores
        }

    @staticmethod
    def identify_optimal_task_delegation(
        events: List[Dict[str, Any]]
    ) -> Dict[str, str]:
        """Identifiziert optimale Agent-Task-Zuordnungen basierend auf historischen Daten."""
        task_agent_success = defaultdict(lambda: defaultdict(list))
        for event in events:
            task_type = event.get("event_type")
            agent_name = event.get("agent_name")
            success = event.get("success", False)
            if task_type and agent_name:
                task_agent_success[task_type][agent_name].append(success)
        optimal_assignments = {}
        for task_type, agent_data in task_agent_success.items():
            best_agent = None
            best_rate = 0.0
            for agent_name, success_list in agent_data.items():
                if len(success_list) >= 3:
                    success_rate = sum(success_list) / len(success_list)
                    if success_rate > best_rate:
                        best_rate = success_rate
                        best_agent = agent_name
            if best_agent:
                optimal_assignments[task_type] = best_agent
        return optimal_assignments


class SuccessTracker:
    """Intelligenter Tracker für Agenten-Schwarm Performance und Lernen."""

    def __init__(self, storage_path: Path):
        """
        Initialisiert den erweiterten Success Tracker.

        Args:
            storage_path: Pfad zur JSON-Datei für Event-Speicherung.
        """
        self.storage_path = storage_path
        self.events: List[Dict[str, Any]] = self._load_data()
        self.swarm_intelligence = SwarmIntelligence()
        self.agent_performance_cache = {}
        self.pattern_recognition_cache = {}
        self.last_analysis_time = None

    def _load_data(self) -> List[Dict[str, Any]]:
        """Lädt Events aus der Speicherdatei."""
        if not self.storage_path.exists():
            return []
        try:
            with open(self.storage_path, "r", encoding="utf-8") as f:
                return json.load(f)
        except (json.JSONDecodeError, IOError):
            return []

    def _save_data(self):
        """Speichert aktuelle Event-Liste in die Datei."""
        try:
            temp_path = self.storage_path.with_suffix(".tmp")
            with open(temp_path, "w", encoding="utf-8") as f:
                json.dump(self.events, f, indent=2)
            temp_path.rename(self.storage_path)
        except IOError as e:
            log("SuccessTracker", f"Error saving tracker data: {e}", level="error")

    def record_agent_event(
        self,
        agent_name: str,
        event_type: str,
        success: bool,
        details: Dict[str, Any] = None,
        duration: float = None,
        resource_usage: Dict[str, Any] = None,
    ) -> Optional[Dict[str, Any]]:
        """Erweiterte Event-Aufzeichnung mit Agent-spezifischen Metriken."""
        event = {
            "id": str(uuid.uuid4()),
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "agent_name": agent_name,
            "event_type": event_type,
            "success": success,
            "details": details or {},
            "duration_seconds": duration,
            "resource_usage": resource_usage or {},
        }
        self.events.append(event)
        self._save_data()
        if event_type == "code_fix_proposal" and success and details:
            problem_description = details.get("instruction", "N/A")
            solution_code = details.get("suggested_content", "N/A")
            if solution_code != "N/A":
                add_interaction(
                    interaction_id=event["id"],
                    text=problem_description,
                    metadata={
                        "solution_code": solution_code,
                        "agent": agent_name,
                        "task": event_type,
                    },
                )
        self._invalidate_caches()
        return self._trigger_adaptive_learning(agent_name, event_type, success)

    def _trigger_adaptive_learning(
        self, agent_name: str, event_type: str, success: bool
    ) -> Optional[Dict[str, Any]]:
        """Triggers adaptive learning algorithms based on new events."""
        if not success:
            return self._analyze_failure_patterns(agent_name, event_type)
        return None

    def _analyze_failure_patterns(
        self, agent_name: str, event_type: str
    ) -> Optional[Dict[str, Any]]:
        """Analyzes failure patterns for continuous improvement."""
        recent_failures = [
            e
            for e in self.events[-100:]
            if e.get("agent_name") == agent_name
            and e.get("event_type") == event_type
            and (not e.get("success"))
        ]
        if len(recent_failures) >= 3:
            log(
                "SuccessTracker",
                f"Learning Analysis: {agent_name} shows recurring difficulties with {event_type}.",
            )
            return {
                "actionable_feedback": "ADAPT_STRATEGY",
                "agent": agent_name,
                "task_type": event_type,
                "reason": "Recurring failures detected.",
            }
        return None

    def get_agent_success_rate(self, agent_name: str, days_back: int = 30) -> float:
        """Calculates agent-specific success rate."""
        cutoff_date = datetime.now(timezone.utc) - timedelta(days=days_back)
        relevant_events = [
            e
            for e in self.events
            if e.get("agent_name") == agent_name
            and datetime.fromisoformat(e["timestamp"]) >= cutoff_date
        ]
        if not relevant_events:
            return 0.0
        successful_events = [e for e in relevant_events if e.get("success")]
        return len(successful_events) / len(relevant_events) * 100.0

    def get_swarm_performance_summary(self) -> Dict[str, Any]:
        """Generates a comprehensive swarm performance summary."""
        if not self.events:
            return {"status": "no_data"}
        total_events = len(self.events)
        successful_events = [e for e in self.events if e.get("success")]
        overall_success_rate = (
            len(successful_events) / total_events * 100.0 if total_events > 0 else 0.0
        )
        return {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "overview": {
                "total_events": total_events,
                "overall_success_rate": round(overall_success_rate, 2),
            },
            "recommendations": self._generate_optimization_recommendations(),
        }

    def _generate_optimization_recommendations(self) -> List[str]:
        """Generates AI-based optimization recommendations."""
        recommendations = []
        agents = set((e.get("agent_name") for e in self.events if e.get("agent_name")))
        for agent in agents:
            success_rate = self.get_agent_success_rate(agent)
            if success_rate < 60:
                recommendations.append(
                    f"🔧 {agent} needs performance optimization (current success rate: {success_rate:.1f}%)"
                )
        if not recommendations:
            recommendations.append("✅ System is running optimally.")
        return recommendations

    def _invalidate_caches(self):
        """Invalidates performance caches for real-time updates."""
        self.agent_performance_cache.clear()
        self.pattern_recognition_cache.clear()
