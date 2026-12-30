import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).parent.parent.resolve()
sys.path.insert(0, str(PROJECT_ROOT))
from src.utils.test_runner import run_tests_in_sandbox


def main():
    print("--- Verifying Code Analyzer ---")
    result = run_tests_in_sandbox("tests/unit/ai/test_code_analyzer.py")
    if result["passed"]:
        print("✅ All tests passed!")
        print(result["output"])
    else:
        print("❌ Tests failed!")
        print(result["output"])
        sys.exit(1)


if __name__ == "__main__":
    main()
