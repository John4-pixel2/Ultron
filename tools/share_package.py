"""
Share with AI tool - Handles sharing project information with AI systems.
This is a command-line utility to export project status, logs, and config
into a JSON file for analysis or debugging.
"""

import argparse
import json
import sys
from datetime import datetime
from pathlib import Path
from typing import Any, Dict

project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))
try:
    from src.ai.security_cli import SecurityCLI
    from src.config.user_config import get_user_config
except ImportError as e:
    print(f"Import error: {e}")
    print("Make sure you're running this script from the project root directory")
    print("Or ensure the src package is properly installed")
    sys.exit(1)


class SharePackageTool:
    """Tool for creating and sharing project information packages with AI systems."""

    def __init__(self):
        self.config = get_user_config()

    def get_project_status(self) -> Dict[str, Any]:
        """Gathers the current project status. Placeholder implementation."""
        status = {
            "message": "Status retrieval needs to be implemented for non-interactive use."
        }
        return {
            "timestamp": datetime.now().isoformat(),
            "project_status": status,
            "config_summary": {
                "log_level": self.config.get("preferences", {}).get(
                    "log_level", "INFO"
                ),
                "max_agents": self.config.get("swarm_settings", {}).get(
                    "max_agents", 5
                ),
            },
        }

    def export_logs(self, lines: int = 50) -> str:
        """Exports recent logs for sharing."""
        log_file = project_root / "logs/swarm_activity.log"
        if not log_file.exists():
            return "No logs available"
        try:
            with open(log_file, "r", encoding="utf-8") as f:
                all_lines = f.readlines()
                recent_lines = all_lines[-lines:]
                return "".join(recent_lines)
        except IOError:
            return "Could not read log file"

    def prepare_share_package(
        self, include_logs: bool = True, log_lines: int = 50
    ) -> Dict[str, Any]:
        """Prepares a complete package for sharing with an AI."""
        package = {
            "project_info": self.get_project_status(),
            "system_config": self.config,
        }
        if include_logs:
            package["recent_logs"] = self.export_logs(log_lines)
        return package

    def save_share_package(self, filename: str) -> str:
        """Saves the share package to a file."""
        package = self.prepare_share_package()
        try:
            with open(filename, "w", encoding="utf-8") as f:
                json.dump(package, f, indent=2, ensure_ascii=False)
            return filename
        except IOError as e:
            raise Exception(f"Could not save share package: {e}") from e


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Share project information with AI")
    parser.add_argument(
        "--export",
        type=str,
        required=True,
        help="Export share package to the specified file path.",
    )
    parser.add_argument(
        "--no-logs", action="store_true", help="Exclude logs from the export."
    )
    args = parser.parse_args()
    tool = SharePackageTool()
    saved_file = tool.save_share_package(args.export)
    print(f"✅ Share package saved to: {saved_file}")
