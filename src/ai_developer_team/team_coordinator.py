#!/usr/bin/env python3
"""
AI Developer Team Coordinator - Complete AI Development Team
Like Verdent.ai, but built with your existing infrastructure
"""

import asyncio
import uuid
from dataclasses import dataclass
from datetime import datetime
from enum import Enum
from pathlib import Path
from typing import Any, Dict, List, Optional

# Import agents locally to avoid circular imports if they were in the same file
# In this structure, we will import them inside the __init__ or use string references if needed
# For now, we assume they are available in .agents


class AgentRole(Enum):
    ORCHESTRATOR = "orchestrator"
    ARCHITECT = "architect"
    FRONTEND_DEV = "frontend_dev"
    BACKEND_DEV = "backend_dev"
    TESTER = "tester"
    SECURITY = "security"
    DEVOPS = "devops"
    HEALER = "healer"
    ANALYST = "analyst"
    OPTIMIZER = "optimizer"
    TERMINAL_OPERATOR = "terminal_operator"
    IDE_INTEGRATOR = "ide_integrator"


class TaskStatus(Enum):
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    FAILED = "failed"
    BLOCKED = "blocked"


@dataclass
class DevelopmentTask:
    """Represents a development task for the AI team"""

    id: str
    title: str
    description: str
    assigned_agent: str
    status: TaskStatus
    priority: str
    dependencies: List[str]
    created_at: datetime
    result: Optional[Dict[str, Any]] = None
    metadata: Optional[Dict[str, Any]] = None


