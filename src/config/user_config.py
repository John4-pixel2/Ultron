"""
This module handles user-specific configuration, such as language preferences.
It reads from and writes to a .user_config.json file in the project root.
"""

import json
from pathlib import Path
from typing import Any, Dict

CONFIG_PATH = Path(__file__).parent.parent.parent / ".user_config.json"


def get_user_config() -> Dict[str, Any]:
    """Reads the user configuration from the JSON file."""
    if not CONFIG_PATH.exists():
        return {}
    try:
        with open(CONFIG_PATH, "r", encoding="utf-8") as f:
            return json.load(f)
    except (json.JSONDecodeError, IOError):
        return {}


def set_user_config(config: Dict[str, Any]):
    """Writes the given configuration to the JSON file."""
    try:
        with open(CONFIG_PATH, "w", encoding="utf-8") as f:
            json.dump(config, f, indent=2)
    except IOError as e:
        print(f"🔴 Error writing user config: {e}")
