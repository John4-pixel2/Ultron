"""
Unit tests for the SafeExecutor class.

These tests use mocking to simulate the file system and subprocess execution,
allowing us to test the backup, rollback, and execution logic without
affecting the actual file system or running real shell commands.
"""

import subprocess
import sys
import unittest
from pathlib import Path
from unittest.mock import MagicMock, call, patch

PROJECT_ROOT = Path(__file__).parent.parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))
from src.ai.safe_executor import SafeExecutor


def _mock_exists_side_effect(path_instance):
    """A helper function to simulate file existence for tests."""
    path_str = str(path_instance)
    if ".ai_backups" in path_str:
        return True
    return any(
        (
            path_str.endswith(p)
            for p in ["src/main.py", "old_file.txt", "test.txt", "bad_command"]
        )
    )


class TestSafeExecutor(unittest.TestCase):

    def setUp(self):
        """Set up a SafeExecutor instance with a mock project root."""
        self.mock_project_root = Path("/mock/project")
        self.executor = SafeExecutor(project_root=self.mock_project_root)

    @patch("subprocess.run")
    @patch("src.ai.safe_executor.shutil")
    @patch("pathlib.Path.exists", autospec=True)
    @patch("pathlib.Path.is_file")
    @patch("pathlib.Path.mkdir")
    def test_non_interactive_plan_success(
        self, mock_mkdir, mock_is_file, mock_exists, mock_shutil, mock_subprocess_run
    ):
        """Test a successful non-interactive plan execution."""
        mock_exists.side_effect = _mock_exists_side_effect
        mock_is_file.return_value = True
        mock_subprocess_run.return_value = subprocess.CompletedProcess(
            args="echo 'test'", returncode=0, stdout="test", stderr=""
        )
        commands = ["echo 'hello' > test.txt"]
        log = self.executor.run_non_interactive_plan(commands)
        self.assertTrue(log[0]["success"])
        mock_shutil.copy2.assert_called_once()
        mock_shutil.rmtree.assert_called()

    @patch("subprocess.run")
    @patch("src.ai.safe_executor.shutil")
    @patch("pathlib.Path.exists", autospec=True)
    @patch("pathlib.Path.is_file")
    @patch("pathlib.Path.mkdir")
    def test_non_interactive_plan_failure_and_rollback(
        self, mock_mkdir, mock_is_file, mock_exists, mock_shutil, mock_subprocess_run
    ):
        """Test that a failed command triggers a rollback."""
        mock_exists.side_effect = _mock_exists_side_effect
        mock_is_file.return_value = True
        mock_subprocess_run.side_effect = subprocess.CalledProcessError(
            returncode=1, cmd="bad_command", stderr="Command failed"
        )
        commands = ["bad_command > test.txt"]
        log = self.executor.run_non_interactive_plan(commands)
        self.assertFalse(log[0]["success"])
        mock_shutil.copy2.assert_called_once()
        mock_shutil.copytree.assert_called_once_with(
            self.executor.main_backup_dir,
            self.executor.project_root,
            dirs_exist_ok=True,
        )
        mock_subprocess_run.assert_called_once()

    @patch("src.ai.safe_executor.shutil.copy2")
    @patch("pathlib.Path.is_file", return_value=True)
    @patch("pathlib.Path.exists", autospec=True)
    @patch("pathlib.Path.mkdir")
    def test_identify_and_backup_targets(
        self, mock_mkdir, mock_exists, mock_is_file, mock_copy
    ):
        """Test that target files are correctly identified and backed up."""
        mock_exists.side_effect = _mock_exists_side_effect
        command = "echo 'new content' > src/main.py && rm old_file.txt"
        mock_step_backup_dir = self.mock_project_root / ".ai_backups" / "step_0"
        backup_map = self.executor._identify_and_backup_targets(
            command, mock_step_backup_dir
        )
        self.assertEqual(len(backup_map), 2)
        expected_calls = [
            call(
                self.mock_project_root / "src/main.py",
                mock_step_backup_dir / "src/main.py",
            ),
            call(
                self.mock_project_root / "old_file.txt",
                mock_step_backup_dir / "old_file.txt",
            ),
        ]
        mock_copy.assert_has_calls(expected_calls, any_order=True)


if __name__ == "__main__":
    unittest.main()
