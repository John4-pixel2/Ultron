import os
import subprocess
import sys
from typing import Dict


class SelfHealing:
    """Handles automatic fixing of common test and environment issues."""

    @staticmethod
    def install_missing_dependencies() -> bool:
        """Install missing dependencies based on import errors."""
        missing = set()
        try:
            import aiohttp
        except ImportError:
            missing.add("aiohttp")
        try:
            import pytest_mock
        except ImportError:
            missing.add("pytest-mock")
        try:
            import pytest_asyncio
        except ImportError:
            missing.add("pytest-asyncio")
        if not missing:
            return True
        print(f"🛠️  Installing missing dependencies: {", ".join(missing)}")
        try:
            subprocess.check_call(
                [sys.executable, "-m", "pip", "install"] + list(missing)
            )
            print("✅ Dependencies installed successfully")
            return True
        except subprocess.CalledProcessError:
            print("❌ Failed to install dependencies")
            return False

    @staticmethod
    def fix_import_errors() -> Dict[str, bool]:
        """Fix common import errors in the codebase."""
        fixes = {}
        test_file = "tests/unit/test_ai_client_fixed.py"
        if os.path.exists(test_file):
            with open(test_file, "r+") as f:
                content = f.read()
                if "import time" not in content:
                    content = "import time\n" + content
                    f.seek(0)
                    f.write(content)
                    f.truncate()
                    fixes[test_file] = True
        return fixes

    @staticmethod
    def check_environment_vars() -> None:
        """Check and report on required environment variables."""
        required_vars = {
            "BANK_QWEN_API_KEY": "Qwen API key for AI services",
            "OPENROUTER_API_KEY": "OpenRouter API key for model access",
        }
        missing = []
        for var, desc in required_vars.items():
            if var not in os.environ:
                missing.append(f"{var}: {desc}")
        if missing:
            print("\n⚠️  Missing required environment variables:")
            for var in missing:
                print(f"  - {var}")
            print("\nPlease set these variables in your environment or .env file")
