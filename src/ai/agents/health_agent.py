from typing import Any, Dict

from .base_agent import BaseAgent


class HealthAgent(BaseAgent):

    def __init__(self):
        super().__init__("health_agent")

    async def process(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Process health check request"""
        return {
            "status": "success",
            "message": "System is healthy",
            "timestamp": data.get("timestamp", ""),
            "agent": self.name,
        }
