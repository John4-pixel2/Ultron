#!/usr/bin/env python3
"""
Test Deep Agents functionality with Google Gemini (free API)
"""

import os
import sys

sys.path.append("venv_deepagents/lib/python3.13/site-packages")

from deepagents import create_deep_agent
from langchain_google_genai import ChatGoogleGenerativeAI


def get_weather(city: str) -> str:
    """Get weather for a given city."""
    return f"It's always sunny in {city}!"


def main():
    print("🧠 Testing Deep Agents with Google Gemini...")

    # Check for API key
    if not os.getenv("GOOGLE_API_KEY"):
        print("❌ GOOGLE_API_KEY environment variable not set")
        print("Set it with: export GOOGLE_API_KEY=your_api_key")
        return

    try:
        # Create a deep agent with Google model
        agent = create_deep_agent(
            model=ChatGoogleGenerativeAI(model="gemini-pro"),
            tools=[get_weather],
            system_prompt="You are a helpful assistant",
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

    except Exception as e:
        print(f"❌ Error: {e}")
        print("Make sure you have a valid GOOGLE_API_KEY")


if __name__ == "__main__":
    main()
