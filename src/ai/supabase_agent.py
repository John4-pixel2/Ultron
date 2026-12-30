"""
Supabase Agent

This agent handles all database operations with Supabase, providing a clean interface
for other agents to interact with the database.
"""

import os
from pathlib import Path
from typing import Any, Dict, List, Optional

from src.core.supabase_client import SupabaseClient, get_db_client
from src.utils.agent_log import log


class SupabaseAgent:
    """Agent responsible for all Supabase database interactions."""

    def __init__(self, project_root: Optional[Path] = None):
        """Initialize with optional project root for file operations."""
        self.client: Optional[SupabaseClient] = None
        self.project_root = project_root or Path(os.getcwd())
        self._initialize_client()

    def _initialize_client(self) -> None:
        """Initialize the Supabase client with error handling."""
        try:
            self.client = get_db_client()
            if not self.client or not self.client.is_available():
                log("SupabaseAgent", "Supabase client is not available", level="error")
        except Exception as e:
            log(
                "SupabaseAgent",
                f"Failed to initialize Supabase client: {e}",
                level="error",
            )

    def is_available(self) -> bool:
        """Check if the agent can connect to Supabase."""
        return bool(self.client and self.client.is_available())

    def submit_feedback(self, feedback_data: Dict[str, Any]) -> bool:
        """Submit user feedback to the database."""
        if not self.is_available():
            return False
        return self.client.submit_feedback(feedback_data)

    def get_recent_feedback(self, limit: int = 10) -> List[Dict[str, Any]]:
        """Retrieve recent feedback entries."""
        if not self.is_available():
            return []
        return self.client.get_recent_feedback(limit)

    def track_event(self, event_type: str, metadata: Dict[str, Any]) -> bool:
        """Track an analytics event."""
        if not self.is_available():
            return False
        event_data = {
            "event_type": event_type,
            "metadata": metadata,
            "session_id": metadata.get("session_id", "unknown"),
        }
        return self.client.track_event(event_data)

    def get_analytics_summary(self) -> Dict[str, Any]:
        """Get a summary of analytics data."""
        if not self.is_available():
            return {}
        return self.client.get_analytics_summary()

    def log_agent_activity(
        self, agent_type: str, activity: str, metadata: Dict[str, Any]
    ) -> bool:
        """Log agent activity to the database."""
        if not self.is_available():
            return False
        log_entry = {
            "agent_type": agent_type,
            "activity": activity,
            "metadata": metadata,
            "session_id": metadata.get("session_id", "unknown"),
        }
        try:
            response = self.client.table("agent_activities").insert(log_entry).execute()
            return bool(response and hasattr(response, "data"))
        except Exception as e:
            log("SupabaseAgent", f"Failed to log agent activity: {e}", level="error")
            return False

    def get_recent_activity(self, limit: int = 20) -> List[Dict[str, Any]]:
        """Retrieve recent agent activities."""
        if not self.is_available():
            return []
        try:
            response = (
                self.client.client.table("agent_activities")
                .select("*")
                .order("created_at", desc=True)
                .limit(limit)
                .execute()
            )
            return response.data or []
        except Exception as e:
            log("SupabaseAgent", f"Failed to get recent activity: {e}", level="error")
            return []
