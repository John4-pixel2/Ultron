from __future__ import annotations

import json
import sys
import tempfile
import time
import unittest
from pathlib import Path
from unittest import mock

OPERATOR_DIR = Path(__file__).resolve().parents[1]
if str(OPERATOR_DIR) not in sys.path:
    sys.path.insert(0, str(OPERATOR_DIR))

from core import confirm  # noqa: E402
from core.telegram_bot import TelegramBot  # noqa: E402
from core.tool_audit import ToolAuditLog, verify_chain  # noqa: E402
from core.tool_policy import (  # noqa: E402
    ALLOW,
    CONFIRM,
    DENY,
    ToolPolicyGate,
    evaluate_policy,
)
import main  # noqa: E402


def _wait_for(predicate, timeout: float = 2.0) -> bool:
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        if predicate():
            return True
        time.sleep(0.02)
    return predicate()


class ToolPolicyTests(unittest.TestCase):
    def tearDown(self):
        confirm.resolve(False)
        confirm.bind(None, None, None)

    def _gate(self, tmp: str) -> tuple[ToolPolicyGate, Path]:
        path = Path(tmp) / "tool_audit.jsonl"
        return ToolPolicyGate(audit=ToolAuditLog(path)), path

    def _entries(self, path: Path) -> list[dict]:
        if not path.exists():
            return []
        return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]

    def test_policy_classification_covers_allow_confirm_and_deny(self):
        self.assertEqual(evaluate_policy("web_search", {"query": "x"}).action, ALLOW)
        self.assertEqual(evaluate_policy("file_controller", {"action": "list"}).action, ALLOW)
        self.assertEqual(evaluate_policy("purge_protocol", {"action": "scan"}).action, ALLOW)
        self.assertEqual(evaluate_policy("code_helper", {"action": "explain"}).action, ALLOW)
        self.assertEqual(evaluate_policy("git_sentinel", {"action": "status"}).action, ALLOW)
        self.assertEqual(evaluate_policy("computer_settings", {"action": "restart"}).action, ALLOW)
        self.assertIn("self-gated", evaluate_policy("computer_settings", {"action": "restart"}).reason)
        self.assertEqual(evaluate_policy("sommelier_approval", {"action": "approve"}).action, ALLOW)

        for name, args in [
            ("file_controller", {"action": "delete"}),
            ("file_controller", {"action": "write"}),
            ("purge_protocol", {"action": "purge"}),
            ("code_helper", {"action": "run"}),
            ("file_processor", {"action": "run"}),
            ("git_sentinel", {"action": "push"}),
            ("process_manager", {"action": "kill"}),
            ("android_bridge", {"action": "shell"}),
            ("desktop_control", {"action": "clean"}),
            ("unknown_plugin", {}),
            ("system_command", {"command": "echo hi"}),
            ("shutdown_jarvis", {}),
            ("self_evolution", {"tool_name": "new_tool"}),
            ("send_message", {"message": "hi"}),
            ("dev_agent", {"description": "build"}),
            ("sommelier_swarm", {"command": "/swarm test"}),
        ]:
            decision = evaluate_policy(name, args)
            self.assertEqual(decision.action, CONFIRM, f"{name} {args}")
            self.assertTrue(decision.title)
            self.assertTrue(decision.detail)

        for command in [
            "rm -rf /",
            "sudo rm -rf /*",
            "rm -rf --no-preserve-root /",
            "rm -rf ~",
            ":(){ :|:& };:",
            "mkfs.ext4 /dev/sda1",
            "dd if=/dev/zero of=/dev/sda",
            "format c:",
        ]:
            self.assertEqual(evaluate_policy("system_command", {"command": command}).action,
                             DENY, command)

    def test_deny_never_calls_handler_and_is_audited(self):
        called = []
        with tempfile.TemporaryDirectory() as tmp:
            gate, path = self._gate(tmp)
            result = gate.dispatch(
                "system_command",
                {"command": "rm -rf /"},
                lambda: called.append(True) or "ran",
                source="telegram",
            )
            self.assertIn("Blocked by policy", result)
            self.assertEqual(called, [])
            entries = self._entries(path)
            self.assertEqual(len(entries), 1)
            self.assertEqual(entries[0]["kind"], "policy")
            self.assertEqual(entries[0]["status"], "deny")
            self.assertEqual(entries[0]["params"]["source"], "telegram")
            ok, message = verify_chain(path)
            self.assertTrue(ok, message)

    def test_confirm_waits_for_human_and_executes_only_after_accept(self):
        shown: list[tuple[str, str]] = []
        hidden = []
        confirm.bind(
            lambda title, detail: shown.append((title, detail)),
            lambda: hidden.append(True),
            lambda *_: None,
        )
        called = []
        with tempfile.TemporaryDirectory() as tmp:
            gate, path = self._gate(tmp)
            result = gate.dispatch(
                "file_controller",
                {"action": "delete", "path": "desktop", "name": "x.txt"},
                lambda: called.append("x") or "deleted",
            )
            self.assertTrue(result.startswith("[CONFIRMATION_PENDING]"))
            self.assertEqual(called, [])
            self.assertEqual(len(shown), 1)
            self.assertIn("delete", shown[0][1])

            self.assertEqual([e["status"] for e in self._entries(path)], ["confirm_requested"])

            confirm.resolve(True)
            self.assertTrue(_wait_for(lambda: called == ["x"]))
            self.assertTrue(_wait_for(
                lambda: "confirmed_ok" in [e["status"] for e in self._entries(path)]
            ))
            self.assertEqual(
                [e["status"] for e in self._entries(path)],
                ["confirm_requested", "confirmed_ok"],
            )
            self.assertTrue(hidden)
            ok, message = verify_chain(path)
            self.assertTrue(ok, message)

    def test_cancel_does_not_call_handler(self):
        confirm.bind(lambda *_: None, lambda: None, lambda *_: None)
        called = []
        with tempfile.TemporaryDirectory() as tmp:
            gate, path = self._gate(tmp)
            gate.dispatch(
                "file_controller",
                {"action": "delete", "name": "x.txt"},
                lambda: called.append(True) or "deleted",
            )
            confirm.resolve(False)
            time.sleep(0.1)
            self.assertEqual(called, [])
            self.assertEqual([e["status"] for e in self._entries(path)], ["confirm_requested"])

    def test_second_confirmation_is_rejected_as_busy(self):
        confirm.bind(lambda *_: None, lambda: None, lambda *_: None)
        called = []
        with tempfile.TemporaryDirectory() as tmp:
            gate, path = self._gate(tmp)
            first = gate.dispatch(
                "file_controller",
                {"action": "delete", "name": "a.txt"},
                lambda: called.append("first") or "deleted",
            )
            second = gate.dispatch(
                "purge_protocol",
                {"action": "purge"},
                lambda: called.append("second") or "purged",
            )
            self.assertTrue(first.startswith("[CONFIRMATION_PENDING]"))
            self.assertIn("already a confirmation", second)
            self.assertEqual(called, [])
            self.assertEqual(
                [e["status"] for e in self._entries(path)],
                ["confirm_requested", "confirm_busy"],
            )
            confirm.resolve(False)

    def test_headless_interface_refuses_confirmation(self):
        confirm.bind(None, None, None)
        called = []
        with tempfile.TemporaryDirectory() as tmp:
            gate, path = self._gate(tmp)
            result = gate.dispatch(
                "file_controller",
                {"action": "delete", "name": "x.txt"},
                lambda: called.append(True) or "deleted",
            )
            self.assertIn("cannot confirm", result)
            self.assertEqual(called, [])
            self.assertEqual([e["status"] for e in self._entries(path)], ["confirm_unavailable"])
            ok, message = verify_chain(path)
            self.assertTrue(ok, message)

    def test_safe_tool_runs_and_records_source(self):
        called = []
        with tempfile.TemporaryDirectory() as tmp:
            gate, path = self._gate(tmp)
            result = gate.dispatch(
                "web_search",
                {"query": "wine"},
                lambda: called.append(True) or "result",
                source="telegram",
            )
            self.assertEqual(result, "result")
            self.assertEqual(called, [True])
            entries = self._entries(path)
            self.assertEqual(entries[0]["status"], "allow")
            self.assertEqual(entries[0]["params"]["source"], "telegram")
            ok, message = verify_chain(path)
            self.assertTrue(ok, message)

    def test_live_precheck_parks_confirm_and_runs_callback_after_accept(self):
        confirm.bind(lambda *_: None, lambda: None, lambda *_: None)
        called = []
        with tempfile.TemporaryDirectory() as tmp:
            gate, path = self._gate(tmp)
            allowed, message = gate.precheck("web_search", {"query": "x"}, source="live")
            self.assertTrue(allowed)
            self.assertEqual(message, "")

            allowed, message = gate.precheck(
                "self_evolution",
                {"tool_name": "new_tool"},
                source="live",
                confirmed_run=lambda: called.append(True) or "installed",
            )
            self.assertFalse(allowed)
            self.assertTrue(message.startswith("[CONFIRMATION_PENDING]"))
            self.assertEqual(called, [])

            confirm.resolve(True)
            self.assertTrue(_wait_for(lambda: called == [True]))
            self.assertTrue(_wait_for(
                lambda: len(self._entries(path)) == 3
            ))
            self.assertEqual(
                [e["status"] for e in self._entries(path)],
                ["allow", "confirm_requested", "confirmed_ok"],
            )

    def test_main_sync_dispatch_is_gated_and_labels_remote_source(self):
        with tempfile.TemporaryDirectory() as tmp:
            gate, path = self._gate(tmp)
            fake = object.__new__(main.JarvisLive)
            fake._policy_gate = gate

            denied = main.JarvisLive._execute_tool_sync(
                fake,
                "system_command",
                {"command": "rm -rf /"},
                source="telegram",
            )
            self.assertIn("Blocked by policy", denied)

            confirm.bind(lambda *_: None, lambda: None, lambda *_: None)
            parked = main.JarvisLive._execute_tool_sync(
                fake,
                "purge",
                {"action": "purge"},
                source="dashboard",
            )
            self.assertTrue(parked.startswith("[CONFIRMATION_PENDING]"))
            confirm.resolve(False)

            entries = self._entries(path)
            self.assertEqual([e["status"] for e in entries], ["deny", "confirm_requested"])
            self.assertEqual(entries[0]["params"]["source"], "telegram")
            self.assertEqual(entries[1]["params"]["source"], "dashboard")
            ok, message = verify_chain(path)
            self.assertTrue(ok, message)

    def test_telegram_direct_slash_commands_use_central_tool_runner(self):
        calls = []
        bot = TelegramBot(
            "token",
            "123",
            tool_runner=lambda name, args: calls.append((name, args)) or "pending",
        )
        msg = {"chat": {"id": 123, "first_name": "Boss"}}
        with mock.patch.object(bot, "send_message"):
            bot._handle_message({**msg, "text": "/purge"})
            bot._handle_message({**msg, "text": "/protocol code"})
            bot._handle_message({**msg, "text": "/lock"})

        self.assertEqual([c[0] for c in calls],
                         ["purge_protocol", "macro_protocol", "computer_settings"])
        self.assertEqual(calls[0][1]["action"], "purge")
        self.assertTrue(calls[0][1]["recycle_bin"])
        self.assertEqual(calls[1][1]["action"], "run")
        self.assertEqual(calls[1][1]["protocol_name"], "code")
        self.assertEqual(calls[2][1]["action"], "lock_screen")


if __name__ == "__main__":
    unittest.main()
