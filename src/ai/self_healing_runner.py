import os
import subprocess
import sys
from typing import Any, Dict

from src.ai.self_healing import SelfHealing


class SelfHealingTestRunner:
    """Test runner with self-healing capabilities."""

    def __init__(self):
        self.healer = SelfHealing()

    def run_tests(self) -> Dict[str, Any]:
        """Run tests with self-healing capabilities."""
        print("🔄 Running pre-test health check...")
        if not self.healer.install_missing_dependencies():
            return {
                "success": False,
                "message": "Failed to install required dependencies",
            }
        fixes = self.healer.fix_import_errors()
        if fixes:
            print(f"✅ Applied {len(fixes)} fixes to test files")
        self.healer.check_environment_vars()
        print("\n🚀 Running tests...")
        try:
            result = subprocess.run(
                [sys.executable, "-m", "pytest", "tests/", "-v", "--cov=."],
                capture_output=True,
                text=True,
            )
            print(result.stdout)
            if result.stderr:
                print("Errors:", result.stderr)
            return {
                "success": result.returncode == 0,
                "returncode": result.returncode,
                "output": result.stdout,
                "error": result.stderr,
            }
        except Exception as e:
            return {"success": False, "error": str(e)}


if __name__ == "__main__":
    runner = SelfHealingTestRunner()
    result = runner.run_tests()
    sys.exit(0 if result["success"] else 1)
