"""
Utilities for running tests in isolated, sandboxed environments.
"""

import subprocess
import sys
import tempfile
from pathlib import Path


def run_tests_in_multi_file_sandbox(files: dict[str, str]) -> bool:
    """
    Creates a temporary directory, writes multiple files to it, and runs pytest.

    Args:
        files: A dictionary where keys are relative file paths (e.g., "src/main.py", "tests/test_main.py")
               and values are the file contents.

    Returns:
        True if pytest passes, False otherwise.
    """
    with tempfile.TemporaryDirectory() as temp_dir:
        temp_path = Path(temp_dir)
        for relative_path, content in files.items():
            full_path = temp_path / relative_path
            full_path.parent.mkdir(parents=True, exist_ok=True)
            with open(full_path, "w", encoding="utf-8") as f:
                f.write(content)
        try:
            result = subprocess.run(
                [sys.executable, "-m", "pytest"],
                cwd=temp_dir,
                check=True,
                capture_output=True,
                text=True,
            )
            print(f"✅ Sandbox Test Passed:\n{result.stdout}")
            return True
        except subprocess.CalledProcessError as e:
            print(f"❌ Sandbox Test FAILED:\n{e.stdout}\n{e.stderr}")
            return False
