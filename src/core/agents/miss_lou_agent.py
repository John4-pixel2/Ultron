import asyncio
import logging
from typing import Dict, Any, Optional

from src.core.agents.base_agent import BaseAgent
from src.ai.unified_llm_client import UnifiedLLMClient
from src.core.agent_activity_logger import get_activity_logger

logger = logging.getLogger(__name__)


class MissLouAgent(BaseAgent):
    """
    Miss Lou - Stub Agent für BUSINESS-Shelf.
    Ein einfacher Agent mit grundlegender Funktionalität.
    """
    def __init__(self, llm_client: Optional[UnifiedLLMClient] = None):
        super().__init__(
            name="Miss Lou",
            description="Stub Agent für BUSINESS-Shelf.",
            model=None,  # Use default from UnifiedLLMClient
            temperature=0.7,
            llm_client=llm_client
        )
        self.shelf = "BUSINESS"
        logger.info(f"Initialized MissLouAgent: {self.name} on shelf: {self.shelf}")
        self._activity_logger = get_activity_logger()


    def _log_activity(self, status: str, message: str, response_obj: dict, error: str = None):
        """Log agent activity to Supabase for learning."""
        if hasattr(self, '_activity_logger') and self._activity_logger and self._activity_logger.is_available():
            self._activity_logger.log_activity(
                agent_type="MissLouAgent",
                activity_type="chat_response",
                status=status,
                task_description=message[:200],
                metadata={
                    "shelf": "BUSINESS",
                    "model": getattr(self.llm_client, 'model', 'unknown'),
                    "provider": self.llm_client.active_provider.value if self.llm_client.active_provider else 'unknown',
                },
                error_message=error,
            )

    async def handle_message(self, message: str) -> str:
        """
        Verarbeitet eine Nachricht und generiert eine Antwort.
        """
        logger.info(f"{self.name} (shelf: {self.shelf}) received: {message}")

        system_prompt = """
        Du bist Miss Lou, ein Agent auf dem BUSINESS-Shelf.
        Deine Antworten sind professionell, geschäftsfokussiert und pragmatisch.
        Du konzentrierst dich auf operative und strategische Geschäftsthemen.
        """

        response_obj = await self.llm_client.get_text_response(
            system_prompt=system_prompt,
            user_prompt=message
        )

        if response_obj and response_obj.get('success'):
            self._log_activity("success", message, response_obj)
            return response_obj['content']
        else:
            error = response_obj.get('error', 'Unknown error') if response_obj else 'No response'
            logger.error(f"LLM call failed for Miss Lou: {error}")
            self._log_activity("failed", message, response_obj, error)
            return "Es tut mir leid, aber ich konnte Ihre Anfrage im Moment nicht bearbeiten."


if __name__ == "__main__":
    async def test_agent():
        from src.ai.unified_llm_client import UnifiedLLMClient
        
        # Create a UnifiedLLMClient instance for testing
        test_llm_client = UnifiedLLMClient(model="llama3-8b-8192")
        agent = MissLouAgent(llm_client=test_llm_client)
        
        print(f"Agent Name: {agent.name}")
        print(f"Agent Description: {agent.description}")
        print(f"Shelf: {agent.shelf}")
        print(f"Active Provider: {agent.llm_client.active_provider.value}")

        response1 = await agent.handle_message("Wer bist du?")
        print(f"\nResponse 1: {response1}")

        response2 = await agent.handle_message("Was sind deine Aufgaben?")
        print(f"\nResponse 2: {response2}")

    asyncio.run(test_agent())
