import logging
from datetime import datetime
from typing import Any, Dict

from .base_agent import BaseAgent


class LoggingAgent(BaseAgent):

    def __init__(self):
        super().__init__("logging_agent")
        logging.basicConfig(
            level=logging.INFO,
            format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        )
        self.logger = logging.getLogger(__name__)

    async def process(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Process and log data"""
        log_level = data.get("level", "info").lower()
        message = data.get("message", "")
        extra = data.get("extra", {})
        log_method = getattr(self.logger, log_level, self.logger.info)
        log_method(message, extra=extra)
        return {
            "status": "success",
            "logged": True,
            "timestamp": datetime.utcnow().isoformat(),
            "log_level": log_level,
        }
