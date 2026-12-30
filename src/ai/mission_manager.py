"""
Mission Manager

This module centralizes the logic for setting, loading, and clearing
the supervisor's main mission from a `mission.json` file. This allows
AI agents or other tools to assign high-level objectives to the supervisor.
"""

import json
from pathlib import Path
from typing import Optional

PROJECT_ROOT = Path(__file__).parent.parent.parent.resolve()
MISSION_FILE = PROJECT_ROOT / "mission.json"


def set_mission(objective: str, target_file: Optional[str] = None) -> str:
    """
    Sets a new high-level mission for the supervisor by writing to mission.json.
    This function is intended to be used as a tool by AI agents.
    """
    print(f"\n[Mission Control] Neue Mission wird gesetzt: '{objective}'")
    try:
        mission_data = {"objective": objective}
        if target_file:
            mission_data["target_file"] = target_file
        with open(MISSION_FILE, "w", encoding="utf-8") as f:
            json.dump(mission_data, f, indent=2)
        return f"Mission erfolgreich gesetzt. Der Supervisor wird nun an folgendem Ziel arbeiten: '{objective}'. Der Benutzer kann den Supervisor jetzt starten."
    except Exception as e:
        return f"Fehler: Mission konnte nicht in {MISSION_FILE} geschrieben werden. Details: {e}"


def load_mission() -> Optional[dict]:
    """Loads the current mission from mission.json if it exists."""
    if MISSION_FILE.exists():
        try:
            with open(MISSION_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except (json.JSONDecodeError, IOError):
            return None
    return None


def clear_mission():
    """Removes the mission.json file after completion or failure."""
    if MISSION_FILE.exists():
        try:
            MISSION_FILE.unlink()
            print(
                "\n[Mission Control] Mission abgeschlossen und `mission.json` entfernt."
            )
        except OSError:
            pass
