"""Focused tests for the natural-language swarm command parser."""

import unittest

from src.core.swarm_command_parser import (
    MAX_COMMAND_LENGTH,
    MAX_TASK_LENGTH,
    CommandType,
    SwarmCommandParser,
)


class TestSwarmCommandParser(unittest.TestCase):
    def setUp(self):
        self.parser = SwarmCommandParser()

    def test_parses_agent_request(self):
        parsed = self.parser.parse(
            "/swarm ask John to refactor the authentication module"
        )

        self.assertEqual(parsed.command_type, CommandType.ASK_AGENT)
        self.assertEqual(parsed.agent_name, "John")
        self.assertEqual(parsed.task, "refactor the authentication module")
        self.assertEqual(parsed.confidence, 0.9)

    def test_parses_task_request(self):
        parsed = self.parser.parse("/swarm execute task: fix login bug")

        self.assertEqual(parsed.command_type, CommandType.EXECUTE_TASK)
        self.assertEqual(parsed.task, "fix login bug")
        self.assertEqual(parsed.confidence, 0.9)

    def test_parses_parallel_request(self):
        parsed = self.parser.parse("/swarm run tests and deploy")

        self.assertEqual(parsed.command_type, CommandType.PARALLEL)
        self.assertEqual(parsed.parallel_tasks, ["tests", "deploy"])
        self.assertEqual(parsed.confidence, 0.85)

    def test_parses_status_and_help(self):
        self.assertEqual(
            self.parser.parse("/swarm status").command_type,
            CommandType.STATUS,
        )
        self.assertEqual(
            self.parser.parse("/swarm ?").command_type,
            CommandType.HELP,
        )

    def test_falls_back_to_low_confidence_task(self):
        parsed = self.parser.parse("/swarm 123")

        self.assertEqual(parsed.command_type, CommandType.EXECUTE_TASK)
        self.assertEqual(parsed.task, "123")
        self.assertEqual(parsed.confidence, 0.5)

    def test_rejects_unknown_agent(self):
        parsed = self.parser.parse(
            "/swarm ask UnknownAgent to fix the login"
        )

        self.assertEqual(parsed.command_type, CommandType.INVALID)
        self.assertIn("not allowed", parsed.error)

    def test_rejects_control_characters(self):
        parsed = self.parser.parse("/swarm execute task: fix\x00login")

        self.assertEqual(parsed.command_type, CommandType.INVALID)
        self.assertIn("control characters", parsed.error)

    def test_rejects_overlong_command_and_task(self):
        command = self.parser.parse("/swarm " + "x" * (MAX_COMMAND_LENGTH + 1))
        task = self.parser.parse(
            "/swarm execute task: " + "x" * (MAX_TASK_LENGTH + 1)
        )

        self.assertEqual(command.command_type, CommandType.INVALID)
        self.assertEqual(task.command_type, CommandType.INVALID)


if __name__ == "__main__":
    unittest.main()
