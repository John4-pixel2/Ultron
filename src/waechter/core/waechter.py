from pathlib import Path

from .context import ProjectContext
from .test_runner import TestRunner


class Waechter:

    def __init__(self):
        print("Initializing Wächter...")
        self.test_runner = TestRunner()
        self.context = ProjectContext()

    def run_tests(self, path="."):
        """Run tests and return detailed results."""
        print(f"🔍 Analyzing test directory: {path}")
        test_files = self._find_test_files(path)
        if not test_files:
            print("⚠️  No test files found!")
            return {
                "passed": 0,
                "failed": 0,
                "errors": 0,
                "test_files": 0,
                "output": "No test files found",
            }
        print(f"🚀 Found {len(test_files)} test files")
        return self.test_runner.run_tests(test_files)

    def _find_test_files(self, path):
        """Find all test files in the given path."""
        path = Path(path)
        test_files = []
        if path.is_file() and path.suffix == ".py":
            return [str(path.absolute())]
        test_patterns = ["test_*.py", "*_test.py"]
        if path.is_dir():
            for pattern in test_patterns:
                test_files.extend(
                    [
                        str(p.absolute())
                        for p in path.rglob(pattern)
                        if p.is_file()
                        and p.suffix == ".py"
                        and (not any((part.startswith(".") for part in p.parts)))
                    ]
                )
        else:
            test_files.extend(
                [
                    str(p.absolute())
                    for p in path.parent.glob(path.name)
                    if p.is_file()
                    and p.suffix == ".py"
                    and (not any((part.startswith(".") for part in p.parts)))
                ]
            )
        seen = set()
        return [f for f in test_files if not (f in seen or seen.add(f))]
