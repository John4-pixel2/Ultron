import asyncio
import logging
from typing import Dict, Any, List, Optional

logger = logging.getLogger(__name__)

class BaseAgent:
    """
    Basisklasse für alle Agenten im System.
    Definiert die grundlegende Struktur und Funktionalität eines Agenten.
    """
    def __init__(self, name: str, description: str, model: str = "gpt-4", temperature: float = 0.7):
        self.name = name
        self.description = description
        self.model = model
        self.temperature = temperature
        logger.info(f"Initialized BaseAgent: {self.name}")

    async def handle_message(self, message: str) -> str:
        """
        Verarbeitet eine eingehende Nachricht und generiert eine Antwort.
        Muss von abgeleiteten Agentenklassen überschrieben werden.
        """
        raise NotImplementedError("handle_message method must be implemented by subclass")

    async def get_status(self) -> Dict[str, Any]:
        """
        Gibt den aktuellen Status des Agenten zurück.
        """
        return {
            "name": self.name,
            "description": self.description,
            "model": self.model,
            "status": "active"
        }

# Example Usage (for testing purposes)
if __name__ == "__main__":
    class TestAgent(BaseAgent):
        def __init__(self):
            super().__init__(name="TestAgent", description="A simple test agent.")

        async def handle_message(self, message: str) -> str:
            return f"TestAgent received: '{message}'. This is a generic response."

    async def run_test():
        test_agent = TestAgent()
        print(f"Agent Name: {test_agent.name}")
        response = await test_agent.handle_message("Hello, TestAgent!")
        print(f"Agent Response: {response}")

    asyncio.run(run_test())
