"""
Team Dispatcher.

Acts as the bridge between the Supervisor (Detection) and the AI Developer Team (Execution).
Routes detected issues to the appropriate specialized agents.
"""

import asyncio
import logging

# Add project root to path
import sys
from pathlib import Path
from typing import Any, Dict

PROJECT_ROOT = Path(__file__).parent.parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from src.ai.supabase_agent import SupabaseAgent
from src.ai_developer_team.team_coordinator import AgentRole, AIDeveloperTeam

logger = logging.getLogger("TeamDispatcher")


class TeamDispatcher:
    def __init__(self, project_root: Path):
        self.project_root = project_root
        self.team = AIDeveloperTeam(project_root)
        self.supabase = SupabaseAgent(project_root)

    async def dispatch_issue(self, issue_type: str, details: Dict[str, Any]) -> bool:
        """
        Routes a detected issue to the correct agent or workflow.

        Args:
            issue_type: The category of the issue (e.g., 'complexity', 'duplication', 'missing_docs').
            details: Context about the issue (file path, score, etc.).
        """
        logger.info(f"🤖 Dispatching issue: {issue_type} - {details}")

        # Log to Supabase
        self.supabase.log_agent_activity(
            agent_type="Supervisor", activity=f"Detected {issue_type}", metadata=details
        )

        try:
            if issue_type == "complexity":
                task_desc = f"Refactor {details.get('function_name')} in {details.get('file_path')} to reduce complexity."
                await self._assign_single_task(
                    "healer",
                    f"Fix Complexity: {details.get('function_name')}",
                    task_desc,
                )
                return True

            elif issue_type == "duplication":
                task_desc = f"Refactor duplicate code in {details.get('files')}."
                await self._assign_single_task("healer", "Fix Duplication", task_desc)
                return True

            elif issue_type == "missing_docs":
                task_desc = (
                    f"Add docstrings and type hints to {details.get('file_path')}."
                )
                await self._assign_single_task(
                    "ide_integrator", "Improve Documentation", task_desc
                )
                return True

            elif issue_type == "setup_needed":
                task_desc = f"Initialize environment: {details.get('instruction')}."
                await self._assign_single_task(
                    "terminal_operator", "Setup Environment", task_desc
                )
                return True

            else:
                logger.warning(f"⚠️ Unknown issue type: {issue_type}")
                return False

        except Exception as e:
            logger.error(f"❌ Error dispatching task: {e}")
            self.supabase.log_agent_activity(
                agent_type="TeamDispatcher",
                activity="Dispatch Error",
                metadata={"error": str(e)},
            )
            return False

    async def _assign_single_task(self, agent_role: str, title: str, description: str):
        """Helper to create and execute a single task for an agent."""
        agent = self.team.team.get(agent_role)
        if not agent:
            logger.error(f"❌ Agent not found: {agent_role}")
            return

        import uuid
        from datetime import datetime

        from src.ai_developer_team.team_coordinator import DevelopmentTask, TaskStatus

        task = DevelopmentTask(
            id=str(uuid.uuid4()),
            title=title,
            description=description,
            assigned_agent=agent_role,
            status=TaskStatus.PENDING,
            priority="high",
            dependencies=[],
            created_at=datetime.now(),
        )

        logger.info(f"🎯 Assigning task to {agent.name}: {title}")

        # Log start to Supabase
        self.supabase.log_agent_activity(
            agent_type=agent.name,
            activity="Task Started",
            metadata={"task": title, "description": description},
        )

        result = await agent.execute_task(task)

        logger.info(f"✅ Task completed: {result.get('output')}")

        # Log completion to Supabase
        self.supabase.log_agent_activity(
            agent_type=agent.name,
            activity="Task Completed",
            metadata={"result": result},
        )
