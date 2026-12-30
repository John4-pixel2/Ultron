"""
Demonstration of a Validation Agent using AutoGen and Pydantic.

This script showcases an agent whose sole purpose is to validate
input data against a predefined schema, ask clarifying questions
on failure, and suggest improvements.
"""

import json
import os
import sys
from pathlib import Path
from typing import Any, Dict

PROJECT_ROOT = Path(__file__).parent.parent.parent.resolve()
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))
try:
    from autogen import AssistantAgent, UserProxyAgent, config_list_from_json
    from pydantic import BaseModel, Field, ValidationError
except ImportError:
    raise ImportError(
        "Required packages not found. Please run: pip install 'pyautogen>=0.2.0' 'pydantic>=2.0'"
    )
from src.config.config_loader import load_secrets_into_environment

load_secrets_into_environment()


class EventInput(BaseModel):
    """Defines the data structure for a valid event."""

    id: int = Field(..., description="The unique identifier for the event.")
    title: str = Field(..., min_length=3, description="The title of the event.")
    status: str = Field(
        ...,
        description="The current status, e.g., 'Entwurf', 'Veröffentlicht'.",
        pattern="^(Entwurf|Veröffentlicht|Archiviert)$",
    )


def health_check(input_json: Dict[str, Any]) -> str:
    """
    Checks if the input JSON is valid against the EventInput model.
    This function acts as a tool for the AutoGen agent.
    It returns a JSON string with the validation result.
    """
    print(f"\n--- Tool 'health_check' wird mit Input ausgeführt: {input_json} ---")
    try:
        EventInput(**input_json)
        result = {"valid": True, "message": "Input ist klar und valide!"}
    except ValidationError as e:
        result = {
            "valid": False,
            "rueckfrage": f"Die Eingabe ist ungültig. Meinten Sie, die folgenden Fehler zu beheben? Details: {e.errors()}",
            "vorschlag": "Upgrade-Vorschlag: Stellen Sie sicher, dass alle erforderlichen Felder ('id', 'title', 'status') vorhanden und vom richtigen Typ sind und den Vorgaben entsprechen.",
        }
    return json.dumps(result, indent=2)


try:
    config_list = config_list_from_json(env_or_file="OAI_CONFIG_LIST")
except (FileNotFoundError, ValueError) as e:
    print(
        f"🔴 FATAL ERROR: OAI_CONFIG_LIST not found or invalid. Error: {e}",
        file=sys.stderr,
    )
    print(
        "   Please ensure you have a valid [autogen] section in your .streamlit/secrets.toml file.",
        file=sys.stderr,
    )
    sys.exit(1)
validation_agent = AssistantAgent(
    name="Validation_Agent",
    system_message="Du bist ein Validierungs-Agent. Deine einzige Aufgabe ist es, das `health_check`-Tool zu verwenden, um das vom Benutzer bereitgestellte JSON-Input zu überprüfen.\n    Analysiere die strukturierte JSON-Ausgabe des Tools und präsentiere das Ergebnis klar und deutlich.\n    Wenn das Tool eine Rückfrage oder einen Vorschlag liefert, gib diese direkt an den Benutzer weiter.",
    llm_config={
        "config_list": config_list,
        "tools": [
            {
                "type": "function",
                "function": {
                    "name": "health_check",
                    "description": "Überprüft ein Event-JSON auf Validität.",
                    "parameters": {
                        "type": "object",
                        "properties": {"input_json": {"type": "object"}},
                        "required": ["input_json"],
                    },
                },
            }
        ],
    },
)


def is_termination_message(message: Dict[str, Any]) -> bool:
    """
    Checks if a message is a termination message.
    It handles both text content and cases where content is None (like tool calls).
    """
    content = message.get("content")
    if isinstance(content, str):
        return "valide!" in content or "ungültig" in content
    return False


user_proxy = UserProxyAgent(
    name="User_Proxy",
    human_input_mode="NEVER",
    max_consecutive_auto_reply=2,
    is_termination_msg=is_termination_message,
    code_execution_config=False,
    function_map={"health_check": health_check},
)
if __name__ == "__main__":
    valid_event = {
        "id": 123,
        "title": "Agenten-Framework-Demo",
        "status": "Veröffentlicht",
    }
    print("--- 1. Test mit validem Input ---")
    user_proxy.initiate_chat(
        validation_agent,
        message=f"Bitte überprüfe dieses Event-JSON: {json.dumps(valid_event)}",
        clear_history=True,
    )
    print("\n" + "=" * 80 + "\n")
    invalid_event = {"id": 456, "title": "UI"}
    print("--- 2. Test mit invalidem Input ---")
    user_proxy.initiate_chat(
        validation_agent,
        message=f"Bitte überprüfe dieses Event-JSON: {json.dumps(invalid_event)}",
        clear_history=True,
    )
