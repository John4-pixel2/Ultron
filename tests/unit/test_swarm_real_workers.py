"""Tests for real tool-backed swarm workers."""

import json
import shlex
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import src.ai.swarm.swarm_worker as worker
from src.ai.swarm.swarm_coordinator import ExpertRouter, SwarmCoordinator
from src.ai.commands.enhanced_swarm_command import (
    CommandType,
    EnhancedSwarmCommand,
    ParsedCommand,
)


def _coordinator() -> SwarmCoordinator:
    coord = SwarmCoordinator.__new__(SwarmCoordinator)
    coord.project_root = ROOT
    coord.coordinator_id = "test_coordinator"
    coord.learning_pipeline = None
    coord.knowledge_harvester = None
    coord.auto_healing = None
    coord.active_swarms = {}
    coord.swarm_tasks = {}
    coord.swarm_results = {}
    coord.expert_router = ExpertRouter()
    coord.active_experts = {}
    coord.expert_assignments = {}
    coord.integration_history = []
    coord.performance_metrics = {
        "tasks_completed": 0,
        "success_rate": 0.0,
        "average_completion_time": 0.0,
        "swarm_efficiency": {},
        "expert_effectiveness": {},
    }
    return coord


class SwarmWorkerTests(unittest.IsolatedAsyncioTestCase):
    async def test_worker_calls_real_llm_with_repo_evidence(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            (repo / "app.py").write_text("def add(a, b):\n    return a - b\n", encoding="utf-8")
            llm_response = {
                "summary": "add subtracts instead of adding",
                "findings": ["app.py line 2 returns a - b"],
                "evidence": ["app.py"],
                "recommended_changes": [{"path": "app.py", "change": "return a + b"}],
                "risks": ["regression in arithmetic"],
                "verification_steps": ["run unit tests"],
                "confidence": 0.9,
            }
            with mock.patch.object(
                worker,
                "call_llm",
                new=mock.AsyncMock(return_value=(True, json.dumps(llm_response), "mock_provider", "mock-model")),
            ) as call:
                result = await worker.execute_swarm_task(
                    "technical",
                    {"description": "Implement solution", "priority": "high"},
                    "Fix add in app.py",
                    {"repo_path": str(repo), "files": ["app.py"]},
                )

        self.assertTrue(result["success"])
        self.assertEqual(result["provider"], "mock_provider")
        self.assertEqual(result["model"], "mock-model")
        self.assertEqual(result["summary"], "add subtracts instead of adding")
        self.assertEqual(result["confidence"], 0.9)
        self.assertEqual(result["quality_score"], 0.9)
        self.assertIn("repo:app.py", result["evidence"])
        user_prompt = call.await_args.args[1]
        self.assertIn("return a - b", user_prompt)
        self.assertEqual(result["tools"]["repo_inspection"]["mode"], "explicit")

    async def test_worker_reports_llm_failure_honestly(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            (repo / "app.py").write_text("x = 1\n", encoding="utf-8")
            with mock.patch.object(
                worker,
                "call_llm",
                new=mock.AsyncMock(return_value=(False, "all routes unavailable", "none", "")),
            ):
                result = await worker.execute_swarm_task(
                    "technical",
                    {"description": "Implement solution"},
                    "Change x to 2",
                    {"repo_path": str(repo), "files": ["app.py"]},
                )

        self.assertFalse(result["success"])
        self.assertIn("all routes unavailable", result["error"])
        self.assertNotIn("quality_score", result)
        self.assertNotIn("Solution implemented", json.dumps(result))

    async def test_worker_runs_explicit_verification_command(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            (repo / "verify.py").write_text("print('ok')\n", encoding="utf-8")
            verify_cmd = f"{shlex.quote(sys.executable)} verify.py"
            with mock.patch.object(
                worker,
                "call_llm",
                new=mock.AsyncMock(return_value=(
                    True,
                    json.dumps({
                        "summary": "validation passed",
                        "findings": [],
                        "evidence": [],
                        "recommended_changes": [],
                        "risks": [],
                        "verification_steps": [],
                        "confidence": 0.8,
                    }),
                    "mock_provider",
                    "mock-model",
                )),
            ):
                result = await worker.execute_swarm_task(
                    "validation",
                    {"description": "Validate solution quality"},
                    "Validate app.py",
                    {"repo_path": str(repo), "verify_command": verify_cmd},
                )

        verification = result["tools"]["verification"]
        self.assertTrue(verification["ok"])
        self.assertEqual(verification["exit_code"], 0)
        self.assertIn("ok", verification["stdout"])
        self.assertTrue(any(item.startswith("verify:exit=0") for item in result["evidence"]))

    async def test_repo_inspector_skips_secrets_and_traversal(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            (repo / ".env").write_text("SECRET=keep-out\n", encoding="utf-8")
            (repo / "app.py").write_text("print('hello')\n", encoding="utf-8")
            inspection = worker.inspect_repository(
                "inspect", repo_path=str(repo), files=[".env", "app.py", "../outside.py"]
            )

        serialized = json.dumps(inspection)
        self.assertEqual([entry["path"] for entry in inspection["files"]], ["app.py"])
        self.assertNotIn("SECRET", serialized)
        self.assertNotIn(".env", serialized)


class SwarmCoordinatorRealWorkerTests(unittest.IsolatedAsyncioTestCase):
    async def test_learning_phase_uses_real_repo_evidence(self):
        coord = _coordinator()
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            (repo / "app.py").write_text("x = 1\n", encoding="utf-8")
            result = await coord._learning_phase(
                "Review app.py", {"repo_path": str(repo), "files": ["app.py"]}
            )
        self.assertTrue(result["success"])
        self.assertEqual(result["mode"], "repo_evidence")
        self.assertEqual(result["evidence_files"], ["app.py"])
        self.assertEqual(result["validated_skills"], [])

    async def test_coordinator_integrates_real_worker_results(self):
        coord = _coordinator()

        async def fake_worker(swarm_type, task, problem, context):
            return {
                "success": True,
                "summary": f"real {swarm_type} summary",
                "confidence": 0.7,
                "quality_score": 0.7,
                "evidence": [f"repo:{swarm_type}.py"],
                "provider": "mock_provider",
                "risks": [f"risk from {swarm_type}"],
                "recommended_changes": [{"path": f"{swarm_type}.py", "change": "update"}],
                "verification_steps": [f"verify {swarm_type}"],
            }

        with mock.patch("src.ai.swarm.swarm_coordinator.execute_swarm_task", side_effect=fake_worker):
            result = await coord.solve_complex_problem("Review the swarm project")

        self.assertTrue(result["success"])
        execution = result["phases"]["execution"]
        self.assertEqual(len(execution["successful_swarms"]), 4)
        integrated = result["solution"]["integrated_solution"]
        self.assertIn("real learning summary", integrated["summary"])
        self.assertIn("real technical summary", integrated["summary"])
        self.assertEqual(integrated["overall_quality"], 0.7)
        self.assertEqual(result["solution"]["quality_score"], 0.7)
        rendered = json.dumps(result)
        self.assertNotIn("Solution implemented", rendered)
        self.assertNotIn("Collective solution from all swarms", rendered)
        self.assertTrue(any("Risk: risk from technical" in item for item in result["solution"]["recommendations"]))

    async def test_coordinator_never_fabricates_success_when_workers_fail(self):
        coord = _coordinator()

        async def failing_worker(swarm_type, task, problem, context):
            return {"success": False, "error": "no LLM route"}

        with mock.patch("src.ai.swarm.swarm_coordinator.execute_swarm_task", side_effect=failing_worker):
            result = await coord.solve_complex_problem("Review the swarm project")

        self.assertFalse(result["success"])
        self.assertEqual(len(result["errors"]), 4)
        self.assertEqual(result["solution"]["integrated_solution"]["components"], [])
        self.assertEqual(result["solution"]["quality_score"], 0.0)
        self.assertTrue(all("Failed worker" in item for item in result["solution"]["recommendations"]))
        self.assertEqual(coord.performance_metrics["failures"], 1)
        self.assertFalse(coord.integration_history[0]["success"])

    async def test_enhanced_command_reports_real_failure_message(self):
        command = EnhancedSwarmCommand.__new__(EnhancedSwarmCommand)
        command.active_commands = {}
        command.coordinator = mock.Mock()
        command.coordinator.solve_complex_problem = mock.AsyncMock(return_value={
            "success": False,
            "task_id": "task_fail",
            "errors": {"technical": "no LLM route"},
        })
        parsed = ParsedCommand(
            command_type=CommandType.SWARM_CREATE,
            raw_input="Create swarm for security",
            parsed_params={
                "domain": "security",
                "action": "analyze",
                "priority": "medium",
                "team_size": 3,
                "description": "analyze security",
            },
            confidence=0.9,
            intent="analyze_security",
            context={"language": "en"},
        )
        result = await command._execute_swarm_creation(parsed)

        self.assertFalse(result["success"])
        self.assertIn("failed", result["message"])
        self.assertEqual(command.active_commands["task_fail"]["status"], "failed")


if __name__ == "__main__":
    unittest.main()
