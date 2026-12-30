"""
Test Coverage Agent for automatically monitoring and improving test coverage.
"""

import ast
import os
import subprocess
import sys
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List, Optional, Set, Tuple

import coverage
from watchdog.events import FileSystemEventHandler
from watchdog.observers import Observer


@dataclass
class CoverageStats:
    """Test coverage statistics for a file."""

    filename: str
    statements: int = 0
    missing: int = 0
    excluded: int = 0
    covered: int = 0
    percent_covered: float = 0.0


@dataclass
class TestCoverageAgent:
    """Agent for monitoring and improving test coverage."""

    root_dir: Path
    test_dir: Path = field(init=False)
    coverage_file: Path = field(init=False)
    min_coverage: float = 80.0

    def __post_init__(self):
        self.root_dir = Path(self.root_dir).resolve()
        self.test_dir = self.root_dir / "tests"
        self.coverage_file = self.root_dir / ".coverage"
        self.test_dir.mkdir(exist_ok=True)

    def run_tests_with_coverage(self) -> Dict[str, CoverageStats]:
        """Run tests with coverage and return the results."""
        cmd = [
            sys.executable,
            "-m",
            "pytest",
            "--cov=src",
            "--cov-report=term-missing",
            "--cov-report=json:coverage.json",
            str(self.test_dir),
        ]
        try:
            subprocess.run(cmd, check=True, cwd=str(self.root_dir))
        except subprocess.CalledProcessError:
            pass
        return self._parse_coverage_report()

    def _parse_coverage_report(self) -> Dict[str, CoverageStats]:
        """Parse the coverage report and return statistics."""
        if not (self.root_dir / "coverage.json").exists():
            return {}
        import json

        with open(self.root_dir / "coverage.json") as f:
            data = json.load(f)
        stats = {}
        for filename, file_data in data["files"].items():
            if not filename.startswith(str(self.root_dir)):
                continue
            rel_path = str(Path(filename).relative_to(self.root_dir))
            missing = len(file_data["missing_lines"])
            excluded = len(file_data.get("excluded_lines", []))
            statements = file_data["summary"]["num_statements"]
            covered = statements - missing - excluded
            percent = file_data["summary"]["percent_covered"]
            stats[rel_path] = CoverageStats(
                filename=rel_path,
                statements=statements,
                missing=missing,
                excluded=excluded,
                covered=covered,
                percent_covered=percent,
            )
        return stats

    def generate_test(self, filepath: Path) -> Optional[Path]:
        """Generate a test for the given file."""
        rel_path = filepath.relative_to(self.root_dir)
        test_path = self.test_dir / f"test_{rel_path.name}"
        if test_path.exists():
            return None
        test_path.parent.mkdir(parents=True, exist_ok=True)
        test_content = f'''"""Tests for {rel_path}"""\nimport unittest\nfrom pathlib import Path\nimport sys\nimport importlib\n\n# Add the root directory to the path\nROOT_DIR = Path(__file__).parent.parent\nif str(ROOT_DIR) not in sys.path:\n    sys.path.insert(0, str(ROOT_DIR))\n\n# Import the module to test\nmodule_path = '.'.join(rel_path.parts[:-1]) + '.' + filepath.stem\nmodule = importlib.import_module(module_path)\n\nclass Test{filepath.stem.capitalize()}(unittest.TestCase):\n    """Tests for {rel_path}"""\n\n    def setUp(self):\n        """Set up test fixtures."""\n        pass\n\n    def test_example(self):\n        """Example test case."""\n        # TODO: Add actual test cases based on the module's functionality\n        self.assertTrue(True)\n\nif __name__ == '__main__':\n    unittest.main()\n'''
        with open(test_path, "w") as f:
            f.write(test_content)
        return test_path

    def watch_for_changes(self):
        """Watch for file changes and run tests when files are modified."""

        class ChangeHandler(FileSystemEventHandler):

            def __init__(self, agent):
                self.agent = agent
                self.last_run = 0

            def on_modified(self, event):
                if time.time() - self.last_run < 1:
                    return
                if event.src_path.endswith(".py") and (
                    not event.src_path.endswith("__pycache__")
                ):
                    print(f"\n\nDetected changes in {event.src_path}")
                    print("Running tests...")
                    self.agent.run_tests_with_coverage()
                    self.last_run = time.time()

        event_handler = ChangeHandler(self)
        observer = Observer()
        observer.schedule(event_handler, str(self.root_dir), recursive=True)
        observer.start()
        try:
            print(f"Watching for changes in {self.root_dir}...")
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            observer.stop()
        observer.join()


def main():
    """Run the test coverage agent."""
    import argparse

    parser = argparse.ArgumentParser(description="Test Coverage Agent")
    parser.add_argument("--watch", action="store_true", help="Watch for file changes")
    parser.add_argument(
        "--min-coverage",
        type=float,
        default=80.0,
        help="Minimum acceptable coverage percentage",
    )
    args = parser.parse_args()
    agent = TestCoverageAgent(Path.cwd())
    agent.min_coverage = args.min_coverage
    if args.watch:
        agent.watch_for_changes()
    else:
        agent.run_tests_with_coverage()


if __name__ == "__main__":
    main()
