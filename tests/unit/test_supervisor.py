"""
Unit tests for the Supervisor class.

These tests verify that the Supervisor can coordinate the AI agents and manage the project workflow.
"""

import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import ANY, MagicMock, patch

PROJECT_ROOT = Path(__file__).parent.parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))
from src.ai_swarm_supervisor.supervisor import Supervisor


class TestSupervisor(unittest.TestCase):
    """Tests for the Supervisor class."""

    def setUp(self):
        """Set up test environment."""
        self.temp_dir = Path(tempfile.mkdtemp())
        self.mock_agent_factory = MagicMock()
        self.mock_optimizer = MagicMock()
        self.roadmap = [
            {"task": "Refactor function X", "priority": "high", "status": "pending"},
            {
                "task": "Add tests for module Y",
                "priority": "medium",
                "status": "pending",
            },
        ]
        self.agent_factory_patcher = patch(
            "src.ai_swarm_supervisor.supervisor.AgentFactory",
            return_value=self.mock_agent_factory,
        )
        self.optimizer_patcher = patch(
            "src.ai_swarm_supervisor.supervisor.ScoreOptimizer",
            return_value=self.mock_optimizer,
        )
        self.agent_factory_patcher.start()
        self.optimizer_patcher.start()
        self.supervisor = Supervisor(self.temp_dir)
        self.mock_agent_factory.create_agents.return_value = {}
        self.mock_agent_factory.get_primary_client.return_value = MagicMock(
            client_name="TestClient"
        )
        self.mock_optimizer.analyze_score_potential.return_value = True
        self.roadmap_path = self.temp_dir / "evolution_roadmap.json"
        with open(self.roadmap_path, "w") as f:
            json.dump(self.roadmap, f)

    def tearDown(self):
        """Clean up test environment."""
        import shutil
        try:
            if getattr(self, "supervisor", None):
                self.supervisor.shutdown()
        except Exception:
            pass

        try:
            shutil.rmtree(self.temp_dir)
        except (FileNotFoundError, PermissionError):
            pass
        self.agent_factory_patcher.stop()
        self.optimizer_patcher.stop()

    def test_initialization(self):
        """Test that the supervisor initializes correctly."""
        self.assertEqual(self.supervisor.project_root, self.temp_dir)
        self.assertEqual(self.supervisor.roadmap_path, self.roadmap_path)
        self.mock_agent_factory.create_agents.assert_called_once()

    def test_pre_run_health_check_success(self):
        """Test the health check when everything is working."""
        result = self.supervisor.pre_run_health_check()
        self.assertTrue(result)
        self.mock_agent_factory.get_primary_client.assert_called_once()
        self.mock_optimizer.analyze_score_potential.assert_called_once()

    def test_pre_run_health_check_failure_no_client(self):
        """Test health check when no AI client is available."""
        self.mock_agent_factory.get_primary_client.return_value = None
        result = self.supervisor.pre_run_health_check()
        self.assertFalse(result)

    def test_load_or_create_roadmap_existing(self):
        """Test loading an existing roadmap."""
        tasks = self.supervisor.load_or_create_roadmap()
        self.assertEqual(len(tasks), 2)
        self.assertEqual(tasks[0]["task"], "Refactor function X")

    @patch("src.ai_swarm_supervisor.supervisor.Supervisor.load_or_create_roadmap")
    def test_run_validation_success(self, mock_load_roadmap):
        """Test running project validation with a successful test run."""
        with patch("subprocess.run") as mock_run:
            mock_run.return_value.returncode = 0
            mock_run.return_value.stdout = "All tests passed!"
            result = self.supervisor.run_validation()
            self.assertTrue(result)
            mock_run.assert_called_once()

    @patch("src.ai_swarm_supervisor.supervisor.Supervisor.load_or_create_roadmap")
    def test_run_validation_failure(self, mock_load_roadmap):
        """Test running project validation when tests fail."""
        with patch("subprocess.run") as mock_run:
            mock_run.return_value.returncode = 1
            mock_run.return_value.stdout = "Some tests failed!"
            mock_run.return_value.stderr = ""
            result = self.supervisor.run_validation()
            self.assertFalse(result)


if __name__ == "__main__":
    unittest.main()
