"""Tests for advisor context allowlist/redaction and config file permissions."""

import os
import stat
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from swarm.advisor import (  # noqa: E402
    _is_context_path_allowed,
    build_advisor_context,
    redact_context_text,
)


class AdvisorContextSecurityTests(unittest.TestCase):
    def test_redacts_secrets_personal_data(self):
        text = (
            "api_key=sk-abcdef1234567890 Authorization: Bearer abcdef1234567890 "
            "mail mentor@example.com phone +49 170 1234567"
        )
        redacted = redact_context_text(text)
        self.assertNotIn("sk-abcdef1234567890", redacted)
        self.assertNotIn("abcdef1234567890", redacted)
        self.assertNotIn("mentor@example.com", redacted)
        self.assertNotIn("170 1234567", redacted)

    def test_allowlist_blocks_sensitive_and_traversal(self):
        root = Path(tempfile.mkdtemp())
        self.assertTrue(_is_context_path_allowed(root, "src/core/a.py"))
        self.assertTrue(_is_context_path_allowed(root, "RLS_AUDIT.md"))
        for rel in (
            ".env",
            "logs/x.txt",
            "data/foo.json",
            "operator_ultron/config/api_keys.json",
            "../secret.txt",
            "/etc/passwd",
            "x.bak",
        ):
            self.assertFalse(_is_context_path_allowed(root, rel), rel)

    def test_build_context_blocks_env_and_redacts(self):
        root = Path(tempfile.mkdtemp())
        item = {
            "title": "proposal",
            "description": "token=sk-abcdef1234567890",
            "changes": [
                {
                    "file_path": ".env",
                    "action": "modify",
                    "description": "edit",
                    "code_preview": "SECRET=foo",
                }
            ],
        }
        ctx = build_advisor_context(root, item)
        self.assertNotIn("sk-abcdef1234567890", ctx)
        self.assertIn("Zugriff gesperrt", ctx)


class ConfigPermissionTests(unittest.TestCase):
    def test_config_written_with_owner_only_permissions(self):
        import importlib

        config_dir = Path(tempfile.mkdtemp())
        cfg = config_dir / "api_keys.json"
        os.environ.setdefault("HOME", str(config_dir))
        try:
            import operator_ultron.memory.config_manager as cm
        except Exception:
            self.skipTest("config_manager not importable")
        old_file, old_dir = cm.CONFIG_FILE, cm.CONFIG_DIR
        try:
            cm.CONFIG_DIR = config_dir
            cm.CONFIG_FILE = cfg
            cm.save_api_keys("dummy-value-not-a-secret")
            mode = stat.S_IMODE(cfg.stat().st_mode)
            self.assertEqual(mode, 0o600)
        finally:
            cm.CONFIG_FILE, cm.CONFIG_DIR = old_file, old_dir


if __name__ == "__main__":
    unittest.main()
