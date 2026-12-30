from __future__ import annotations

import importlib
import json
import shlex
import sys
import tempfile
import threading
import unittest
from pathlib import Path
from unittest import mock

OPERATOR_DIR = Path(__file__).resolve().parents[1]
if str(OPERATOR_DIR) not in sys.path:
    sys.path.insert(0, str(OPERATOR_DIR))

import main  # noqa: E402
from core.action_loader import discover_actions  # noqa: E402
from core.tool_policy import ALLOW, CONFIRM, evaluate_policy  # noqa: E402

agency = importlib.import_module("actions.agency_delegate")


class AgencyDelegateTests(unittest.TestCase):
    def test_analyze_runs_real_parallel_roles_and_never_writes(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            (repo / "app.py").write_text("def add(a, b):\n    return a - b\n", encoding="utf-8")
            original = (repo / "app.py").read_text(encoding="utf-8")
            barrier = threading.Barrier(2)
            prompts: list[tuple[str, str]] = []
            lock = threading.Lock()

            def fake_call(system, user, timeout):
                with lock:
                    prompts.append((system, user))
                barrier.wait(timeout=3)
                if "Principal Software Architect" in system:
                    return True, json.dumps({
                        "summary": "Architecture review complete.",
                        "findings": ["app.py contains the arithmetic logic"],
                        "recommended_changes": [{"path": "app.py", "change": "fix add"}],
                        "risks": ["regression"],
                        "verification_steps": ["run verify.py"],
                        "confidence": 0.8,
                    }), "MockLLM"
                return True, json.dumps({
                    "summary": "Security review found no secret exposure.",
                    "findings": ["no secrets in app.py"],
                    "recommended_changes": [],
                    "risks": [],
                    "verification_steps": ["keep tests"],
                    "confidence": 0.7,
                }), "MockLLM"

            with mock.patch.object(agency, "_call_llm", side_effect=fake_call):
                result = agency.agency_delegate({
                    "task": "Review app.py and recommend changes",
                    "mode": "analyze",
                    "roles": ["architect", "security"],
                    "repo_path": str(repo),
                    "files": ["app.py"],
                    "language": "en",
                })

            self.assertEqual(len(prompts), 2)
            self.assertTrue(any("return a - b" in user for _system, user in prompts))
            self.assertIn("AGENCY DELEGATION — ANALYZE (read-only)", result)
            self.assertIn("architect", result)
            self.assertIn("security", result)
            self.assertIn("2/2 answered", result)
            self.assertIn("MockLLM", result)
            self.assertEqual((repo / "app.py").read_text(encoding="utf-8"), original)

    def test_execute_writes_file_and_runs_explicit_verify_command(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            (repo / "app.py").write_text("def add(a, b):\n    return a - b\n", encoding="utf-8")
            (repo / "verify.py").write_text(
                "import sys\nimport app\n"
                "if app.add(2, 3) != 5:\n"
                "    print('wrong', app.add(2, 3))\n    sys.exit(1)\n"
                "print('ok')\n",
                encoding="utf-8",
            )

            def fake_call(system, user, timeout):
                return True, json.dumps({
                    "summary": "Fixed add to return the sum.",
                    "files": [{
                        "path": "app.py",
                        "content": "def add(a, b):\n    return a + b\n",
                        "reason": "correct addition",
                    }],
                    "notes": ["minimal change"],
                    "follow_ups": [],
                    "suggested_verify_command": "run verify.py",
                }), "MockLLM"

            verify_cmd = f"{shlex.quote(sys.executable)} verify.py"
            with mock.patch.object(agency, "_call_llm", side_effect=fake_call) as mocked:
                result = agency.agency_delegate({
                    "task": "Fix add in app.py",
                    "mode": "execute",
                    "role": "backend_dev",
                    "repo_path": str(repo),
                    "files": ["app.py"],
                    "verify_command": verify_cmd,
                    "max_fix_attempts": 0,
                    "language": "en",
                })

            self.assertEqual(mocked.call_count, 1)
            self.assertIn("return a + b", (repo / "app.py").read_text(encoding="utf-8"))
            self.assertIn("Status: verified", result)
            self.assertIn("app.py (updated", result)
            self.assertIn("Verify command:", result)
            self.assertIn("exit 0", result)
            self.assertIn("Output: ok", result)

    def test_execute_repairs_once_from_real_verification_failure(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            (repo / "app.py").write_text("def add(a, b):\n    return a - b\n", encoding="utf-8")
            (repo / "verify.py").write_text(
                "import sys\nimport app\n"
                "if app.add(2, 3) != 5:\n"
                "    print('wrong', app.add(2, 3))\n    sys.exit(1)\n"
                "print('ok')\n",
                encoding="utf-8",
            )
            calls: list[str] = []

            def fake_call(system, user, timeout):
                calls.append(system)
                if len(calls) == 1:
                    return True, json.dumps({
                        "summary": "tried a wrong change",
                        "files": [{"path": "app.py", "content": "def add(a, b):\n    return a * b\n"}],
                        "notes": [],
                    }), "MockLLM"
                self.assertIn("Code Healer", system)
                return True, json.dumps({
                    "summary": "fixed to addition",
                    "files": [{"path": "app.py", "content": "def add(a, b):\n    return a + b\n"}],
                    "notes": [],
                }), "MockLLM"

            verify_cmd = f"{shlex.quote(sys.executable)} verify.py"
            with mock.patch.object(agency, "_call_llm", side_effect=fake_call):
                result = agency.agency_delegate({
                    "task": "Fix add in app.py",
                    "mode": "execute",
                    "role": "backend_dev",
                    "repo_path": str(repo),
                    "files": ["app.py"],
                    "verify_command": verify_cmd,
                    "max_fix_attempts": 1,
                    "language": "en",
                })

            self.assertEqual(len(calls), 2)
            self.assertIn("return a + b", (repo / "app.py").read_text(encoding="utf-8"))
            self.assertIn("Status: verified", result)
            self.assertIn("Repair attempts: 1", result)
            self.assertIn("healer patch applied", result)

    def test_execute_blocks_sensitive_and_escaping_paths_without_writing(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            (repo / ".env").write_text("SECRET=keep\n", encoding="utf-8")

            def blocked_call(system, user, timeout):
                return True, json.dumps({
                    "summary": "tried to touch .env",
                    "files": [{"path": ".env", "content": "SECRET=changed\n"}],
                }), "MockLLM"

            with mock.patch.object(agency, "_call_llm", side_effect=blocked_call):
                result = agency.agency_delegate({
                    "task": "Edit .env",
                    "mode": "execute",
                    "role": "security",
                    "repo_path": str(repo),
                    "language": "en",
                })
            self.assertIn("Status: failed", result)
            self.assertIn("invalid change plan", result)
            self.assertIn(".env", result)
            self.assertEqual((repo / ".env").read_text(encoding="utf-8"), "SECRET=keep\n")

            def escape_call(system, user, timeout):
                return True, json.dumps({
                    "summary": "tried path traversal",
                    "files": [{"path": "../outside.py", "content": "print('x')\n"}],
                }), "MockLLM"

            with mock.patch.object(agency, "_call_llm", side_effect=escape_call):
                result = agency.agency_delegate({
                    "task": "Escape repo",
                    "mode": "execute",
                    "role": "security",
                    "repo_path": str(repo),
                    "language": "en",
                })
            self.assertIn("Status: failed", result)
            self.assertFalse((Path(tmp).parent / "outside.py").exists())

    def test_execute_without_llm_route_does_not_change_files(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            (repo / "app.py").write_text("x = 1\n", encoding="utf-8")
            with mock.patch.object(
                agency, "_call_llm", return_value=(False, "all routes down", "none")
            ):
                result = agency.agency_delegate({
                    "task": "Change x to 2",
                    "mode": "execute",
                    "role": "backend_dev",
                    "repo_path": str(repo),
                    "language": "en",
                })
            self.assertIn("Status: failed", result)
            self.assertIn("all routes down", result)
            self.assertEqual((repo / "app.py").read_text(encoding="utf-8"), "x = 1\n")

    def test_role_aliases_and_team_expansion(self):
        self.assertEqual(agency._normalize_roles("team"), list(agency.TEAM_ROLES))
        self.assertEqual(
            agency._normalize_roles("sicherheit, backend, ux"),
            ["security", "backend_dev", "frontend_dev"],
        )
        self.assertEqual(agency._normalize_roles(None), ["architect"])

    def test_tool_is_discoverable_policy_gated_and_routed(self):
        registry = discover_actions(
            OPERATOR_DIR / "actions",
            reserved_names={t["name"] for t in main.TOOL_DECLARATIONS},
            logger=lambda *_: None,
        )
        self.assertTrue(registry.has("agency_delegate"))
        self.assertEqual(evaluate_policy("agency_delegate", {"task": "x"}).action, ALLOW)
        self.assertEqual(
            evaluate_policy("agency_delegate", {"task": "x", "mode": "analyze"}).action,
            ALLOW,
        )
        decision = evaluate_policy(
            "agency_delegate",
            {
                "task": "Fix add",
                "mode": "execute",
                "repo_path": "/tmp/repo",
                "verify_command": "pytest -q",
            },
        )
        self.assertEqual(decision.action, CONFIRM)
        self.assertIn("Repo: /tmp/repo", decision.detail)
        self.assertIn("Verify: pytest -q", decision.detail)

        decls = list(main.TOOL_DECLARATIONS) + registry.get_tool_declarations()
        selected = [
            d["name"] for d in main._select_tool_declarations(
                "Delegiere die Aufgabe an unser Agentur-Team und implementiere die Änderung",
                decls,
            )
        ]
        self.assertIn("agency_delegate", selected)
        self.assertIn("agency_delegate", main._LOOP_FOLLOWUP_TOOLS)
        prompt = (OPERATOR_DIR / "core" / "prompt.txt").read_text(encoding="utf-8")
        briefing = (OPERATOR_DIR / "core" / "project_briefing.md").read_text(encoding="utf-8")
        self.assertIn("agency_delegate", prompt)
        self.assertIn("agency_delegate", briefing)


if __name__ == "__main__":
    unittest.main()
