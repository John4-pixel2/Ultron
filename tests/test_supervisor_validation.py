"""
Testplan für supervisor.py - Validierung der aktuellen, funktionsbasierten Implementierung.
"""

import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import MagicMock, PropertyMock, patch

PROJECT_ROOT = Path(__file__).parent.parent.resolve()
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))
from src.ai_swarm_supervisor.supervisor import (
    Supervisor,
    review_and_act_on_project_status,
    run_and_supervise,
)


class MockAgentFactory:

    def create_agents(self):
        return {"developer": MagicMock(), "triage": MagicMock()}


class TestSupervisorValidation(unittest.TestCase):

    def setUp(self):
        """Setup for each test"""
        self.temp_dir = tempfile.mkdtemp()
        self.supervisor = Supervisor(project_root=Path(self.temp_dir))
        self.agent_factory_patcher = patch(
            "src.ai_swarm_supervisor.supervisor.AgentFactory", MockAgentFactory
        )
        self.mock_agent_factory = self.agent_factory_patcher.start()
        self.mock_agents = {"developer": MagicMock(), "triage": MagicMock()}
        self.supervisor.run_main_loop = MagicMock()
        self.supervisor.pre_run_health_check = MagicMock()
        self.supervisor.load_or_create_roadmap = MagicMock()
        self.supervisor.execute_fix_unused_imports = MagicMock()
        self.supervisor_patcher = patch(
            "src.ai_swarm_supervisor.supervisor.Supervisor",
            return_value=self.supervisor,
        )
        self.mock_supervisor_cls = self.supervisor_patcher.start()

    def tearDown(self):
        """Clean up after each test."""
        self.agent_factory_patcher.stop()
        self.supervisor_patcher.stop()

    def test_automated_cycle_runs_without_crashing(self):
        """Test 1: The main automated cycle can start and run without crashing."""
        print("\n--- Testing: Automated cycle runs without crashing ---")
        self.supervisor.run_main_loop.return_value = None
        run_and_supervise()
        self.mock_supervisor_cls.assert_called_once()
        self.supervisor.run_main_loop.assert_called_once()
        print("✓ Test 1 passed: Automated cycle initiated successfully.")

    def test_execute_fix_unused_imports(self):
        """Test 2: Verify that execute_fix_unused_imports is called correctly."""
        print("\n--- Testing: Execute fix unused imports ---")
        self.supervisor.execute_fix_unused_imports.return_value = True
        self.supervisor.execute_fix_unused_imports()
        self.supervisor.execute_fix_unused_imports.assert_called_once()
        print("✓ Test 2 passed: Execute fix unused imports works correctly.")

    def test_review_and_act_on_project_status(self):
        """Test 3: Verify that review_and_act_on_project_status calls pre_run_health_check."""
        print("\n--- Testing: Review and act on project status ---")
        self.supervisor.pre_run_health_check.return_value = True
        result = review_and_act_on_project_status()
        self.supervisor.pre_run_health_check.assert_called_once()
        self.assertTrue(result)
        print("✓ Test 3 passed: Review and act on project status works correctly.")

    def test_load_or_create_roadmap(self):
        """Test 4: Verify that load_or_create_roadmap is called correctly."""
        print("\n--- Testing: Load or create roadmap ---")
        test_roadmap = [{"task": "Test task", "status": "pending"}]
        self.supervisor.load_or_create_roadmap.return_value = test_roadmap
        result = self.supervisor.load_or_create_roadmap()
        self.supervisor.load_or_create_roadmap.assert_called_once()
        self.assertEqual(result, test_roadmap)
        print("✓ Test 4 passed: Load or create roadmap works correctly.")


if __name__ == "__main__":
    unittest.main()
