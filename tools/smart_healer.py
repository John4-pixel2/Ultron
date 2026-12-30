import asyncio
import importlib
import logging


class SmartHealer:
    def __init__(self, timeout_seconds=30):
        self.timeout_seconds = timeout_seconds
        self.logger = logging.getLogger("SmartHealer")

    async def safe_system_startup(self, required_modules):
        """Checks if required modules are available before starting operations."""
        print(f"🛡️ Smart Healer: Verifying {len(required_modules)} critical modules...")
        missing = []
        for module in required_modules:
            try:
                importlib.import_module(module)
            except ImportError:
                missing.append(module)

        if missing:
            print(f"⚠️ Smart Healer Alert: Missing modules: {missing}")
            return False
        print("✅ Smart Healer: System integrity verified.")
        return True

    async def execute_with_timeout(self, coro, timeout=None):
        """Executes a coroutine with timeout protection."""
        if timeout is None:
            timeout = self.timeout_seconds

        try:
            result = await asyncio.wait_for(coro, timeout=timeout)
            return True, result
        except asyncio.TimeoutError:
            print(
                f"⏱️ Smart Healer: Operation timed out after {timeout}s - Intervening..."
            )
            return False, None
        except Exception as e:
            print(f"❌ Smart Healer: Operation failed with error: {e}")
            return False, None
