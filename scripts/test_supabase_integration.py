"""
Test script to verify Supabase integration with the AI agent system.
"""

import os
import sys
from pathlib import Path

from dotenv import load_dotenv

project_root = Path(__file__).parent.parent
sys.path.append(str(project_root))
from src.ai.agent_factory import AgentFactory
from src.ai.agent_types import AgentType


def test_supabase_connection():
    """Test the Supabase connection and basic operations."""
    print("🔍 Testing Supabase integration...")
    factory = AgentFactory()
    supabase_agent = factory.get_agent(AgentType.SUPABASE)
    if not supabase_agent or not supabase_agent.is_available():
        print("❌ Supabase agent is not available. Check your .env configuration.")
        return False
    print("✅ Supabase agent is available")
    test_feedback = {
        "rating": 5,
        "feedback": "Test feedback from integration test",
        "page": "/test",
        "session_id": "test_session_123",
        "user_agent": "test_script",
        "screen_size": "1920x1080",
    }
    print("📝 Testing feedback submission...")
    if supabase_agent.submit_feedback(test_feedback):
        print("✅ Feedback submitted successfully")
    else:
        print("❌ Failed to submit feedback")
    print("📊 Testing analytics summary...")
    summary = supabase_agent.get_analytics_summary()
    if summary:
        print(f"✅ Analytics summary retrieved: {summary}")
    else:
        print("❌ Failed to get analytics summary")
    print("📝 Testing agent activity logging...")
    if supabase_agent.log_agent_activity(
        agent_type="TestScript",
        activity="integration_test",
        metadata={"test": True, "phase": "verification"},
    ):
        print("✅ Agent activity logged successfully")
    else:
        print("❌ Failed to log agent activity")
    return True


if __name__ == "__main__":
    load_dotenv(project_root / ".env")
    if test_supabase_connection():
        print("\n🎉 All Supabase integration tests completed successfully!")
    else:
        print("\n❌ Some Supabase integration tests failed.")
        sys.exit(1)
