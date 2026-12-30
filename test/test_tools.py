"""
Tests for the internal development and automation tools like run_ai_debugger.
"""

import os
import sys
import unittest
from pathlib import Path
from unittest.mock import mock_open, patch

PROJECT_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(PROJECT_ROOT))
from run_ai_debugger import run_internal_quick_fixes


class TestRunAIDebugger(unittest.TestCase):
    """Tests the functionality of the run_ai_debugger script itself."""

    @patch("run_ai_debugger._handle_simple_lint_issues_directly")
    def test_run_internal_quick_fixes_with_no_fixable_issues(self, mock_handle_issues):
        """
        Ensures the quick fixer doesn't crash when a file has issues, but none are auto-fixable.
        This specifically tests for the UnboundLocalError.
        This test mocks the inner function to be truly isolated.
        """
        mock_handle_issues.return_value = None
        issues_by_file = {
            "src/some_file.py": [
                {"line": "some:1:1: W1234: some-unfixable-warning", "context": []}
            ]
        }
        total_fixes, remaining_issues = run_internal_quick_fixes(issues_by_file)
        self.assertEqual(total_fixes, 0)
        self.assertIn("src/some_file.py", remaining_issues)
        mock_handle_issues.assert_called_once()

    @patch("run_ai_debugger._handle_simple_lint_issues_directly")
    def test_run_internal_quick_fixes_with_fixable_issue(self, mock_handle_issues):
        """
        Ensures that when a fixable issue is found, the handler is called
        and the file is correctly removed from the list for the AI.
        """
        mock_handle_issues.return_value = "black"
        issues_by_file = {
            "src/fixable_file.py": [
                {"line": "fixable:1:1: C0301: line-too-long", "context": []}
            ]
        }
        total_fixes, remaining_issues = run_internal_quick_fixes(issues_by_file)
        self.assertEqual(total_fixes, 1)
        self.assertNotIn("src/fixable_file.py", remaining_issues)
        mock_handle_issues.assert_called_once()
