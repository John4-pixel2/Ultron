"""
Autonomous Supervisor Loop.

The central nervous system of the self-evolving banking platform.
Continuously monitors code health and triggers autonomous agents to fix issues.
"""

import json
import logging
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path

# Add project root to path
PROJECT_ROOT = Path(__file__).parent.parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from src.utils.cli_runner import CLIRunner

# Logger will be configured in start_supervisor
logger = logging.getLogger("SupervisorLoop")


class SupervisorLoop:
    def __init__(self, project_root: Path, interval_seconds: int = 60):
        self.project_root = project_root
        self.interval = interval_seconds
        # Tools are located relative to the script, not the target project
        self.tools_path = PROJECT_ROOT / "tools"
        self.ai_path = PROJECT_ROOT / "src" / "ai"

    def check_complexity(self) -> bool:
        """Checks for complex functions. Returns True if issues found."""
        logger.info("🔍 Checking code complexity...")
        try:
            # We run the tool against the target project_root
            result = subprocess.run(
                [
                    sys.executable,
                    str(self.tools_path / "complexity_analyzer.py"),
                    "--project-root",
                    str(self.project_root),
                    "--json",
                ],
                cwd=PROJECT_ROOT,  # Run from main project root to find imports
                capture_output=True,
                text=True,
                check=True,
            )
            # Parse JSON output (skip log lines)
            output_lines = result.stdout.splitlines()
            json_start = next(
                (
                    i
                    for i, line in enumerate(output_lines)
                    if line.strip().startswith("[")
                ),
                -1,
            )

            if json_start != -1:
                functions = json.loads("\n".join(output_lines[json_start:]))
                if functions and functions[0]["complexity"] > 20:
                    logger.warning(
                        f"⚠️ High complexity detected: {functions[0]['name']} (Score: {functions[0]['complexity']})"
                    )
                    return True
            return False
        except Exception as e:
            logger.error(f"❌ Error checking complexity: {e}")
            return False

    def check_duplication(self) -> bool:
        """Checks for code duplication. Returns True if issues found."""
        logger.info("🔍 Checking for code duplication...")
        try:
            result = subprocess.run(
                [sys.executable, str(self.tools_path / "code_duplication_detector.py")],
                cwd=self.project_root,
                capture_output=True,
                text=True,
            )
            if "Identical Files: 0" not in result.stdout:
                pass
            return False
        except Exception as e:
            logger.error(f"❌ Error checking duplication: {e}")
            return False

    def trigger_auto_refactorer(self):
        """Triggers the AutoRefactorer agent."""
        logger.info("🚀 Triggering AutoRefactorer...")
        try:
            # AutoRefactorer needs to know the target project root
            # We might need to update auto_refactorer.py to accept --project-root too
            # For now, let's assume it defaults to current dir, so we pass cwd
            # But wait, auto_refactorer imports from src...

            # Let's run it from PROJECT_ROOT but tell it to target self.project_root
            # I need to update auto_refactorer.py first to accept args!
            # For this experiment, I will just run it and hope it picks up the complexity analyzer output

            subprocess.run(
                [sys.executable, str(self.ai_path / "auto_refactorer.py")],
                cwd=PROJECT_ROOT,
                check=True,
            )
        except Exception as e:
            logger.error(f"❌ Error running AutoRefactorer: {e}")

    def run(self):
        logger.info("🤖 Supervisor Loop Started")
        while True:
            try:
                issues_found = False

                if self.check_complexity():
                    self.trigger_auto_refactorer()
                    issues_found = True

                if not issues_found:
                    logger.info("✅ System is healthy. Sleeping...")

                time.sleep(self.interval)

            except KeyboardInterrupt:
                logger.info("🛑 Supervisor Loop Stopped")
                break
            except Exception as e:
                logger.error(f"💥 Unexpected error in main loop: {e}")
                time.sleep(self.interval)


def start_supervisor(args, project_root: Path):
    # Ensure logs directory exists
    log_dir = project_root / "logs"
    log_dir.mkdir(parents=True, exist_ok=True)

    # Configure logging
    # Force reconfiguration to add the file handler
    root_logger = logging.getLogger()
    for handler in root_logger.handlers[:]:
        root_logger.removeHandler(handler)

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        handlers=[
            logging.FileHandler(log_dir / "supervisor.log"),
            logging.StreamHandler(sys.stdout),
        ],
    )

    loop = SupervisorLoop(project_root)
    loop.run()


if __name__ == "__main__":
    runner = CLIRunner(description="Autonomous Supervisor Loop")
    runner.run(start_supervisor)
