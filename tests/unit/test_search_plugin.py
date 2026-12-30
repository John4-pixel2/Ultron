import asyncio
import json
from pathlib import Path

import pytest
from src.ai.supervisor.plugins.search_plugin import EnhancedSearchPlugin


@pytest.fixture
def temp_index_path(tmp_path):
    return str(tmp_path / "test_index.json")


@pytest.fixture
async def search_plugin(temp_index_path):
    config = {
        "index_path": temp_index_path,
        "semantic_enabled": False,
        "max_results": 5,
    }
    plugin = EnhancedSearchPlugin(config)
    await plugin.initialize()
    test_files = {
        "test1.py": {
            "content": "def hello_world():\n    print('Hello, world!')",
            "metadata": {"type": "python", "lines": 2},
        },
        "test2.py": {
            "content": "class Calculator:\n    def add(self, a, b):\n        return a + b",
            "metadata": {"type": "python", "lines": 3},
        },
        "test3.txt": {
            "content": "This is a test document about Python programming.",
            "metadata": {"type": "text"},
        },
    }
    for path, data in test_files.items():
        await plugin.index_file(path, data["content"], data["metadata"])
    yield plugin
    await plugin.cleanup()


@pytest.mark.asyncio
async def test_text_search(search_plugin):
    """Test basic text search functionality."""
    results = await search_plugin.process("hello world")
    assert len(results) > 0
    assert any(("test1.py" in r.file_path for r in results))
    assert results[0].score > 0.5
    assert results[0].search_type == "text"


@pytest.mark.asyncio
async def test_no_results(search_plugin):
    """Test search with no matching results."""
    results = await search_plugin.process("nonexistent term")
    assert len(results) == 0


@pytest.mark.asyncio
async def test_ranking(search_plugin):
    """Test that more relevant results are ranked higher."""
    await search_plugin.index_file(
        "test4.py",
        "def hello_world():\n    print('Hello, world!')\n    print('This is a test.')",
        {"type": "python", "lines": 3},
    )
    results = await search_plugin.process("hello world test")
    assert len(results) >= 2
    assert "test4.py" in results[0].file_path


@pytest.mark.asyncio
async def test_persistence(temp_index_path):
    """Test that the index is persisted between instances."""
    config = {"index_path": temp_index_path, "semantic_enabled": False}
    plugin1 = EnhancedSearchPlugin(config)
    await plugin1.initialize()
    await plugin1.index_file("test.txt", "This is a test", {"type": "test"})
    await plugin1.cleanup()
    plugin2 = EnhancedSearchPlugin(config)
    await plugin2.initialize()
    results = await plugin2.process("test")
    await plugin2.cleanup()
    assert len(results) > 0
    assert results[0].file_path == "test.txt"


@pytest.mark.asyncio
async def test_semantic_search_disabled(search_plugin):
    """Test that semantic search is disabled when not available."""
    search_plugin.semantic_enabled = False
    results = await search_plugin.process("test")
    assert all((r.search_type == "text" for r in results))