class AIDeveloperTeam:
    """
    Complete AI Development Team like Verdent.ai
    Each agent has specialized roles and works collaboratively
    """

    def __init__(self, workspace_path: Path):
        self.workspace_path = workspace_path
        # We import here to avoid circular dependency issues during initialization
        from .agents import (
            AIArchitectAgent,
            BackendDeveloperAgent,
            BusinessAnalystAgent,
            CodeHealerAgent,
            DevOpsAgent,
            FrontendDeveloperAgent,
            IDEIntegratorAgent,
            PerformanceOptimizerAgent,
            QATesterAgent,
            SecurityAgent,
            TerminalOperatorAgent,
        )
        from .orchestrator_agent import get_orchestrator

        self.team = {
            "orchestrator": get_orchestrator(workspace_path),
            "architect": AIArchitectAgent(),
            "frontend_dev": FrontendDeveloperAgent(),
            "backend_dev": BackendDeveloperAgent(),
            "tester": QATesterAgent(),
            "security": SecurityAgent(),
            "devops": DevOpsAgent(),
            "healer": CodeHealerAgent(),
            "analyst": BusinessAnalystAgent(),
            "optimizer": PerformanceOptimizerAgent(),
            "terminal_operator": TerminalOperatorAgent(),
            "ide_integrator": IDEIntegratorAgent(),
        }
        self.tasks = {}
        self.completed_tasks = []
        self.team_metrics = {
            "total_tasks": 0,
            "completed_tasks": 0,
            "success_rate": 0.0,
        }

    async def create_project(self, project_name: str, requirements: List[str]) -> str:
        """Create a new project and break it down into tasks"""
        print(f"🚀 Creating AI Development Team project: {project_name}")

        # Create project tasks
        tasks = self._break_down_project(project_name, requirements)

        # Add to task list
        for task in tasks:
            self.tasks[task.id] = task

        self.team_metrics["total_tasks"] += len(tasks)

        # Execute all tasks
        results = await self._execute_project_tasks(project_name)

        return f"Project {project_name} completed with {len(results)} tasks!"

    def _break_down_project(
        self, project_name: str, requirements: List[str]
    ) -> List[DevelopmentTask]:
        """Break down project into manageable tasks"""
        tasks = []

        # Architecture tasks
        tasks.append(
            DevelopmentTask(
                id=str(uuid.uuid4()),
                title=f"Design {project_name} Architecture",
                description="Create system architecture and technical specifications",
                assigned_agent="architect",
                status=TaskStatus.PENDING,
                priority="critical",
                dependencies=[],
                created_at=datetime.now(),
            )
        )

        # Terminal Operator tasks (Setup)
        tasks.append(
            DevelopmentTask(
                id=str(uuid.uuid4()),
                title=f"Setup {project_name} Environment",
                description="Create directory structure and initialize git",
                assigned_agent="terminal_operator",
                status=TaskStatus.PENDING,
                priority="high",
                dependencies=[tasks[0].id],
                created_at=datetime.now(),
            )
        )

        # Frontend tasks
        tasks.append(
            DevelopmentTask(
                id=str(uuid.uuid4()),
                title=f"Build {project_name} Frontend",
                description="Create user interface and user experience",
                assigned_agent="frontend_dev",
                status=TaskStatus.PENDING,
                priority="high",
                dependencies=[tasks[1].id],
                created_at=datetime.now(),
            )
        )

        # Backend tasks
        tasks.append(
            DevelopmentTask(
                id=str(uuid.uuid4()),
                title=f"Build {project_name} Backend",
                description="Create API and business logic",
                assigned_agent="backend_dev",
                status=TaskStatus.PENDING,
                priority="high",
                dependencies=[tasks[1].id],
                created_at=datetime.now(),
            )
        )

        # Testing tasks
        tasks.append(
            DevelopmentTask(
                id=str(uuid.uuid4()),
                title=f"Test {project_name}",
                description="Create and run automated tests",
                assigned_agent="tester",
                status=TaskStatus.PENDING,
                priority="medium",
                dependencies=[tasks[2].id, tasks[3].id],
                created_at=datetime.now(),
            )
        )

        # Security tasks
        tasks.append(
            DevelopmentTask(
                id=str(uuid.uuid4()),
                title=f"Secure {project_name}",
                description="Security analysis and implementation",
                assigned_agent="security",
                status=TaskStatus.PENDING,
                priority="medium",
                dependencies=[tasks[2].id, tasks[3].id],
                created_at=datetime.now(),
            )
        )

        # Code healing tasks
        tasks.append(
            DevelopmentTask(
                id=str(uuid.uuid4()),
                title=f"Heal {project_name} Code",
                description="Fix syntax errors and improve code quality",
                assigned_agent="healer",
                status=TaskStatus.PENDING,
                priority="medium",
                dependencies=[tasks[2].id, tasks[3].id],
                created_at=datetime.now(),
            )
        )

        # IDE Integration tasks (Final Polish)
        tasks.append(
            DevelopmentTask(
                id=str(uuid.uuid4()),
                title=f"Optimize {project_name} for IDE",
                description="Add type hints, docstrings, and IDE config",
                assigned_agent="ide_integrator",
                status=TaskStatus.PENDING,
                priority="low",
                dependencies=[tasks[6].id],  # After healing
                created_at=datetime.now(),
            )
        )

        return tasks

    async def _execute_project_tasks(self, project_name: str) -> List[Dict[str, Any]]:
        """Execute all tasks for a project"""
        print(f"🤖 AI Development Team executing: {project_name}")

        project_tasks = [
            task for task in self.tasks.values() if project_name in task.title
        ]

        results = []

        # Execute tasks in dependency order
        # Simple loop for now, could be parallelized
        for task in project_tasks:
            # Check dependencies
            if self._check_dependencies(task):
                print(f"🎯 {task.assigned_agent} working on: {task.title}")

                # Execute task
                agent = self.team[task.assigned_agent]
                result = await agent.execute_task(task)

                task.status = TaskStatus.COMPLETED
                task.result = result

                results.append(result)
                self.completed_tasks.append(task.id)
                self.team_metrics["completed_tasks"] += 1

                print(f"✅ Completed: {task.title}")

                # Show result details
                if result.get("output"):
                    print(f"   📋 {result['output']}")
                if result.get("details"):
                    for key, value in result["details"].items():
                        # Truncate long values for display
                        val_str = str(value)
                        if len(val_str) > 100:
                            val_str = val_str[:100] + "..."
                        print(f"   🔧 {key}: {val_str}")

        # Update metrics
        if self.team_metrics["total_tasks"] > 0:
            self.team_metrics["success_rate"] = (
                self.team_metrics["completed_tasks"] / self.team_metrics["total_tasks"]
            )

        return results

    def _check_dependencies(self, task: DevelopmentTask) -> bool:
        """Check if task dependencies are completed"""
        for dep_id in task.dependencies:
            if dep_id not in self.completed_tasks:
                return False
        return True

    def get_team_status(self) -> Dict[str, Any]:
        """Get current team status and metrics"""
        return {
            "team_members": {
                agent_id: {
                    "name": agent.name,
                    "role": agent.role,
                    "capabilities": agent.capabilities,
                    "tasks_completed": agent.tasks_completed,
                }
                for agent_id, agent in self.team.items()
            },
            "team_metrics": self.team_metrics,
            "active_tasks": len(
                [t for t in self.tasks.values() if t.status == TaskStatus.IN_PROGRESS]
            ),
        }
