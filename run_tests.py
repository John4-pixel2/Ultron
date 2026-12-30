"""
Test runner for the Supabase integration tests.

Usage:
    python run_tests.py [unit|integration|all] [--verbose]
"""

import argparse
import sys
import unittest
from pathlib import Path

PROJECT_ROOT = Path(__file__).parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))


def run_tests(test_type="all", verbose=False):
    """Run the specified test suite."""
    test_loader = unittest.TestLoader()
    test_suite = unittest.TestSuite()
    if test_type in ("unit", "all"):
        unit_tests = test_loader.discover(
            "tests/unit", pattern="test_*.py", top_level_dir=str(PROJECT_ROOT)
        )
        test_suite.addTest(unit_tests)
    if test_type in ("integration", "all"):
        integration_tests = test_loader.discover(
            "tests/integration", pattern="test_*.py", top_level_dir=str(PROJECT_ROOT)
        )
        test_suite.addTest(integration_tests)
    verbosity = 2 if verbose else 1
    runner = unittest.TextTestRunner(verbosity=verbosity)
    result = runner.run(test_suite)
    return 0 if result.wasSuccessful() else 1


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Run Supabase integration tests")
    parser.add_argument(
        "test_type",
        nargs="?",
        default="all",
        choices=["unit", "integration", "all"],
        help="Type of tests to run (default: all)",
    )
    parser.add_argument(
        "--verbose", "-v", action="store_true", help="Enable verbose output"
    )
    args = parser.parse_args()
    from dotenv import load_dotenv

    env_path = PROJECT_ROOT / ".sandbox" / ".env"
    if env_path.exists():
        load_dotenv(env_path)
    sys.exit(run_tests(args.test_type, args.verbose))
