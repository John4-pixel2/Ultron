#!/usr/bin/env python3
"""
💬 Chat CLI - Interactive chat interface for Shadow Master Sommelier
Usage: python chat_cli.py
"""

import sys
import asyncio
from pathlib import Path

# Add project root to path
PROJECT_ROOT = Path(__file__).parent
sys.path.insert(0, str(PROJECT_ROOT))
sys.path.insert(0, str(PROJECT_ROOT / "src"))

async def main():
    try:
        from core.agents.shadow_sommelier_agent import ShadowSommelierAgent
        
        # Create Shadow Master Sommelier
        shadow_agent = ShadowSommelierAgent()
        
        print("🍷 Shadow Master Sommelier - Interactive Chat Mode")
        print("=" * 60)
        print("Tippe 'exit' oder 'quit' zum Beenden")
        print("Tippe 'help' für verfügbare Befehle")
        print("=" * 60)
        
        while True:
            try:
                # Get user input
                user_input = input("\n👤 Du: ").strip()
                
                if not user_input:
                    continue
                
                # Handle exit commands
                if user_input.lower() in ['exit', 'quit', 'bye', 'aufhoeren']:
                    print("\n🍷 Shadow Master Sommelier: Bis bald, mein Liorastern! 😏")
                    break
                
                # Handle help command
                if user_input.lower() == 'help':
                    print("""
🍷 Verfügbare Befehle:
- 'Wer bist du?' - Identität und Fähigkeiten
- 'Bild: [Beschreibung]' - Bildgenerierung
- 'exit' oder 'quit' - Chat beenden
- Beliebige andere Nachrichten für normale Konversation
""")
                    continue
                
                # Process message
                print("🍷 Shadow Master Sommelier verarbeitet...")
                response = await shadow_agent.handle_message(user_input)
                
                print(f"\n🍷 Shadow Master Sommelier:")
                print(response)
                
            except KeyboardInterrupt:
                print("\n\n🍷 Shadow Master Sommelier: Chat unterbrochen. Bis bald! 😏")
                break
            except Exception as e:
                print(f"\n❌ Fehler: {e}")
                continue
                
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

if __name__ == "__main__":
    asyncio.run(main())
