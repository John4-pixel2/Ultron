"""
A diagnostic script to find a hanging test file by running each test file individually.
"""

import os
import subprocess
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).parent.parent.resolve()


def run_single_test(file_path: Path, timeout: int) -> bool:
    """Runs a single pytest file with a timeout."""
    command = [sys.executable, "-m", "pytest", str(file_path)]
    print(f"--- 🧪 Testing: {file_path.relative_to(PROJECT_ROOT)} ---", flush=True)
    try:
        result = subprocess.run(
            command, capture_output=True, text=True, timeout=timeout, cwd=PROJECT_ROOT
        )
        if result.returncode == 0:
            print(f"    ✅ OK: Completed successfully.", flush=True)
            return True
        else:
            print(f"    ⚠️  OK: Completed with test failures.", flush=True)
            return True
    except subprocess.TimeoutExpired:
        print("\n" + "!" * 60)
        print(
            f"🔴 HANG DETECTED: The test file below caused a timeout after {timeout} seconds."
        )
        print(f"   ==> {file_path.relative_to(PROJECT_ROOT)}")
        print("!" * 60)
        return False
    except Exception as e:
        print(f"    ❌ ERROR: An unexpected error occurred: {e}", flush=True)
        return False


def find_hanging_test():
    """Finds the test file that causes a hang."""
    print("--- 🔬 Starting Test Isolation Diagnosis ---")
    tests_dir = PROJECT_ROOT / "tests" / "unit"
    test_files = sorted(list(tests_dir.rglob("test_*.py")))
    if not test_files:
        print("No test files found in tests/unit/")
        return
    print(f"Found {len(test_files)} test files to check.")
    for test_file in test_files:
        if not run_single_test(test_file, timeout=15):
            print(
                "\nDiagnosis complete. The file listed above is the cause of the deadlock."
            )
            break
    else:
        print("\n✅ Diagnosis complete. No hanging tests were detected.")


if __name__ == "__main__":
    find_hanging_test()
