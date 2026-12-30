"""
Unit tests for the CodeMapper.

These tests verify that the CodeMapper can accurately parse a Python file's
structure using the AST module, correctly identifying classes, functions,
and imports.
"""

import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import MagicMock, mock_open, patch

PROJECT_ROOT = Path(__file__).parent.parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))
from src.ai.code_mapper import CodeElement, CodeMapper


class TestCodeMapper(unittest.TestCase):
    """Tests the code parsing and mapping functionality."""

    def setUp(self):
        """Set up test environment."""
        self.temp_dir = Path(tempfile.mkdtemp())
        self.mapper = CodeMapper(Path(self.temp_dir))
        self.test_file = self.temp_dir / "test_module.py"
        self.test_file.write_text(
            '"""Test module docstring."""\n\nimport os\nfrom pathlib import Path\n\ndef hello(name: str) -> str:\n    """A simple greeting function."""\n    return f"Hello, {name}!"\n\nclass TestClass:\n    """A test class."""\n\n    def __init__(self, value: int):\n        self.value = value\n\n    def get_value(self) -> int:\n        """Get the stored value."""\n        return self.value\n'
        )

    def tearDown(self):
        """Clean up test environment."""
        import shutil

        shutil.rmtree(self.temp_dir, ignore_errors=True)

    def test_parse_file_returns_filemap(self):
        """Test that _parse_file returns a FileMap object."""
        result = self.mapper._parse_file(self.test_file)
        self.assertIsInstance(result, FileMap)

    def test_parse_file_handles_imports(self):
        """Test that imports are correctly parsed."""
        result = self.mapper._parse_file(self.test_file)
        self.assertIn("os", result.imports)
        self.assertIn("pathlib.Path", result.imports)

    def test_parse_file_parses_functions(self):
        """Test that functions are correctly parsed."""
        result = self.mapper._parse_file(self.test_file)
        self.assertEqual(len(result.functions), 1)
        self.assertEqual(result.functions[0].name, "hello")
        self.assertEqual(result.functions[0].args, ["name"])
        self.assertIn("A simple greeting function", result.functions[0].docstring)

    def test_parse_file_parses_classes(self):
        """Test that classes and their methods are correctly parsed."""
        result = self.mapper._parse_file(self.test_file)
        self.assertEqual(len(result.classes), 1)
        self.assertEqual(result.classes[0].name, "TestClass")
        self.assertEqual(len(result.classes[0].methods), 2)

    def test_generate_and_store_map_handles_directory(self):
        """Test that generate_and_store_map processes all Python files."""
        another_file = self.temp_dir / "another.py"
        another_file.write_text("def foo(): pass")
        with patch("src.ai.code_mapper.store_in_weaviate") as mock_store:
            results = self.mapper.generate_and_store_map()
        self.assertEqual(len(results), 2)
        self.assertEqual(mock_store.call_count, 2)

    def test_parse_file_handles_syntax_error(self):
        """Test that syntax errors in files are handled gracefully."""
        bad_file = self.temp_dir / "syntax_error.py"
        bad_file.write_text("def bad_syntax(")
        result = self.mapper._parse_file(bad_file)
        self.assertIsNone(result)

    def test_ignored_directories(self):
        """Test that ignored directories are not processed."""
        ignored_dir = self.temp_dir / "__pycache__"
        ignored_dir.mkdir()
        ignored_file = ignored_dir / "ignored.py"
        ignored_file.write_text("def ignored(): pass")
        with patch("src.ai.code_mapper.store_in_weaviate"):
            results = self.mapper.generate_and_store_map()
        self.assertEqual(len(results), 1)
        self.assertTrue("test_module.py" in results[0]["file_path"])

    def create_test_file(self, filename, content):
        """Helper to create a test file."""
        path = Path(self.temp_dir) / filename
        path.parent.mkdir(parents=True, exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            f.write(content)
        return path
        self.assertTrue(any(("test2.py" in name for name in module_names)))
        imports = result.get("imports", {})
        found_import = False
        for file_imports in imports.values():
            if any(("test1.A" in imp for imp in file_imports)):
                found_import = True
                break
        self.assertTrue(found_import, "Expected import from test1.A not found")


if __name__ == "__main__":
    unittest.main()
