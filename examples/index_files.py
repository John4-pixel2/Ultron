"""
Example script to index files for the EnhancedSearchPlugin.
"""

import asyncio
import os
from pathlib import Path

from src.ai.supervisor.plugins.search_plugin import EnhancedSearchPlugin


async def index_example_files():
    """Index example files for the search demo."""
    data_dir = Path("data")
    data_dir.mkdir(exist_ok=True)
    example_files = {
        "example.py": '# Example Python File\n\ndef hello_world():\n    """Prints a greeting message."""\n    print("Hello, world!")\n\nclass Calculator:\n    """A simple calculator class."""\n\n    def add(self, a: float, b: float) -> float:\n        """Add two numbers."""\n        return a + b\n\n    def multiply(self, a: float, b: float) -> float:\n        """Multiply two numbers."""\n        return a * b\n',
        "README.md": "# Example Project\n\nThis is an example project demonstrating the EnhancedSearchPlugin.\n\n## Features\n- Full-text search\n- Semantic search\n- Code indexing\n\n## Usage\n```python\nfrom src.ai.supervisor.plugins.search_plugin import EnhancedSearchPlugin\n\nsearch = EnhancedSearchPlugin()\n# Your code here\n```\n",
    }
    for filename, content in example_files.items():
        with open(data_dir / filename, "w") as f:
            f.write(content)
    search = EnhancedSearchPlugin(
        {
            "index_path": str(data_dir / "search_index.json"),
            "semantic_enabled": True,
            "max_results": 5,
        }
    )
    await search.initialize()
    try:
        for filename in example_files:
            file_path = data_dir / filename
            with open(file_path) as f:
                content = f.read()
            await search.index_file(
                str(file_path),
                content,
                {
                    "type": "example",
                    "language": "python" if filename.endswith(".py") else "markdown",
                },
            )
            print(f"Indexed: {file_path}")
        await search.save_index()
        print("\nIndexing complete!")
        print("Run the search demo with: python examples/search_demo.py")
    finally:
        await search.cleanup()


if __name__ == "__main__":
    asyncio.run(index_example_files())
