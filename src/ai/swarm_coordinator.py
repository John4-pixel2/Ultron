"""
Swarm Coordinator

This class acts as the central hub for managing and accessing the various
AI agents in the system. It uses an AgentFactory to create the agents
and provides a simple interface for the Supervisor to delegate tasks.
"""

import os
import sys
from typing import Any, Dict, Optional

PROJECT_ROOT = os.path.dirname(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
)
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)
from src.ai.agent_factory import AgentFactory
from src.ai.agent_types import AgentType
from src.utils.agent_log import log


class SwarmCoordinator:
    """Manages the lifecycle and access to all specialized AI agents."""

    def __init__(self):
        """Initializes the coordinator and creates all agents via the factory."""
        log("SwarmCoordinator", "Initializing...")
        self.factory = AgentFactory()
        self.agents: Dict[AgentType, Any] = self.factory.create_agents()
        self.task_log: Dict[str, Dict[str, Any]] = {}
        log("SwarmCoordinator", f"Initialized with {len(self.agents)} agents.")

    def is_operational(self) -> bool:
        """Checks if there are any real, operational agents available."""
        return bool(self.agents)

    def delegate_task(
        self, agent_type: AgentType, description: str, priority: int = 1
    ) -> str:
        """Delegates a task to a specific agent type."""
        task_id = f"{agent_type.name.lower()}-{len(self.task_log) + 1}"
        self.task_log[task_id] = {
            "agent": agent_type.name,
            "description": description,
            "status": "PENDING",
        }
        log(
            "Coordinator",
            f"Task delegated to {agent_type.name}: '{description}' (ID: {task_id})",
        )
        return task_id

    def execute_task(self, task_id: str, success: bool, details: str):
        """Logs the execution result of a task."""
        if task_id in self.task_log:
            self.task_log[task_id]["status"] = "COMPLETED" if success else "FAILED"
            self.task_log[task_id]["details"] = details
            log(self.task_log[task_id]["agent"], f"Executing task {task_id}...")
        else:
            log(
                "Coordinator",
                f"Attempted to execute unknown task ID: {task_id}",
                level="error",
            )

    def get_agent(self, agent_type: AgentType) -> Optional[Any]:
        """Retrieves a specific agent from the swarm."""
        if agent_type in self.agents:
            return self.agents[agent_type]
        return None

    def get_primary_client(self) -> Optional[Any]:
        """Returns the primary (first available) client from the factory."""
        if self.factory and self.factory.clients:
            return self.factory.clients[0]
        return None


if __name__ == "__main__":
    "\n    Provides a simple standalone test to verify that the SwarmCoordinator\n    can be initialized without import errors. This is crucial for validating\n    the decoupling of AgentType and other architectural changes.\n"
    print("--- 🚀 SwarmCoordinator Standalone Test ---")
    try:
        import traceback

        from dotenv import load_dotenv

        load_dotenv(dotenv_path=os.path.join(PROJECT_ROOT, ".env"))
        coordinator = SwarmCoordinator()
        print(
            f"✅ SUCCESS: SwarmCoordinator initialized successfully with {len(coordinator.agents)} agents."
        )
        print(
            "   This confirms that the module's imports and dependencies are correctly resolved."
        )
    except Exception as e:
        print(f"🔴 FAILED: An error occurred during initialization: {e}")
        traceback.print_exc()
