"""
Unit tests for core AI modules.
Validates the functionality of AI components in isolation using mocking.
"""

"\nUnit tests for core AI modules.\nValidates the functionality of AI components in isolation using mocking.\n"
import sys
import unittest
from pathlib import Path
from unittest.mock import AsyncMock, MagicMock, patch

PROJECT_ROOT = Path(__file__).parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))
from project_manager import DesignReviewer, DeveloperAI, PromptEnhancer
from project_manager.ai.base_client import BaseAPIClient
from project_manager.ai.design_reviewer import ReviewResult


class TestDeveloperAI(unittest.TestCase):
    """Tests for the DeveloperAI class."""

    def setUp(self):
        """Set up test fixtures."""
        self.mock_grok_client = MagicMock()
        self.mock_grok_client.is_available.return_value = True

    def test_propose_fix_successful(self):
        """Test a successful call to propose_fix."""
        mock_response = {
            "success": True,
            "content": 'def fixed_func():\n    """Docstring added.\n    """\n    return True',
        }
        self.mock_grok_client.get_text_response.return_value = mock_response
        dev_ai = DeveloperAI(clients=[self.mock_grok_client])
        success, result = dev_ai.propose_fix(
            "test.py", "def original_func():\n    return False", "Add docstring"
        )
        self.assertTrue(success)
        self.assertIn("def fixed_func", result)
        self.mock_grok_client.get_text_response.assert_called_once()

    def test_propose_fix_when_client_unavailable(self):
        """Test propose_fix when the AI client is unavailable."""
        self.mock_grok_client.is_available.return_value = False
        dev_ai = DeveloperAI(clients=[self.mock_grok_client])
        success, result = dev_ai.propose_fix(
            "test.py", "def original_func():\n    return False", "Add docstring"
        )
        self.assertFalse(success)
        self.assertEqual("AI service is currently unavailable.", result)


class TestDesignReviewer(unittest.TestCase):
    """Tests for the DesignReviewer class."""

    def setUp(self):
        """Set up test fixtures."""
        self.mock_api_client = MagicMock()
        self.mock_api_client.is_available.return_value = True

    def test_review_code_approved(self):
        """Test a successful code review that is approved."""
        self.mock_api_client.get_json_response.return_value = {
            "success": True,
            "content": {
                "approved": True,
                "score": 9,
                "reasoning": "The code is clean and follows best practices.",
            },
        }
        reviewer = DesignReviewer(client=self.mock_api_client)
        result = reviewer.review_code("test.py", "original code", "proposed change")
        self.assertIsInstance(result, dict)
        self.assertTrue(result["approved"])
        self.assertEqual(result["score"], 9)
        self.mock_api_client.get_json_response.assert_called_once()

    def test_review_code_rejected(self):
        """Test a code review that is rejected by the AI."""
        self.mock_api_client.get_json_response.return_value = {
            "success": True,
            "content": {
                "approved": False,
                "score": 3,
                "reasoning": "The proposed change introduces a potential security risk.",
            },
        }
        reviewer = DesignReviewer(client=self.mock_api_client)
        result = reviewer.review_code("test.py", "original code", "proposed change")
        self.assertFalse(result["approved"])
        self.assertEqual(result["score"], 3)
        self.assertIn("security risk", result["reasoning"])

    def test_review_code_api_error(self):
        """Test how the reviewer handles an API error."""
        self.mock_api_client.get_json_response.return_value = {
            "success": False,
            "error": "API connection failed",
        }
        reviewer = DesignReviewer(client=self.mock_api_client)
        result = reviewer.review_code("test.py", "original code", "proposed change")
        self.assertFalse(result["approved"])
        self.assertEqual(result["score"], 0)
        self.assertIn("API error", result["reasoning"])


class TestPromptEnhancer(unittest.TestCase):
    """Tests for the PromptEnhancer class."""

    def setUp(self):
        """Set up test fixtures."""
        self.project_root = Path(__file__).parent.parent

    def test_get_initial_guardian_context(self):
        """Test getting the initial guardian context."""
        enhancer = PromptEnhancer(project_root=self.project_root)
        test_readme = self.project_root / "README.md"
        test_readme.write_text("# Test Project\n\nThis is a test project.")
        test_features = self.project_root / "features.json"
        test_features.write_text('{"feature1": "enabled", "feature2": "disabled"}')
        try:
            context = enhancer.get_initial_guardian_context()
            self.assertIn("Test Project", context)
            self.assertIn("feature1", context)
            self.assertIn("feature2", context)
        finally:
            if test_readme.exists():
                test_readme.unlink()
            if test_features.exists():
                test_features.unlink()

    def test_read_file_safely_file_not_found(self):
        """Test reading a non-existent file safely."""
        from src.ai.prompt_enhancer import _read_file_safely

        test_file = self.project_root / "nonexistent_file.txt"
        content = _read_file_safely(test_file)
        self.assertEqual(content, "(file_not_found)")

    def test_read_file_safely_error_reading(self):
        """Test handling of file reading errors."""
        from src.ai.prompt_enhancer import _read_file_safely

        test_file = Path("/dev/null")
        content = _read_file_safely(test_file)
        self.assertIsInstance(content, str)


if __name__ == "__main__":
    unittest.main()
