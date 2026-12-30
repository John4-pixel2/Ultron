"""
Continuous test coverage monitoring and improvement tool.
"""

import json
import os
import subprocess
import sys
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List, Optional, Set, Tuple

from watchdog.events import FileSystemEventHandler
from watchdog.observers import Observer


@dataclass
class CoverageMonitor:
    """Monitors and improves test coverage."""

    root_dir: Path
    min_coverage: float = 80.0
    watch: bool = False

    def __post_init__(self):
        self.root_dir = Path(self.root_dir).resolve()
        self.test_dir = self.root_dir / "tests"
        self.coverage_file = self.root_dir / "coverage.json"

    def run_tests_with_coverage(self) -> bool:
        """Run tests with coverage and return True if successful."""
        env = os.environ.copy()
        env["PYTHONPATH"] = str(self.root_dir)
        cmd = [
            sys.executable,
            "-m",
            "pytest",
            "--cov=src",
            "--cov-report=term-missing",
            "--cov-report=json:coverage.json",
            "-p",
            "no:asyncio",
            str(self.test_dir),
        ]
        try:
            result = subprocess.run(
                cmd, cwd=str(self.root_dir), env=env, capture_output=True, text=True
            )
            if result.stdout:
                print(result.stdout)
            if result.stderr:
                print(result.stderr, file=sys.stderr)
            return result.returncode == 0
        except Exception as e:
            print(f"Error running tests: {e}", file=sys.stderr)
            return False

    def check_coverage(self) -> bool:
        """Check if test coverage meets the minimum requirement."""
        print("Running tests with coverage...")
        if not self.run_tests_with_coverage():
            print("Error: Tests failed")
            return False
        if not self.coverage_file.exists():
            print("Error: Could not generate coverage report")
            return False
        try:
            with open(self.coverage_file) as f:
                data = json.load(f)
            total_percent = data["totals"]["percent_covered"]
            print(f"\nTotal test coverage: {total_percent:.1f}%")
            if total_percent < self.min_coverage:
                print(f"Warning: Coverage is below minimum of {self.min_coverage}%")
                return False
            return True
        except Exception as e:
            print(f"Error parsing coverage report: {e}", file=sys.stderr)
            return False

    def watch_for_changes(self):
        """Watch for file changes and run tests when files are modified."""

        class ChangeHandler(FileSystemEventHandler):

            def __init__(self, monitor):
                self.monitor = monitor
                self.last_run = 0

            def on_modified(self, event):
                if time.time() - self.last_run < 1:
                    return
                if event.src_path.endswith(".py") and (
                    not event.src_path.endswith("__pycache__")
                ):
                    print(f"\n\nDetected changes in {event.src_path}")
                    print("Running tests...")
                    self.monitor.check_coverage()
                    self.last_run = time.time()

        event_handler = ChangeHandler(self)
        observer = Observer()
        observer.schedule(event_handler, str(self.root_dir), recursive=True)
        observer.start()
        try:
            print(f"Watching for changes in {self.root_dir}...")
            print("Press Ctrl+C to stop")
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            print("\nStopping...")
            observer.stop()
        observer.join()


def main():
    """Run the coverage monitor."""
    import argparse

    parser = argparse.ArgumentParser(description="Test Coverage Monitor")
    parser.add_argument("--watch", action="store_true", help="Watch for file changes")
    parser.add_argument(
        "--min-coverage",
        type=float,
        default=80.0,
        help="Minimum acceptable coverage percentage",
    )
    args = parser.parse_args()
    monitor = CoverageMonitor(root_dir=Path.cwd(), min_coverage=args.min_coverage)
    if args.watch:
        monitor.watch_for_changes()
    else:
        return 0 if monitor.check_coverage() else 1


if __name__ == "__main__":
    sys.exit(main())
