"""
Autonomous Database Security Script.
Uses the SecurityAgent to fix RLS issues.
"""

import asyncio
import sys
from pathlib import Path

from dotenv import load_dotenv

# Add project root to path
PROJECT_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

# Load environment variables
load_dotenv(PROJECT_ROOT / ".env")

from src.ai.knowledge.knowledge_manager import KnowledgeManager
from src.ai_developer_team.team_coordinator import AIDeveloperTeam


async def secure_database():
    print("🛡️ Starting Autonomous Database Security Scan...")

    team = AIDeveloperTeam(PROJECT_ROOT)
    security_agent = team.team["security"]
    km = KnowledgeManager(PROJECT_ROOT)

    # 1. Retrieve the learned skill
    print("🧠 Retrieving security skills...")
    kb = km._load_kb()
    rls_skill = next(
        (s for s in kb.get("security_skills", []) if "RLS" in s["skill_name"]), None
    )

    if not rls_skill:
        print(
            "❌ No RLS skill found. Run 'scripts/learn_from_security_report.py' first."
        )
        return

    print(f"✅ Found Skill: {rls_skill['skill_name']}")

    # 2. Create a task for the Security Agent
    import uuid
    from datetime import datetime

    from src.ai_developer_team.team_coordinator import DevelopmentTask, TaskStatus

    task_description = f"""
    The Supabase security report indicates that RLS is disabled on the 'accounts' table.

    Using the learned skill '{rls_skill['skill_name']}', please:
    1. Generate the SQL to enable RLS.
    2. Generate a policy to allow users to see only their own data.

    Skill Details:
    {rls_skill['solution']}
    """

    task = DevelopmentTask(
        id=str(uuid.uuid4()),
        title="Fix RLS on Accounts Table",
        description=task_description,
        assigned_agent="security",
        status=TaskStatus.PENDING,
        priority="critical",
        dependencies=[],
        created_at=datetime.now(),
    )

    # 3. Execute
    print("🤖 Security Agent is working...")
    result = await security_agent.execute_task(task)

    print("\n✨ Security Agent Report:")
    print(result.get("output"))
    if result.get("details"):
        import json

        print(json.dumps(result["details"], indent=2))


if __name__ == "__main__":
    asyncio.run(secure_database())
