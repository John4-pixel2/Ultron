"""
A standalone utility script to check the AI Agent connections.

This tool uses the central AgentFactory to attempt to create agents,
which triggers the underlying health checks for each AI client (Groq, Qwen, etc.).
It provides a clear success or failure message for diagnosing AI connectivity.
"""

import os
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).parent.parent.resolve()
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))
from src.ai.agent_factory import AgentFactory
from src.config.config_loader import load_secrets_into_environment


def check_ai_services():
    """
    Uses the AgentFactory to verify that at least one AI model is accessible.
    """
    print("--- 🚀 Starting AI Services Connection Health-Check ---")
    load_secrets_into_environment()
    try:
        factory = AgentFactory()
        agents = factory.create_agents()
        if agents and agents.get("developer"):
            developer_client = agents["developer"].client
            print(
                "\n🟢 ERFOLG: Mindestens ein KI-Agent wurde erfolgreich initialisiert!"
            )
            print(f"   Verwendetes Modell: {developer_client.model}")
            print(
                "   Die API-Schlüssel scheinen gültig zu sein und die Verbindung zum KI-Dienst wurde hergestellt."
            )
        else:
            print("\n🔴 FEHLER: Es konnte kein KI-Agent initialisiert werden.")
            print(
                "   Bitte prüfen Sie die vorhergehenden Log-Meldungen auf '401' oder 'Invalid API Key'."
            )
            print(
                "   Stellen Sie sicher, dass der entsprechende API-Schlüssel in Ihrer `.env`-Datei korrekt ist."
            )
    except Exception as e:
        print(
            f"\n🔴 FEHLER: Ein unerwarteter Fehler ist bei der Agenten-Initialisierung aufgetreten: {e}"
        )


if __name__ == "__main__":
    check_ai_services()
