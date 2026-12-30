"""
Test script for the Greeting Expert.
Run this from the project root directory.
"""

import asyncio
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".sandbox", "src"))
from ai.dialog.experts.greeting_expert import GreetingExpert


async def test_greeting_expert():
    """Test the GreetingExpert directly."""
    print("Testing GreetingExpert...")
    expert = GreetingExpert()
    test_messages = [
        "Hello!",
        "Hi there!",
        "How are you?",
        "Goodbye!",
        "See you later!",
    ]
    for message in test_messages:
        print(f"\nInput: {message}")
        confidence = await expert.can_handle(message)
        print(f"Can handle: {confidence:.2f}")
        if confidence > 0:
            response = await expert.handle(message, {})
            print(f"Response: {response.content}")
            print(f"Confidence: {response.confidence:.2f}")
            print(f"Metadata: {response.metadata}")


if __name__ == "__main__":
    asyncio.run(test_greeting_expert())
