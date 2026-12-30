import os
import shutil
import sys
from pathlib import Path
from unittest.mock import mock_open, patch

import pytest

sys.path.insert(0, str(Path(__file__).parent.parent.parent))
from src.ai.dialog.experts.knowledge_expert import KnowledgeExpert


@pytest.fixture
def temp_knowledge_dir(tmp_path):
    """Create a temporary knowledge directory with test files."""
    test_files = {
        "test1.md": "# Test Document 1\nThis is a test document.",
        "test2.md": "# Test Document 2\nThis is another test document.",
        "empty.md": "",
    }
    subdir = tmp_path / "subdir"
    subdir.mkdir()
    (subdir / "nested.md").write_text("# Nested Document\nThis is in a subdirectory.")
    for filename, content in test_files.items():
        (tmp_path / filename).write_text(content)
    return tmp_path


def test_init_with_default_dir():
    """Test initialization with default directory."""
    expert = KnowledgeExpert()
    assert expert.knowledge_dir.exists()
    assert expert.knowledge_dir.name == "knowledge_data"


def test_init_with_custom_dir(temp_knowledge_dir):
    """Test initialization with a custom directory."""
    expert = KnowledgeExpert(knowledge_dir=str(temp_knowledge_dir))
    assert expert.knowledge_dir == temp_knowledge_dir
    assert len(expert.knowledge_data) == 3


def test_load_knowledge_missing_dir():
    """Test loading knowledge from a non-existent directory."""
    with patch("pathlib.Path.mkdir"):
        expert = KnowledgeExpert(knowledge_dir="/nonexistent/path")
        assert len(expert.knowledge_data) == 0


def test_load_knowledge_empty_dir(tmp_path):
    """Test loading knowledge from an empty directory."""
    expert = KnowledgeExpert(knowledge_dir=str(tmp_path))
    assert len(expert.knowledge_data) == 0


def test_load_knowledge_with_errors(caplog, tmp_path):
    """Test handling of file reading errors."""
    bad_file = tmp_path / "bad.md"
    bad_file.write_text("# Bad File")
    with patch("builtins.open", side_effect=OSError("Permission denied")):
        expert = KnowledgeExpert(knowledge_dir=str(tmp_path))
        assert len(expert.knowledge_data) == 0
        assert "Error reading" in caplog.text


def test_find_entries(temp_knowledge_dir):
    """Test finding entries by query."""
    expert = KnowledgeExpert(knowledge_dir=str(temp_knowledge_dir))
    results = expert.find_entries("Test Document 1")
    matching_results = [r for r in results if r["title"] == "Test Document 1"]
    assert len(matching_results) == 1
    results = expert.find_entries("another test")
    matching_results = [r for r in results if "another test" in r["content"].lower()]
    assert len(matching_results) >= 1
    results = expert.find_entries("nonexistent term")
    assert len(results) == 0


def test_find_entries_empty_query():
    """Test finding entries with an empty query."""
    expert = KnowledgeExpert()
    results = expert.find_entries("")
    assert results == []


def test_self_heal_missing_dir(tmp_path):
    """Test self-healing with missing directory."""
    missing_dir = tmp_path / "nonexistent"
    expert = KnowledgeExpert(knowledge_dir=str(missing_dir))
    if missing_dir.exists():
        missing_dir.rmdir()
    fixed_issues = expert.self_heal()
    assert fixed_issues > 0
    assert expert.knowledge_dir.exists()


def test_self_heal_empty_file(tmp_path):
    """Test self-healing with empty files."""
    empty_file = tmp_path / "empty.md"
    empty_file.touch()
    expert = KnowledgeExpert(knowledge_dir=str(tmp_path))
    fixed_issues = expert.self_heal()
    assert fixed_issues > 0


def test_self_heal_unreadable_file(tmp_path, monkeypatch):
    """Test self-healing with unreadable files."""
    bad_file = tmp_path / "bad.md"
    bad_file.write_text("# Test")
    expert = KnowledgeExpert(knowledge_dir=str(tmp_path))

    def mock_open_fail(*args, **kwargs):
        raise PermissionError("Permission denied")

    monkeypatch.setattr("builtins.open", mock_open_fail)
    fixed_issues = expert.self_heal()
    assert fixed_issues > 0


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
