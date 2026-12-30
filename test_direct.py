"""
Direct Test Script for Dialog System

This script can be run directly from the project root.
"""

import asyncio
import logging
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".sandbox", "src"))
logging.basicConfig(
    level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)


async def main():
    """Run a simple test of the dialog system."""
    try:
        from ai.dialog.experts.greeting_expert import GreetingExpert
        from ai.dialog.moe_orchestrator import MoeOrchestrator

        print("Initializing Dialog System...")
        orchestrator = MoeOrchestrator(min_confidence=0.3)
        greeting_expert = GreetingExpert()
        orchestrator.register_expert(greeting_expert.expert_id, greeting_expert)
        test_messages = [
            "Hello!",
            "How are you?",
            "Can you help me with something?",
            "Goodbye!",
        ]
        context = {}
        for message in test_messages:
            print(f"\nUser: {message}")
            input_data = {"text": message, "context": context}
            response = await orchestrator.process_input(input_data)
            print(f"{response.expert_name}: {response.content}")
            context["last_response"] = response.content
            context["last_expert"] = response.expert_id
        print("\nTest completed successfully!")
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        import traceback

        traceback.print_exc()


if __name__ == "__main__":
    asyncio.run(main())
