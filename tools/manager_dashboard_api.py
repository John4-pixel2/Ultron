"""
Manager Dashboard API for Dyad.

This script provides a simple FastAPI endpoint that serves project health
and feature status data. It is designed to be used as a data source
for an internal tooling platform like Dyad.
"""

import json
import os
import sys
from pathlib import Path

from fastapi import FastAPI, HTTPException

PROJECT_ROOT = Path(__file__).parent.parent.resolve()
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))
from src.feature_manager import FeatureManager

app = FastAPI(title="Project Manager Dashboard API")


def get_project_status():
    """Helper to read the project_status.json file."""
    status_path = PROJECT_ROOT / "project_status.json"
    if not status_path.exists():
        return {"error": "project_status.json not found."}
    try:
        with open(status_path, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception as e:
        return {"error": f"Could not read project status: {e}"}


def get_latest_mission_status():
    """Helper to read the latest mission log file."""
    log_dir = PROJECT_ROOT / "logs"
    try:
        mission_logs = sorted(
            log_dir.glob("mission_*.json"), key=os.path.getmtime, reverse=True
        )
        if not mission_logs:
            return {"status": "No missions recorded yet."}
        with open(mission_logs[0], "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception as e:
        return {"error": f"Could not read mission logs: {e}"}


def get_tool_health():
    """Checks the availability of critical AI tools."""
    supervisor_path = PROJECT_ROOT / "supervisor.py"
    debugger_path = PROJECT_ROOT / "run_ai_debugger.py"
    return {
        "supervisor_available": supervisor_path.exists(),
        "debugger_available": debugger_path.exists(),
    }


@app.get("/api/dashboard-data")
def get_dashboard_data():
    """
    Endpoint to provide all necessary data for the manager dashboard.
    """
    try:
        feature_manager = FeatureManager()
        project_status = get_project_status()
        mission_status = get_latest_mission_status()
        tool_status = get_tool_health()
        return {
            "features": feature_manager.features,
            "project_health": project_status,
            "latest_mission_status": mission_status,
            "tool_health": tool_status,
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    import uvicorn

    print("Starting Manager Dashboard API on http://127.0.0.1:8001")
    uvicorn.run(app, host="127.0.0.1", port=8001)
