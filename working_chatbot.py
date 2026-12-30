#!/usr/bin/env python3
"""
Working AI Chatbot - Interactive Chat with Real Groq API
"""

import os
import sys
from pathlib import Path

# Add project root to path
PROJECT_ROOT = Path(__file__).parent
sys.path.insert(0, str(PROJECT_ROOT))


def main():
    print("🤖 AI Manager Chatbot")
    print("=" * 50)
    print("Type 'quit' to exit")
    print("=" * 50)

    # Check for API key
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        print("⚠️  No GROQ_API_KEY found in environment")
        print("🔧 Running in simulation mode...")
        simulation_mode = True
    else:
        print("✅ Groq API key found")
        print("🚀 Running in production mode...")
        simulation_mode = False

    try:
        if not simulation_mode:
            from groq import Groq

            client = Groq(api_key=api_key)

        while True:
            # Get user input
            user_input = input("\n👤 You: ")

            if user_input.lower() in ["quit", "exit", "q"]:
                print("👋 Goodbye!")
                break

            if not user_input.strip():
                continue

            print("🤖 AI: ", end="", flush=True)

            if simulation_mode:
                # Simulation responses
                if "joke" in user_input.lower() or "funny" in user_input.lower():
                    print(
                        "Why don't scientists trust atoms? Because they make up everything! 😄"
                    )
                elif (
                    "how do i fix" in user_input.lower()
                    or "error" in user_input.lower()
                ):
                    print(
                        'I can help you fix that! Based on your system, I see you have syntax errors in working_swarm.py. Add `"""` to close the docstring at line 136. Would you like me to show you exactly where?'
                    )
                elif (
                    "architecture" in user_input.lower()
                    or "design" in user_input.lower()
                ):
                    print(
                        "Your current architecture is solid! You have: Supervisor → TeamDispatcher → Specialized Agents. I recommend adding an API gateway for external integrations and implementing event-driven architecture for better scalability."
                    )
                elif "roadmap" in user_input.lower() or "plan" in user_input.lower():
                    print(
                        "Your roadmap looks good! I suggest prioritizing: 1) Real AI API integration (critical) 2) Context memory system (high) 3) Response quality monitoring (medium) 4) User feedback learning (low)"
                    )
                else:
                    print(
                        f"I understand you're asking about: '{user_input}'. This is a simulated response. In production, this would connect to actual Groq API for intelligent responses."
                    )
            else:
                # Real Groq API call
                try:
                    messages = [
                        {
                            "role": "system",
                            "content": "You are an intelligent AI Manager Assistant for a production AI system. You help with system architecture, debugging, planning, and optimization. Be helpful, concise, and provide actionable advice.",
                        },
                        {"role": "user", "content": user_input},
                    ]

                    completion = client.chat.completions.create(
                        model="mixtral-8x7b-32768",
                        messages=messages,
                        temperature=0.7,
                        max_tokens=500,
                    )

                    response = completion.choices[0].message.content
                    print(response)

                except Exception as e:
                    print(f"❌ Error: {e}")
                    print("🔄 Falling back to simulation mode...")
                    if "joke" in user_input.lower():
                        print(
                            "Why don't scientists trust atoms? Because they make up everything! 😄"
                        )
                    else:
                        print(
                            "I understand your question. Let me help you with that..."
                        )

    except KeyboardInterrupt:
        print("\n👋 Goodbye!")
    except Exception as e:
        print(f"\n❌ Critical error: {e}")


if __name__ == "__main__":
    main()
