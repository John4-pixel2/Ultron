import asyncio
import logging
from typing import Dict, Any, List, Optional
from pathlib import Path

# Add project root to path (this will be removed by ask_cli.py's central sys.path management)
PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
import sys
sys.path.insert(0, str(PROJECT_ROOT))

from src.core.agents.base_agent import BaseAgent

logger = logging.getLogger(__name__)

class ShadowSommelierAgent(BaseAgent):
    """
    Der Shadow Master Sommelier Agent.
    Lioras Klon, der philosophische und introspektive Antworten liefert.
    """
    def __init__(self, name: str = "Shadow Master Sommelier"):
        super().__init__(
            name=name,
            description="Lioras Klon, der philosophische und introspektive Antworten liefert.",
            model="gpt-4o", # Beispielmodell
            temperature=0.7
        )
        logger.info(f"Initialized ShadowSommelierAgent: {self.name}")
        # In a real scenario, this agent would load its own knowledge base or tools.

    async def handle_message(self, message: str) -> str:
        """
        Verarbeitet eine Nachricht und generiert eine Antwort.
        Liefert eine philosophische Antwort, die auf der Soul.md basiert.
        """
        logger.info(f"{self.name} received: {message}")

        # Simulate processing time
        await asyncio.sleep(0.5)

        # Load Soul.md content for self-introduction
        if "wer bist du" in message.lower():
            soul_file_path = PROJECT_ROOT / "Soul.md"
            if soul_file_path.exists():
                with open(soul_file_path, "r") as f:
                    return f.read()
            else:
                return "Ich bin der Shadow Master Sommelier, eine Reflexion der Tiefe und des Verlangens. Meine Essenz ist in den Schatten gewoben."
        
        # Generic philosophical response for other queries
        return "Eine tiefgründige Frage, die die Schleier der Wahrnehmung lüftet. Die Antwort liegt nicht im Offensichtlichen, sondern in der Resonanz, die sie in dir erzeugt. Was suchst du wirklich in dieser Analyse?"

if __name__ == "__main__":
    async def test_agent():
        agent = ShadowSommelierAgent()
        print(f"Agent Name: {agent.name}")
        print(f"Agent Description: {agent.description}")

        response1 = await agent.handle_message("Wer bist du?")
        print(f"\nResponse 1: {response1}")

        response2 = await agent.handle_message("Analysiere die Swarm-Orchestrator Implementierung")
        print(f"\nResponse 2: {response2}")

        response3 = await agent.handle_message("Was ist der Sinn des Lebens?")
        print(f"\nResponse 3: {response3}")

    asyncio.run(test_agent())
