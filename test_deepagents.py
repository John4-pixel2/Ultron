#!/usr/bin/env python3
"""
Test Deep Agents functionality
"""

import sys

sys.path.append("venv_deepagents/lib/python3.13/site-packages")

from deepagents import create_deep_agent


def get_weather(city: str) -> str:
    """Get weather for a given city."""
    return f"It's always sunny in {city}!"


def main():
    print("🧠 Testing Deep Agents...")

    # Create a deep agent
    agent = create_deep_agent(
        tools=[get_weather], system_prompt="You are a helpful assistant"
    )

    # Test the agent
    result = agent.invoke(
        {
            "messages": [
                {"role": "user", "content": "what is the weather in San Francisco"}
            ]
        }
    )

    print("Agent response:", result)
    print("✅ Deep Agents test successful!")


if __name__ == "__main__":
    main()
