import asyncio
import time
from datetime import datetime
from typing import Any, Dict

from .base_agent import BaseAgent


class MetricsAgent(BaseAgent):

    def __init__(self):
        super().__init__("metrics_agent")
        self.request_count = 0
        self.response_times = []
        self.error_count = 0

    async def process(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Process metrics data"""
        start_time = time.time()
        try:
            await asyncio.sleep(0.01)
            self.request_count += 1
            process_time = (time.time() - start_time) * 1000
            self.response_times.append(process_time)
            if len(self.response_times) > 1000:
                self.response_times = self.response_times[-1000:]
            return {
                "status": "success",
                "metrics": {
                    "request_count": self.request_count,
                    "avg_response_time": sum(self.response_times)
                    / len(self.response_times),
                    "error_count": self.error_count,
                    "timestamp": datetime.utcnow().isoformat(),
                },
            }
        except Exception as e:
            self.error_count += 1
            raise e
