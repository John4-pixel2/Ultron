#!/usr/bin/env python3
"""
Interactive AI Chatbot - Fixed Input Handling
"""

import os
import sys
from pathlib import Path

# Add project root to path
PROJECT_ROOT = Path(__file__).parent
sys.path.insert(0, str(PROJECT_ROOT))


def get_ai_response(user_input):
    """Get AI response based on input"""
    api_key = os.getenv("GROQ_API_KEY")
    simulation_mode = not bool(api_key)

    if simulation_mode:
        # Simulation responses
        user_input_lower = user_input.lower()

        if "agents" in user_input_lower and (
            "system" in user_input_lower or "in" in user_input_lower
        ):
            return """🤖 **Current Agents in System:**

1. **🤖 Supervisor** - File monitoring and analysis
2. **👥 TeamDispatcher** - Agent coordination and task distribution
3. **🔧 SmartHealer** - Import and dependency issues
4. **🚀 WorkingSwarm** - Syntax error resolution
5. **💬 DialogManager** - Team communication and coordination
6. **🧠 Learning System** - Continuous improvement and pattern recognition

**System Status:** All agents operational and ready for collaboration!"""

        elif "architecture" in user_input_lower or "design" in user_input_lower:
            return """🏗️ **System Architecture:**

```
┌─────────────────┐
│   AI Manager    │
├─────────────────┤
│ 🤖 Supervisor   │ ← File monitoring & analysis
│ 👥 TeamDispatcher│ ← Collaborative problem solving
│ 🔧 SmartHealer  │ ← Import/dependency fixes
│ 🚀 WorkingSwarm │ ← Syntax error resolution
│ 💬 DialogManager│ ← Team coordination
│ 🧠 Learning     │ ← Continuous improvement
└─────────────────┘
```

**Data Flow:** Files → Supervisor → Teams → Learning → System Improvement"""

        elif "patterns" in user_input_lower and "error" in user_input_lower:
            return """🔧 **Error Handling Patterns:**

1. **Graceful Degradation** - System continues working when components fail
2. **Circuit Breaker** - Prevents cascade failures
3. **Retry with Backoff** - Handles temporary issues
4. **Fallback Mechanisms** - Alternative solutions when primary fails
5. **Comprehensive Logging** - Track errors for debugging
6. **User-Friendly Messages** - Clear error communication"""

        elif "guide" in user_input_lower and "testing" in user_input_lower:
            return """🧪 **Testing Guide:**

**Unit Testing:**
```bash
python3 -m pytest tests/unit/
```

**Integration Testing:**
```bash
python3 -m pytest tests/integration/
```

**System Testing:**
```bash
python3 src/ai/working_supervisor.py
python3 working_chatbot.py
```

**Dashboard Testing:**
```bash
streamlit run simple_working_dashboard.py
```"""

        elif "joke" in user_input_lower or "funny" in user_input_lower:
            return (
                "Why don't scientists trust atoms? Because they make up everything! 😄"
            )

        else:
            return f"I understand you're asking about: '{user_input}'. This is a simulation response. In production, this would connect to actual Groq API for intelligent responses."

    else:
        # Real API mode would go here
        return "Real API response would appear here with Groq integration."


def main():
    print("🤖 AI Manager Interactive Chatbot")
    print("=" * 60)
    print("🎯 Available Commands:")
    print("   • ask [question] - Ask about system")
    print("   • guide testing - Get testing guide")
    print("   • explain architecture - System overview")
    print("   • patterns error handling - Error handling patterns")
    print("   • exit - Quit chatbot")
    print("=" * 60)

    while True:
        try:
            user_input = input("\n👤 You: ").strip()

            if user_input.lower() in ["exit", "quit", "q"]:
                print("👋 Goodbye!")
                break

            if not user_input:
                continue

            print("🤖 AI: ", end="", flush=True)
            response = get_ai_response(user_input)
            print(response)

        except KeyboardInterrupt:
            print("\n👋 Goodbye!")
            break
        except EOFError:
            print("\n👋 Goodbye!")
            break
        except Exception as e:
            print(f"\n❌ Error: {e}")


if __name__ == "__main__":
    main()
