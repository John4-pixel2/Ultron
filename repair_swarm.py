"""
REPAIR SWARM - An AI-Powered Repair Specialist

This script is spawned by the Supervisor. Its ONLY job is to load the
AI swarm, analyze a provided error log, and attempt a code repair.
It runs in its own isolated process to ensure fork-safety.
"""

import argparse
import re
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).parent.resolve()
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))
from src.ai.swarm_coordinator import AgentType, SwarmCoordinator
from src.ai.task import Task
from src.utils.agent_log import log


def get_file_content(file_path: str) -> str | None:
    try:
        return (PROJECT_ROOT / file_path).read_text(encoding="utf-8")
    except (FileNotFoundError, IOError) as e:
        log("RepairSwarm", f"Error reading file {file_path}: {e}", level="error")
        return None


def apply_fix_to_file(file_path: str, new_content: str) -> bool:
    try:
        (PROJECT_ROOT / file_path).write_text(new_content, encoding="utf-8")
        return True
    except IOError as e:
        log("RepairSwarm", f"Error writing to file {file_path}: {e}", level="error")
        return False


def main():
    """Analyzes the error log and attempts a repair."""
    parser = argparse.ArgumentParser(description="AI Repair Swarm")
    parser.add_argument(
        "--error-file",
        required=True,
        help="Path to the file containing the pytest error log.",
    )
    args = parser.parse_args()
    log("RepairSwarm", "🚀 Initializing...")
    failure_output = Path(args.error_file).read_text(encoding="utf-8")
    log("RepairSwarm", "Analyzing error log to find the root-cause file...")
    failing_file_match = re.search(
        "ERROR collecting (\\S+\\.py)", failure_output
    ) or re.search(
        "FAILURES\\s+____\\s+Test\\S+\\s+____\\n(\\S+\\.py)", failure_output, re.S
    )
    if not failing_file_match:
        log(
            "RepairSwarm",
            "🔴 FAILED to identify a specific file from the log.",
            level="error",
        )
        sys.exit(1)
    failing_file_path = failing_file_match.group(1)
    log(
        "RepairSwarm",
        f"✅ Identified root-cause file: {failing_file_path}",
        level="info",
    )
    log("RepairSwarm", "Initializing AI Swarm for code generation...")
    coordinator = SwarmCoordinator()
    if not coordinator.is_operational():
        log(
            "RepairSwarm",
            "🔴 Swarm is not operational (no valid API keys).",
            level="error",
        )
        sys.exit(1)
    developer = coordinator.get_agent(AgentType.DEVELOPER)
    original_content = get_file_content(failing_file_path)
    if original_content is None:
        log(
            "RepairSwarm",
            f"🔴 FAILED. Cannot read the content of {failing_file_path}.",
            level="error",
        )
        sys.exit(1)
    repair_task = Task(
        description=f"The unit tests are failing with an error in the file '{failing_file_path}'. Analyze the file content and the error log to provide a complete, corrected version of the file. Return ONLY the raw code for the entire file.\n\nPytest Output:\n{failure_output}",
        agent=developer,
        context={"file_path": failing_file_path},
    )
    log("RepairSwarm", f"Tasking DEVELOPER to fix the file: {failing_file_path}...")
    success, suggested_content = developer.propose_fix(
        failing_file_path, original_content, repair_task.description
    )
    if not success:
        log(
            "RepairSwarm",
            f"🔴 FAILED. The AI could not generate a valid code fix.",
            level="error",
        )
        sys.exit(1)
    log("RepairSwarm", "✅ Generated a potential code fix.", level="info")
    log("RepairSwarm", "Applying fix automatically...")
    if apply_fix_to_file(failing_file_path, suggested_content):
        log("RepairSwarm", f"✅ Fix applied to {failing_file_path}.", level="info")
        sys.exit(0)
    else:
        log(
            "RepairSwarm",
            f"🔴 Failed to write fix to {failing_file_path}.",
            level="error",
        )
        sys.exit(1)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        log("RepairSwarm", "🛑 Process stopped by user.", level="info")
        sys.exit(130)
    except Exception as e:
        log("RepairSwarm", f"🔴 A fatal, unexpected error occurred: {e}", level="error")
        sys.exit(1)
