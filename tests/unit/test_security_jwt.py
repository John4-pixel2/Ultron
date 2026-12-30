"""Security hardening tests: mandatory JWT secret and swarm execute permission."""

import inspect
import os
import sys
import unittest
from datetime import datetime
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.core.security_enhancement import (  # noqa: E402
    JWTManager,
    Permission,
    Role,
    SecurityEnhancementSystem,
    User,
)


def _user(role: Role, permissions: list[Permission]) -> User:
    return User(
        id="u1",
        username="tester",
        email="t@example.com",
        role=role,
        permissions=permissions,
        created_at=datetime.now().isoformat(),
    )


class JWTSecretRequirementTests(unittest.TestCase):
    def test_missing_secret_is_rejected(self):
        with mock.patch.dict(os.environ, {"JWT_SECRET": ""}, clear=False):
            with self.assertRaises(RuntimeError):
                JWTManager()
            with self.assertRaises(RuntimeError):
                SecurityEnhancementSystem()

    def test_short_secret_is_rejected(self):
        with self.assertRaises(RuntimeError):
            JWTManager(secret_key="short")

    def test_valid_secret_roundtrip(self):
        manager = JWTManager(secret_key="unit-test-secret-0123456789")
        token = manager.create_access_token(
            _user(Role.DEVELOPER, [Permission.READ, Permission.EXECUTE])
        )
        result = manager.verify_token(token)
        self.assertTrue(result["valid"])
        self.assertEqual(result["payload"]["role"], Role.DEVELOPER.value)

    def test_secret_from_environment(self):
        with mock.patch.dict(os.environ, {"JWT_SECRET": "env-test-secret-0123456789"}):
            manager = JWTManager()
        self.assertEqual(manager.secret_key, "env-test-secret-0123456789")


class SwarmExecutePermissionTests(unittest.TestCase):
    def test_execute_endpoint_requires_execute_permission(self):
        try:
            import src.api.master_sommelier_api as api
        except Exception as exc:  # fastapi not installed in some venvs
            self.skipTest(f"API import unavailable: {exc}")
        source = inspect.getsource(api.execute_swarm)
        self.assertIn("Permission.EXECUTE", source)
        self.assertIn("403", source)


if __name__ == "__main__":
    unittest.main()
