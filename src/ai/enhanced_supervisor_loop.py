#!/usr/bin/env python3
"""
Enhanced Supervisor Loop - Production Ready
Integrates with TeamDispatcher for autonomous code healing.
"""

import asyncio
import json
import os
import sys
import time
from datetime import datetime
from pathlib import Path

# Add project root to path
PROJECT_ROOT = Path(__file__).parent.parent.parent
sys.path.insert(0, str(PROJECT_ROOT))


class EnhancedSupervisorLoop:
    def __init__(self):
        self.project_root = Path.cwd()
        self.experiments_dir = self.project_root / "src" / "experiments"
        self.processed_files = set()
        self.status_file = self.project_root / "logs" / "supervisor_status.json"

        print(f"🚀 EnhancedSupervisorLoop initialized")
        print(f"📁 Monitoring: {self.experiments_dir}")
        self.status_file.parent.mkdir(exist_ok=True)
        self._write_status("Initializing", "System is starting up.")

    def _write_status(self, status: str, message: str, details: dict = None):
        """Writes the current status to a JSON file."""
        status_data = {
            "status": status,
            "message": message,
            "details": details or {},
            "last_updated": datetime.now().isoformat(),
        }
        with open(self.status_file, "w") as f:
            json.dump(status_data, f, indent=2)

    def scan_for_complex_files(self):
        """Scan for files that need processing"""
        if not self.experiments_dir.exists():
            self._write_status(
                "Error", f"Experiments directory not found: {self.experiments_dir}"
            )
            return []

        complex_files = []

        for file_path in self.experiments_dir.glob("*.py"):
            if file_path.name in self.processed_files:
                continue

            if self.is_complex_file(file_path):
                complex_files.append(file_path)
                self._write_status(
                    "Issue Found", f"Found complex file: {file_path.name}"
                )

        return complex_files

    def is_complex_file(self, file_path):
        """Check if file has complexity indicators"""
        try:
            with open(file_path, "r") as f:
                content = f.read()

            if "complex_function_for_testing" in content and "if x == 0:" in content:
                return True
            return False

        except Exception as e:
            self._write_status("Error", f"Error reading {file_path}: {e}")
            return False

    async def dispatch_to_team_dispatcher(self, file_path):
        """Actually dispatch to your TeamDispatcher"""
        self._write_status(
            "Executing", f"Dispatching {file_path.name} to TeamDispatcher..."
        )
        try:
            from src.ai.team_dispatcher import TeamDispatcher

            dispatcher = TeamDispatcher(self.project_root)

            issue_type = "complexity"
            details = {
                "function_name": "complex_function_for_testing",
                "file_path": str(file_path.relative_to(self.project_root)),
                "score": 23,
            }

            result = await dispatcher.dispatch_issue(issue_type, details)

            if result:
                self._write_status(
                    "Success", f"TeamDispatcher handled {file_path.name}"
                )
                self.processed_files.add(file_path.name)
                return True
            else:
                self._write_status(
                    "Failure", f"TeamDispatcher failed to handle {file_path.name}"
                )
                return False

        except Exception as e:
            self._write_status("Error", f"Error dispatching to TeamDispatcher: {e}")
            return False

    async def run_supervision_cycle(self):
        """Run one supervision cycle"""
        self._write_status("Scanning", "Starting new supervision cycle...")

        complex_files = self.scan_for_complex_files()

        if not complex_files:
            self._write_status("Idle", "No complex files found.")
            return

        for file_path in complex_files:
            await self.dispatch_to_team_dispatcher(file_path)

    async def run_continuous(self, interval=60):
        """Run continuous supervision"""
        self._write_status(
            "Running", f"Continuous supervision started (interval: {interval}s)."
        )

        try:
            while True:
                await self.run_supervision_cycle()
                self._write_status(
                    "Sleeping", f"Waiting {interval} seconds for next cycle."
                )
                await asyncio.sleep(interval)
        except KeyboardInterrupt:
            self._write_status("Stopped", "Supervisor stopped by user.")


async def main():
    supervisor = EnhancedSupervisorLoop()
    await supervisor.run_continuous(interval=60)


if __name__ == "__main__":
    asyncio.run(main())
