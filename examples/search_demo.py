"""
Interactive demo for the EnhancedSearchPlugin.
"""

import asyncio
import logging
import sys
from pathlib import Path

project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))
from src.ai.supervisor.plugins.search_plugin import EnhancedSearchPlugin

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    handlers=[logging.StreamHandler()],
)
logger = logging.getLogger(__name__)


async def main():
    """Run the interactive search demo."""
    config = {
        "index_path": "data/search_index.json",
        "semantic_enabled": True,
        "max_results": 5,
    }
    search = EnhancedSearchPlugin(config)
    await search.initialize()
    try:
        print("Enhanced Search Demo")
        print("===================")
        print("Type 'quit' or 'exit' to exit\n")
        while True:
            try:
                query = input("\nEnter search query: ").strip()
                if query.lower() in ("quit", "exit", "q"):
                    break
                if not query:
                    print("Please enter a search term")
                    continue
                print(f"\nSearching for: {query}")
                results = await search.process(query)
                if not results:
                    print("No results found.")
                    continue
                print(f"\nFound {len(results)} results:")
                for i, result in enumerate(results, 1):
                    print(f"\n{i}. {result.file_path} (Score: {result.score:.2f})")
                    print(f"   Type: {result.search_type}")
                    content = search.code_index[result.file_path]["content"]
                    preview = content[:100] + "..." if len(content) > 100 else content
                    print(f"   {preview}")
            except KeyboardInterrupt:
                print("\nUse 'quit' or 'exit' to quit")
                continue
            except Exception as e:
                logger.error(f"Error: {e}")
                continue
    except Exception as e:
        logger.error(f"Fatal error: {e}")
    finally:
        await search.cleanup()
        print("\nGoodbye!")


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\nExiting...")
        sys.exit(0)
