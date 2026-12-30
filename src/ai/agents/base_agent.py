import json
from abc import ABC, abstractmethod
from typing import Any, Dict


class BaseAgent(ABC):

    def __init__(self, name: str):
        self.name = name
        self.knowledge = {}

    @abstractmethod
    async def process(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Process input data and return results"""
        pass

    def to_json(self) -> str:
        """Serialize agent state to JSON"""
        return json.dumps({"name": self.name, "knowledge": self.knowledge})
