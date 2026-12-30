"""Real (non-simulated) validation/executor checks and approval guard."""

import asyncio
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from swarm.agents.executor import ExecutorAgent  # noqa: E402
from swarm.agents.validator import ValidatorAgent  # noqa: E402
from swarm.types import (  # noqa: E402
    CodeChange,
    ImprovementProposal,
    ValidationResult,
)


def _proposal(changes, human_approval_required=True):
    return ImprovementProposal(
        title="[PROTOTYPE] test proposal",
        description="test",
        changes=changes,
        tests=["proposed test"],
        rollback_plan="delete generated files",
        human_approval_required=human_approval_required,
        estimated_effort_hours=0.1,
        expected_roi=1.0,
    )


class ValidatorRealTests(unittest.IsolatedAsyncioTestCase):
    async def test_python_syntax_error_fails_real_checks(self):
        tmp = Path(tempfile.mkdtemp())
        v = ValidatorAgent(workspace_path=tmp)
        p = _proposal([
            CodeChange(
                file_path="scripts/bad.py",
                action="add",
                code_snippet="def broken(:\n    pass\n",
                description="bad",
            )
        ])
        check = await v._run_tests(p)
        self.assertFalse(check.passed)
        self.assertIn("py_compile failed", check.details)
        sandbox = await v._run_sandbox_integration(p)
        self.assertFalse(sandbox.passed)

    async def test_valid_python_passes_real_checks(self):
        tmp = Path(tempfile.mkdtemp())
        v = ValidatorAgent(workspace_path=tmp)
        p = _proposal([
            CodeChange(
                file_path="scripts/good.py",
                action="add",
                code_snippet="def ok():\n    return 1\n",
                description="good",
            )
        ])
        check = await v._run_tests(p)
        self.assertTrue(check.passed, check.details)
        self.assertIn("Real compile/parse checks passed", check.details)

    async def test_unsafe_paths_are_blocked(self):
        tmp = Path(tempfile.mkdtemp())
        v = ValidatorAgent(workspace_path=tmp)
        for path in (".env", "../escape.py", "/etc/passwd", "logs/x.txt",
                     "operator_ultron/config/api_keys.json", "x.bak"):
            p = _proposal([
                CodeChange(file_path=path, action="add",
                           code_snippet="x = 1\n", description="x")
            ])
            check = await v._run_tests(p)
            self.assertFalse(check.passed, path)
            self.assertIn("Blocked unsafe path", check.details)


class ExecutorRealTests(unittest.IsolatedAsyncioTestCase):
    async def test_apply_blocks_secrets_and_traversal(self):
        tmp = Path(tempfile.mkdtemp())
        ex = ExecutorAgent(workspace_path=tmp)
        for path in (".env", "../escape.py", "logs/x.txt",
                     "operator_ultron/config/api_keys.json"):
            with self.assertRaises(ValueError):
                await ex._apply_change(
                    CodeChange(file_path=path, action="add",
                               code_snippet="x = 1\n", description="x")
                )

    async def test_smoke_tests_detect_broken_python_and_rollback(self):
        tmp = Path(tempfile.mkdtemp())
        ex = ExecutorAgent(workspace_path=tmp)
        p = _proposal([
            CodeChange(
                file_path="scripts/bad.py",
                action="add",
                code_snippet="def broken(:\n",
                description="bad",
            )
        ])
        result = await ex.execute_proposal(
            p,
            ValidationResult(proposal=p, checks=[], passed=True),
        )
        self.assertFalse(result.success)
        self.assertTrue(result.rollback_performed)
        # backup was of non-existing file, but apply wrote it; rollback keeps
        # no valid artifact expectation: smoke failure must be reported honestly.

    async def test_smoke_tests_pass_for_valid_python(self):
        tmp = Path(tempfile.mkdtemp())
        ex = ExecutorAgent(workspace_path=tmp)
        p = _proposal([
            CodeChange(
                file_path="scripts/good.py",
                action="add",
                code_snippet="def ok():\n    return 1\n",
                description="good",
            )
        ])
        result = await ex.execute_proposal(
            p,
            ValidationResult(proposal=p, checks=[], passed=True),
        )
        self.assertTrue(result.success, result.error)
        self.assertTrue((tmp / "scripts" / "good.py").exists())


class ApprovalEnforcementTests(unittest.IsolatedAsyncioTestCase):
    async def test_changes_require_human_approval_even_if_flag_false(self):
        from swarm.orchestrator import SelfImprovingSwarm

        tmp = Path(tempfile.mkdtemp())
        change = CodeChange(
            file_path="scripts/auto_demo.py",
            action="add",
            code_snippet="x = 1\n",
            description="demo",
        )
        proposal = _proposal([change], human_approval_required=False)
        pattern = SimpleNamespace(
            pattern_type=SimpleNamespace(value="error_prone"),
            description="demo",
        )
        analysis = SimpleNamespace(
            pattern=pattern,
            recommendation=SimpleNamespace(
                action=SimpleNamespace(value="implement"),
                expected_roi=1.0,
            ),
            root_cause=SimpleNamespace(system_boundary="app"),
            risks=[],
        )
        swarm = SelfImprovingSwarm(workspace_path=tmp)
        calls = {"executor": 0}

        async def fake_scan(_window):
            return [pattern]

        async def fake_analyze_all(_opps):
            return [analysis]

        async def fake_generate_all(_actionable):
            return [proposal]

        async def fake_validate(p):
            return ValidationResult(proposal=p, checks=[], passed=True)

        async def fake_execute(p, v):
            calls["executor"] += 1
            return SimpleNamespace(success=True, backup_id="b1", changes_applied=1)

        async def fake_doc(*_args, **_kwargs):
            return None

        swarm.observer.scan_for_opportunities = fake_scan
        swarm.analyst.analyze_all = fake_analyze_all
        swarm.proposer.generate_all = fake_generate_all
        swarm.validator.validate_proposal = fake_validate
        swarm.executor.execute_proposal = fake_execute
        swarm.librarian.document_improvement = fake_doc

        with mock.patch("swarm.orchestrator.get_priority_priors", return_value={}), \
             mock.patch("swarm.orchestrator.apply_outcome_priors", return_value=[]), \
             mock.patch("swarm.orchestrator.apply_decision_feedback",
                        return_value=([proposal], [], {})), \
             mock.patch("swarm.orchestrator.active_markers", return_value=[]), \
             mock.patch("swarm.orchestrator.apply_stigmergy_priors",
                        return_value=[]):
            result = await swarm.run_improvement_cycle(max_improvements=1)

        self.assertEqual(calls["executor"], 0)
        self.assertEqual(result.improvements_made, 0)
        self.assertEqual(len(result.pending_approvals), 1)


if __name__ == "__main__":
    unittest.main()
