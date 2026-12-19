from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

OPERATOR_DIR = Path(__file__).resolve().parents[1]
if str(OPERATOR_DIR) not in sys.path:
    sys.path.insert(0, str(OPERATOR_DIR))

from core.action_loader import ActionRecord, ActionRegistry  # noqa: E402
from core.tool_audit import ToolAuditLog, sanitize_params, verify_chain  # noqa: E402


class ToolAuditTests(unittest.TestCase):
    def test_chain_verifies_and_detects_tampering(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "tool_audit.jsonl"
            log = ToolAuditLog(path)
            first = log.record("system_command", {"command": "echo hi"}, result="hi")
            second = log.record("file_controller", {"action": "read"}, status="ok", result="data")
            self.assertEqual(first["seq"], 1)
            self.assertEqual(second["seq"], 2)
            self.assertEqual(second["prev_hash"], first["hash"])
            ok, message = log.verify()
            self.assertTrue(ok, message)

            lines = path.read_text(encoding="utf-8").splitlines()
            rec = json.loads(lines[0])
            rec["params"]["command"] = "echo tampered"
            lines[0] = json.dumps(rec, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
            path.write_text("\n".join(lines) + "\n", encoding="utf-8")
            ok, message = verify_chain(path)
            self.assertFalse(ok)
            self.assertIn("hash mismatch", message)

    def test_records_survive_restart_with_continuous_chain(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "tool_audit.jsonl"
            ToolAuditLog(path).record("a", {})
            log = ToolAuditLog(path)
            rec = log.record("b", {})
            self.assertEqual(rec["seq"], 2)
            ok, message = log.verify()
            self.assertTrue(ok, message)

    def test_secret_values_are_redacted(self):
        params = {
            "api_key": "sk-super-secret",
            "nested": {"password": "hunter2"},
            "command": "curl -H 'Authorization: Bearer abc123' --token=xyz secret=foo",
            "question": "How does it work?",
        }
        clean = sanitize_params(params)
        dumped = json.dumps(clean)
        self.assertNotIn("sk-super-secret", dumped)
        self.assertNotIn("hunter2", dumped)
        self.assertNotIn("abc123", dumped)
        self.assertNotIn("xyz", dumped)
        self.assertNotIn("foo", dumped)
        self.assertEqual(clean["api_key"], "***")
        self.assertEqual(clean["question"], "How does it work?")

    def test_action_registry_audits_ok_and_error_and_unavailable(self):
        def ok_handler(parameters):
            return "ok-result"

        def bad_handler(parameters):
            raise RuntimeError("boom")

        records = {
            "ok": ActionRecord(name="ok", description="d", parameters={"type": "OBJECT"},
                               handler=ok_handler, valid=True),
            "bad": ActionRecord(name="bad", description="d", parameters={"type": "OBJECT"},
                                handler=bad_handler, valid=True),
        }
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "tool_audit.jsonl"
            log = ToolAuditLog(path)
            registry = ActionRegistry(records, logger=lambda *_: None, audit=log)

            self.assertEqual(registry.run("ok", {"secret": "shh"}), "ok-result")
            self.assertIn("failed", registry.run("bad", {}))
            self.assertIn("not available", registry.run("missing", {}))

            entries = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]
            self.assertEqual([e["status"] for e in entries], ["ok", "error", "unavailable"])
            self.assertEqual([e["seq"] for e in entries], [1, 2, 3])
            self.assertNotIn("shh", path.read_text(encoding="utf-8"))
            ok, message = verify_chain(path)
            self.assertTrue(ok, message)


if __name__ == "__main__":
    unittest.main()
