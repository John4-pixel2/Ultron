"""
Reflective Analyzer Agent — learns from past activities in Supabase.

Reads agent_activities table, identifies patterns in successes and failures,
and gives actionable recommendations. This is the system's learning loop.

Usage:
    analyzer = ReflectiveAnalyzerAgent()
    if analyzer.is_available():
        failures = analyzer.get_past_failures("MasterSommelierAgent")
        recommendations = analyzer.get_recommendations("MasterSommelierAgent")
"""
import logging
import os
from typing import List, Dict, Any, Optional
from datetime import datetime

logger = logging.getLogger(__name__)

DEFAULT_FAILURE_LIMIT = 10
DEFAULT_SUCCESS_LIMIT = 5


class ReflectiveAnalyzerAgent:
    """Analyzes past agent activities and provides learning recommendations."""

    def __init__(self, supabase_client=None):
        """Initialize with optional Supabase client. Auto-creates from env if not provided."""
        self._client = supabase_client
        self._enabled = False
        if self._client is None:
            self._init_from_env()
        else:
            self._enabled = True

    def _init_from_env(self):
        """Initialize Supabase client from environment variables."""
        try:
            from pathlib import Path
            from dotenv import load_dotenv
            load_dotenv(Path(__file__).parent.parent.parent / ".env")
            from supabase import create_client
            url = os.getenv("SUPABASE_URL")
            key = os.getenv("SUPABASE_KEY")
            if url and key:
                self._client = create_client(url, key)
                self._enabled = True
                logger.info("✅ ReflectiveAnalyzerAgent connected to Supabase")
            else:
                logger.warning("⚠️ ReflectiveAnalyzerAgent: SUPABASE_URL/KEY not set")
        except Exception as e:
            logger.warning(f"⚠️ ReflectiveAnalyzerAgent init failed: {e}")

    def is_available(self) -> bool:
        """Check if the analyzer can connect to its memory."""
        return self._enabled and self._client is not None

    def _query_activities(self, agent_name: str = None, limit: int = 50) -> List[Dict]:
        """Query agent_activities from Supabase. Status is in metadata JSON."""
        if not self.is_available():
            return []
        try:
            query = self._client.table("agent_activities").select("*").limit(limit)
            if agent_name:
                query = query.eq("agent_type", agent_name)
            query = query.order("created_at", desc=True)
            result = query.execute()
            return result.data or []
        except Exception as e:
            logger.warning(f"⚠️ ReflectiveAnalyzer query failed: {e}")
            return []

    def _extract_status(self, record: Dict) -> str:
        """Extract status from record — checks metadata.status first, then top-level status."""
        meta = record.get("metadata", {})
        if isinstance(meta, dict) and "status" in meta:
            return meta.get("status", "unknown")
        return record.get("status", "unknown")

    def _extract_error(self, record: Dict) -> str:
        """Extract error message from record."""
        meta = record.get("metadata", {})
        if isinstance(meta, dict):
            return meta.get("error_message") or meta.get("error", "")
        return ""

    def _extract_model(self, record: Dict) -> str:
        """Extract model from record metadata."""
        meta = record.get("metadata", {})
        if isinstance(meta, dict):
            return meta.get("model", "unknown")
        return "unknown"

    def get_past_failures(self, agent_name: str, limit: int = DEFAULT_FAILURE_LIMIT) -> List[Dict]:
        """Retrieve recent failures for a specific agent."""
        activities = self._query_activities(agent_name, limit * 3)
        failures = []
        for r in activities:
            if self._extract_status(r) != "success":
                failures.append({
                    "agent_type": r.get("agent_type", "?"),
                    "status": self._extract_status(r),
                    "error": self._extract_error(r),
                    "model": self._extract_model(r),
                    "task": (r.get("metadata", {}).get("task_description", "") if isinstance(r.get("metadata"), dict) else ""),
                    "timestamp": r.get("created_at", ""),
                })
        return failures[:limit]

    def get_most_successful_patterns(self, agent_name: str, limit: int = DEFAULT_SUCCESS_LIMIT) -> List[Dict]:
        """Retrieve successful activities to identify winning patterns."""
        activities = self._query_activities(agent_name, limit * 5)
        successes = []
        for r in activities:
            if self._extract_status(r) == "success":
                successes.append({
                    "agent_type": r.get("agent_type", "?"),
                    "model": self._extract_model(r),
                    "task": (r.get("metadata", {}).get("task_description", "") if isinstance(r.get("metadata"), dict) else ""),
                    "timestamp": r.get("created_at", ""),
                })
        return successes[:limit]

    def get_recommendations(self, agent_name: str = None) -> List[str]:
        """Analyze recent activities and return actionable recommendations."""
        if not self.is_available():
            return ["⚠️ Analyzer not connected — cannot give recommendations"]

        activities = self._query_activities(agent_name, 50)
        if not activities:
            return ["ℹ️ No activities logged yet — start using agents to build memory"]

        recommendations = []
        successes = [r for r in activities if self._extract_status(r) == "success"]
        failures = [r for r in activities if self._extract_status(r) not in ("success", "unknown")]
        unknown = [r for r in activities if self._extract_status(r) == "unknown"]

        # Failure rate
        total = len(activities)
        failure_rate = len(failures) / total if total > 0 else 0

        # Check for recent model failures
        model_errors = {}
        for f in failures:
            model = self._extract_model(f)
            error = self._extract_error(f)
            if model not in model_errors:
                model_errors[model] = []
            if error:
                model_errors[model].append(error[:80])

        # Recommendation: high failure rate
        if failure_rate > 0.3 and len(failures) > 2:
            recommendations.append(
                f"🚨 High failure rate: {failure_rate:.0%} ({len(failures)}/{total}). "
                f"Check recent errors before continuing."
            )

        # Recommendation: model issues
        for model, errors in model_errors.items():
            if len(errors) >= 2:
                unique_errors = list(set(errors))[:2]
                recommendations.append(
                    f"⚠️ Model '{model}' failed {len(errors)}x. "
                    f"Errors: {', '.join(unique_errors)}"
                )

        # Recommendation: simulation mode
        sim_count = sum(1 for r in activities if self._extract_model(r) == "simulation" or
                        (isinstance(r.get("metadata"), dict) and r["metadata"].get("provider") == "simulation"))
        if sim_count > 5:
            recommendations.append(
                f"⚠️ {sim_count} activities in simulation mode — "
                f"check API keys and websockets/Supabase connection"
            )

        # Recommendation: best model
        if successes:
            model_success = {}
            for s in successes:
                model = self._extract_model(s)
                model_success[model] = model_success.get(model, 0) + 1
            best_model = max(model_success, key=model_success.get)
            recommendations.append(
                f"✅ Best performing model: '{best_model}' "
                f"({model_success[best_model]} successes)"
            )

        # Recommendation: context loading
        context_loaded = sum(1 for r in successes
                            if isinstance(r.get("metadata"), dict)
                            and r["metadata"].get("context_loaded"))
        if context_loaded > 0 and len(successes) > 0:
            recommendations.append(
                f"✅ Context-loaded responses: {context_loaded}/{len(successes)} successes "
                f"— keep loading project context"
            )

        if not recommendations:
            recommendations.append("✅ No issues detected — system running normally")

        return recommendations

    def get_system_health(self) -> Dict[str, Any]:
        """Get a quick system health summary from recent activities."""
        if not self.is_available():
            return {"available": False, "reason": "Supabase not connected"}

        activities = self._query_activities(None, 100)
        successes = [r for r in activities if self._extract_status(r) == "success"]
        failures = [r for r in activities if self._extract_status(r) not in ("success", "unknown")]
        sim_count = sum(1 for r in activities
                       if isinstance(r.get("metadata"), dict)
                       and r["metadata"].get("provider") == "simulation")

        return {
            "available": True,
            "total_activities": len(activities),
            "successes": len(successes),
            "failures": len(failures),
            "simulation_mode_count": sim_count,
            "success_rate": len(successes) / max(len(activities), 1),
            "agents_seen": list(set(r.get("agent_type", "?") for r in activities)),
        }
