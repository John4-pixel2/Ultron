"""
Agent Activity Logger - logs agent activities to Supabase for learning.

Uses the existing agent_activities table schema:
  - agent_type: TEXT (existing)
  - activity: TEXT (existing)
  - metadata: JSONB (existing) — holds status, task_description, error_message, model, provider
  - session_id: TEXT (existing)

The ReflectiveAnalyzerAgent can query these records to learn from
successes and failures.
"""
import logging
import uuid
from datetime import datetime
from typing import Any, Dict, Optional

logger = logging.getLogger(__name__)


class AgentActivityLogger:
    """Logs agent activities to Supabase agent_activities table."""

    def __init__(self, supabase_client=None):
        self._client = supabase_client
        self._enabled = False
        self._init_client()

    def _init_client(self):
        """Initialize Supabase client from env if not provided."""
        if self._client is not None:
            self._enabled = True
            return
        try:
            import os
            from pathlib import Path
            from dotenv import load_dotenv
            load_dotenv(Path(__file__).parent.parent.parent / ".env")
            from supabase import create_client
            url = os.getenv("SUPABASE_URL")
            key = os.getenv("SUPABASE_KEY")
            if url and key:
                self._client = create_client(url, key)
                self._enabled = True
                logger.info("✅ AgentActivityLogger connected to Supabase")
            else:
                logger.warning("⚠️ AgentActivityLogger: SUPABASE_URL/KEY not set — logging disabled")
        except Exception as e:
            logger.warning(f"⚠️ AgentActivityLogger init failed: {e} — logging disabled")

    def log_activity(
        self,
        agent_type: str,
        activity_type: str,
        status: str,
        task_description: str = "",
        metadata: Optional[Dict[str, Any]] = None,
        error_message: Optional[str] = None,
        session_id: Optional[str] = None,
    ) -> bool:
        """Log an agent activity to Supabase.

        Args:
            agent_type: e.g. "MasterSommelierAgent", "MissLouAgent"
            activity_type: e.g. "chat_response", "planning", "execution"
            status: "success" or "failed"
            task_description: What the agent was asked to do
            metadata: Additional context (model, provider, trust_score, etc.)
            error_message: Error details if status == "failed"
            session_id: Session identifier

        Returns:
            True if logged successfully, False otherwise
        """
        if not self._enabled or not self._client:
            return False

        record = {
            "agent_type": agent_type,
            "activity": activity_type,
            "metadata": {
                "status": status,
                "task_description": task_description[:500] if task_description else "",
                "error_message": error_message,
                "timestamp": datetime.now().isoformat(),
                **(metadata or {}),
            },
            "session_id": session_id or str(uuid.uuid4()),
        }

        try:
            result = self._client.table("agent_activities").insert(record).execute()
            logger.debug(f"📊 Logged activity: {agent_type}/{activity_type}/{status}")
            return True
        except Exception as e:
            logger.warning(f"⚠️ Could not log activity: {e}")
            return False

    def is_available(self) -> bool:
        """Check if the logger is connected and ready."""
        return self._enabled and self._client is not None


# Singleton instance
_logger_instance: Optional[AgentActivityLogger] = None


def get_activity_logger() -> AgentActivityLogger:
    """Get or create the singleton AgentActivityLogger instance."""
    global _logger_instance
    if _logger_instance is None:
        _logger_instance = AgentActivityLogger()
    return _logger_instance
