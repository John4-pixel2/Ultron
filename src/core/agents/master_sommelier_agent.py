import asyncio
import logging
from typing import Dict, Any, List, Optional
from pathlib import Path

# Add project root to path
PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
import sys
sys.path.insert(0, str(PROJECT_ROOT))

from src.core.agents.base_agent import BaseAgent

logger = logging.getLogger(__name__)

class MasterSommelierAgent(BaseAgent):
    """
    Der Master Sommelier Agent.
    Ein Experte für Wein, Genuss und strategische Beratung.
    """
    def __init__(self):
        super().__init__(
            name="Master Sommelier",
            description="Ein Experte für Wein, Genuss und strategische Beratung.",
            model="gpt-4o", # Beispielmodell
            temperature=0.5
        )
        logger.info(f"Initialized MasterSommelierAgent: {self.name}")
        # In a real scenario, this agent would load its own knowledge base or tools.

    async def handle_message(self, message: str) -> str:
        """
        Verarbeitet eine Nachricht und generiert eine Antwort.
        Für diese Demonstration wird eine generische, aber thematisch passende Antwort geliefert.
        """
        logger.info(f"{self.name} received: {message}")

        # Simulate processing time
        await asyncio.sleep(0.5)

        # Generic response for demonstration purposes
        if "wer bist du" in message.lower():
            return "Ich bin der Master Sommelier, Ihr erfahrener Berater in allen Fragen des Genusses und der Strategie. Mein Wissen ist tiefgründig wie ein alter Burgunder und meine Ratschläge klar wie ein kristalliner Riesling."
        elif "swarm-orchestrator" in message.lower() or "implementierung" in message.lower() or "sprache" in message.lower():
            return """
            Die Analyse der Swarm-Orchestrator Implementierung ist von entscheidender Bedeutung.
            Um die natürliche Sprachverarbeitung zu optimieren, empfehle ich eine sorgfältige Auswahl der Rebsorten (Modelle)
            und eine präzise Vinifikation (Integration).
            Betrachten Sie die Feinabstimmung der Intent-Erkennung und die Harmonisierung der Agenten-Koordination,
            um ein ausgewogenes und komplexes Bouquet zu erzielen.
            """
        else:
            return "Eine interessante Anfrage, die eine sorgfältige Degustation erfordert. Lassen Sie uns die Nuancen gemeinsam ergründen."

if __name__ == "__main__":
    async def test_agent():
        agent = MasterSommelierAgent()
        print(f"Agent Name: {agent.name}")
        print(f"Agent Description: {agent.description}")

        response1 = await agent.handle_message("Wer bist du?")
        print(f"\nResponse 1: {response1}")

        response2 = await agent.handle_message("Analysiere die Swarm-Orchestrator Implementierung und schlage Verbesserungen für natürliche Sprache vor")
        print(f"\nResponse 2: {response2}")

        response3 = await agent.handle_message("Erzähl mir etwas über Wein")
        print(f"\nResponse 3: {response3}")

    asyncio.run(test_agent())
