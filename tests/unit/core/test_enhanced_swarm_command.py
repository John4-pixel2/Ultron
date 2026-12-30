"""Integration tests for dedicated /swarm parser adaptation."""

import unittest
from unittest.mock import AsyncMock, patch

from src.ai.commands.enhanced_swarm_command import (
    CommandType,
    EnhancedSwarmCommand,
    NaturalLanguageParser,
)
from src.core.swarm_command_parser import SwarmCommandParser


class TestEnhancedSwarmCommand(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        dashboard_patcher = patch(
            "src.ai.commands.enhanced_swarm_command.dashboard"
        )
        self.dashboard = dashboard_patcher.start()
        self.dashboard.record_task_completion = AsyncMock()
        self.addCleanup(dashboard_patcher.stop)

    def _make_command(self):
        command = EnhancedSwarmCommand.__new__(EnhancedSwarmCommand)
        command.nlp_parser = NaturalLanguageParser()
        command.swarm_parser = SwarmCommandParser()
        command.command_history = []
        return command

    async def test_swarm_ask_routes_to_requested_agent(self):
        command = self._make_command()
        command._execute_ask_agent = AsyncMock(return_value={"success": True})

        result = await command.process_command(
            "/swarm ask John to refactor the authentication module"
        )

        self.assertTrue(result["success"])
        parsed = command._execute_ask_agent.await_args.args[0]
        self.assertEqual(parsed.command_type, CommandType.ASK_AGENT)
        self.assertEqual(parsed.parsed_params["agent_name"], "John")
        self.assertEqual(
            parsed.parsed_params["question"],
            "refactor the authentication module",
        )
        self.dashboard.record_task_completion.assert_awaited_once_with(True)

    async def test_swarm_execute_maps_to_task_creation(self):
        command = self._make_command()
        command._execute_swarm_creation = AsyncMock(
            return_value={"success": True}
        )

        result = await command.process_command(
            "/swarm execute task: fix login bug"
        )

        self.assertTrue(result["success"])
        parsed = command._execute_swarm_creation.await_args.args[0]
        self.assertEqual(parsed.command_type, CommandType.SWARM_CREATE)
        self.assertEqual(parsed.parsed_params["description"], "fix login bug")
        self.assertEqual(parsed.parsed_params["team_size"], 1)

    async def test_swarm_parallel_executes_both_tasks(self):
        command = self._make_command()
        command._execute_swarm_creation = AsyncMock(
            side_effect=[
                {"success": True, "swarm_id": "task_1"},
                {"success": True, "swarm_id": "task_2"},
            ]
        )

        result = await command.process_command("/swarm run tests and deploy")

        self.assertTrue(result["success"])
        self.assertEqual(result["parallel_tasks"], ["tests", "deploy"])
        self.assertEqual(command._execute_swarm_creation.await_count, 2)
        descriptions = [
            call.args[0].parsed_params["description"]
            for call in command._execute_swarm_creation.await_args_list
        ]
        self.assertEqual(descriptions, ["tests", "deploy"])

    async def test_swarm_help_returns_dedicated_help(self):
        command = self._make_command()

        result = await command.process_command("/swarm help")

        self.assertTrue(result["success"])
        self.assertIn("/swarm ask John", result["help"])

    async def test_swarm_rejects_unknown_agent(self):
        command = self._make_command()

        result = await command.process_command(
            "/swarm ask UnknownAgent to fix the login"
        )

        self.assertFalse(result["success"])
        self.assertIn("not allowed", result["error"])
        self.dashboard.record_task_completion.assert_awaited_once_with(False)


if __name__ == "__main__":
    unittest.main()
