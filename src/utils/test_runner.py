"""
Shared Test Execution Utilities

This module provides a standardized way to run pytest from within the application,
capturing results in a structured format. It is now upgraded to use the
AQUAL Safe Command Executor.
"""

import sys
from typing import Dict

from src.utils.command_executor import run_command


def run_tests_in_sandbox(test_target: str = "tests/") -> Dict:
    """
    Runs the project's test suite using the AQUAL Safe Executor.

    Args:
        test_target: The specific directory or file to test (e.g., "tests/unit/").

    Returns:
        A dictionary containing the test results.
    """
    print(f"📦 Delegating test run to Safe Executor for target: {test_target}")
    command = [sys.executable, "-m", "pytest", test_target]
    result = run_command(command, timeout=300, process_description="Running test suite")
    failures = []
    if not result["success"]:
        full_output = result.get("output", "") + result.get("error_output", "")
        for line in full_output.splitlines():
            if line.startswith("FAILED tests/"):
                try:
                    test_name = line.split("::")[1].strip()
                except IndexError:
                    test_name = line
                failures.append({"test_name": test_name, "details": full_output})
    return {
        "passed": result["success"],
        "output": result.get("output", ""),
        "error_output": result.get("error_output", ""),
        "failures": failures,
        "returncode": result["returncode"],
    }
