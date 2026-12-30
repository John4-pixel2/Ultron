"""
Safe Executor

This module provides a SafeExecutor class that can run shell commands with
automatic backup and rollback capabilities. This is a critical component for
allowing the AI to safely make changes to the file system.
"""

import re
import shutil
import subprocess
from pathlib import Path
from typing import Any, Dict, List

from src.utils.agent_log import log


class SafeExecutor:
    """
    Executes shell commands with backup and rollback capabilities.
    """

    def __init__(self, project_root: Path):
        self.project_root = project_root
        self.main_backup_dir = self.project_root / ".ai_backups"

    def _backup_file(self, file_path: str, backup_dir: Path) -> Dict[str, Any] | None:
        """Backs up a single file to the specified backup directory."""
        try:
            full_path = self.project_root / file_path
            if full_path.exists() and full_path.is_file():
                backup_path = backup_dir / file_path
                backup_path.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(full_path, backup_path)
                log("SafeExecutor", f"Backup created for: {file_path}", level="info")
                return {"original": str(full_path), "backup": str(backup_path)}
        except Exception as e:
            log("SafeExecutor", f"Could not back up {file_path}: {e}", level="warning")
        return None

    def _identify_and_backup_targets(
        self, command: str, step_backup_dir: Path
    ) -> Dict[str, str]:
        """
        Identifies potential file paths in a command and backs them up.
        Returns a map of original file paths to their backup locations.
        """
        backup_map = {}
        potential_paths = re.findall(
            "[\\w\\./-]+\\.[\\w]+|[\\w\\./-]+/[\\w\\./-]*", command
        )
        for part in potential_paths:
            full_path_str = str(self.project_root / part)
            if full_path_str not in backup_map:
                backup_info = self._backup_file(part, step_backup_dir)
                if backup_info:
                    backup_map[backup_info["original"]] = backup_info["backup"]
        return backup_map

    def _rollback_step(self, backup_dir: Path):
        """Restores all files from the main backup directory."""
        log(
            "SafeExecutor",
            "A step failed. Reverting all changes for this plan...",
            level="warning",
        )
        try:
            if backup_dir.exists():
                shutil.copytree(backup_dir, self.project_root, dirs_exist_ok=True)
                log(
                    "SafeExecutor",
                    f"Rollback complete from backup: {backup_dir}",
                    level="warning",
                )
        except Exception as e:
            log("SafeExecutor", f"CRITICAL: Rollback failed: {e}", level="error")

    def run_non_interactive_plan(self, commands: List[str]) -> List[Dict[str, Any]]:
        """
        Executes a list of shell commands non-interactively.
        If any command fails, it rolls back all changes made during the plan.
        """
        execution_log = []
        if self.main_backup_dir.exists():
            shutil.rmtree(self.main_backup_dir)
        for i, command in enumerate(commands):
            step_backup_dir = self.main_backup_dir / f"step_{i}"
            step_log = {"command": command, "success": False, "output": ""}
            try:
                self._identify_and_backup_targets(command, step_backup_dir)
                result = subprocess.run(
                    command,
                    shell=True,
                    capture_output=True,
                    text=True,
                    cwd=self.project_root,
                    check=True,
                )
                step_log["success"] = True
                step_log["output"] = result.stdout
            except subprocess.CalledProcessError as e:
                step_log["output"] = e.stderr
                self._rollback_step(self.main_backup_dir)
                execution_log.append(step_log)
                return execution_log
            except Exception as e:
                step_log["output"] = str(e)
                self._rollback_step(self.main_backup_dir)
                execution_log.append(step_log)
                return execution_log
            execution_log.append(step_log)
        shutil.rmtree(self.main_backup_dir)
        return execution_log
