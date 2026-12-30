"""
Script to trigger the AI Architect to design the dashboard features.
"""

import asyncio
import sys
from pathlib import Path

from dotenv import load_dotenv

# Add project root to path
PROJECT_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

# Load environment variables - prioritize development env
load_dotenv(PROJECT_ROOT / ".env.development")
load_dotenv(PROJECT_ROOT / ".env")  # fallback

from src.ai_developer_team.team_coordinator import AIDeveloperTeam


async def design_dashboard():
    print("🚀 Triggering AI Architect for Dashboard Design...")

    team = AIDeveloperTeam(PROJECT_ROOT)

    # We want the Architect to design the dashboard features
    architect = team.team["architect"]

    task_description = """
    Analyze the current 'start_dashboard.py' and design a set of functional, useful features for the 'AI Agents', 'Groq Chat', and 'Learning' pages.
    The goal is to make the dashboard a true control center for the AQUAL system.
    Output a list of specific features and a brief implementation plan for each.
    """

    # Create a mock task object
    import uuid
    from datetime import datetime

    from src.ai_developer_team.team_coordinator import DevelopmentTask, TaskStatus

    task = DevelopmentTask(
        id=str(uuid.uuid4()),
        title="Design Dashboard Features",
        description=task_description,
        assigned_agent="architect",
        status=TaskStatus.PENDING,
        priority="high",
        dependencies=[],
        created_at=datetime.now(),
    )

    print("🤖 Architect is thinking...")
    result = await architect.execute_task(task)

    print("\n✨ Architect's Proposal:")
    print(result.get("output", "No output"))
    if result.get("details"):
        import json

        print(json.dumps(result["details"], indent=2))


if __name__ == "__main__":
    asyncio.run(design_dashboard())
