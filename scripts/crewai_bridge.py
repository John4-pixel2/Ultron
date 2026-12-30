#!/usr/bin/env python3
"""
CrewAI Integration Bridge

Ermöglicht die Nutzung von CrewAI in isolierter Umgebung
ohne das Hauptsystem zu beeinflussen.
"""

import subprocess
import sys
from pathlib import Path

def run_crewai_isolated(crewai_script_path: str, *args):
    """Führe CrewAI Script in isolierter Umgebung aus."""
    project_root = Path(__file__).parent.parent
    crewai_venv = project_root / ".venv_crewai"

    if sys.platform == "win32":
        python_executable = crewai_venv / "Scripts" / "python.exe"
    else:
        python_executable = crewai_venv / "bin" / "python"

    if not python_executable.exists():
        raise FileNotFoundError("CrewAI environment not found. Run dependency resolver first.")

    # Führe CrewAI Script in isolierter Umgebung aus
    result = subprocess.run([
        str(python_executable), str(crewai_script_path), *args
    ], capture_output=True, text=True, cwd=project_root)

    return result

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python crewai_bridge.py <crewai_script> [args...]")
        sys.exit(1)

    result = run_crewai_isolated(sys.argv[1], *sys.argv[2:])

    print("=== CrewAI Output ===")
    print(result.stdout)

    if result.stderr:
        print("=== Errors ===")
        print(result.stderr)

    sys.exit(result.returncode)
