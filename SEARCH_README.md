# Enhanced Search Plugin

A flexible and extensible search system for code and text with support for both text-based and semantic search.

## Features

- **Hybrid Search**: Combines text-based and semantic search for better results
- **Extensible**: Easy to add new search strategies
- **Persistence**: Saves search index between sessions
- **Asynchronous**: Built with `asyncio` for better performance
- **Configurable**: Adjust search parameters and behavior via config

## Installation

1. Install the required dependencies:

```bash
pip install -r requirements-search.txt
```

For semantic search capabilities, you'll also need to install PyTorch. For CPU-only:

```bash
pip install torch torchvision torchaudio
```

## Usage

### Basic Usage

```python
from src.ai.supervisor.plugins.search_plugin import EnhancedSearchPlugin
import asyncio

async def main():
    # Initialize with default config
    search = EnhancedSearchPlugin()
    await search.initialize()

    # Index some files
    await search.index_file(
        "example.py",
        "def hello_world():\n    print('Hello, world!')",
        {"type": "python"}
    )

    # Search for content
    results = await search.process("hello world")
    for result in results:
        print(f"Found in {result.file_path} (score: {result.score:.2f})")

    # Clean up
    await search.cleanup()

asyncio.run(main())
```

### Interactive Demo

Run the interactive demo to test the search functionality:

```bash
python examples/search_demo.py
```

## Configuration

The `EnhancedSearchPlugin` accepts the following configuration options:

- `index_path`: Path to store the search index (default: `"data/search_index.json"`)
- `semantic_enabled`: Whether to enable semantic search (default: `True`)
- `model_name`: Name of the sentence transformer model to use (default: `"all-MiniLM-L6-v2"`)
- `max_results`: Maximum number of results to return (default: `10`)

## Running Tests

To run the unit tests:

```bash
pytest tests/unit/test_search_plugin.py -v
```

## Adding New Search Strategies

To add a new search strategy, create a new method in the `EnhancedSearchPlugin` class that returns a list of `SearchResult` objects, and add it to the `process` method.

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.
