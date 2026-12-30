import logging
from enum import Enum
from typing import Any, Dict, Optional

logger = logging.getLogger(__name__)

class AgentType(Enum):
    MASTER = "master"
    SPECIALIST = "specialist"
    UTILITY = "utility"
    # Add other agent types as needed

class BaseAgent:
    def __init__(self, name: str, agent_type: AgentType, description: str = "A base agent"):
        self.name = name
        self.agent_type = agent_type
        self.description = description
        logger.info(f"Initialized BaseAgent: {self.name} ({self.agent_type.value})")

    async def handle_message(self, message: str) -> str:
        """
        Handles an incoming message and returns a response.
        This method should be overridden by specialized agents.
        """
        logger.warning(f"BaseAgent '{self.name}' received message: '{message}' but has no specific handler.")
        return f"Agent {self.name} received your message: '{message}'. I am a base agent and don't have a specific response."

    async def supervise_agents(self, goal: str) -> str:
        """
        Provides supervision or coordination for other agents.
        This method should be overridden by specialized agents.
        """
        logger.warning(f"BaseAgent '{self.name}' asked to supervise goal: '{goal}' but has no specific supervision logic.")
        return f"Agent {self.name} is supervising for goal: '{goal}'. (Base supervision)"

    def get_capabilities(self) -> Dict[str, Any]:
        """
        Returns a dictionary of the agent's capabilities.
        """
        return {
            "name": self.name,
            "type": self.agent_type.value,
            "description": self.description,
            "can_handle_message": True,
            "can_supervise_agents": False
        }
