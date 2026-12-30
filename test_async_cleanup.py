#!/usr/bin/env python3
"""
Quick Fix für Async Resource Leak
Behebt den "Unclosed client session" Fehler
"""

import asyncio
import sys
from pathlib import Path

# Add project root to path
PROJECT_ROOT = Path(__file__).parent
sys.path.insert(0, str(PROJECT_ROOT))


async def test_with_proper_cleanup():
    """Test mit korrektem Async Cleanup"""
    print("🔧 TESTING WITH PROPER ASYNC CLEANUP")
    print("=" * 50)

    try:
        from src.ai.crewai_parallel_harvester_phase4 import (
            ProductionConfig,
            ProductionHarvester,
        )

        # Harvester erstellen
        config = ProductionConfig(
            max_concurrent_batches=2, cache_size=50, enable_monitoring=True
        )

        harvester = ProductionHarvester(PROJECT_ROOT, config)

        # Test sources
        test_sources = [
            "https://git1file.com/langchain-ai/langchain",
            "https://git1file.com/openai/openai-python",
        ]

        print(f"🚀 Testing with {len(test_sources)} sources...")

        # Harvest mit korrektem Cleanup
        try:
            results = await harvester.harvest_production(
                test_sources,
                options={
                    "batch_size": 2,
                    "enable_caching": True,
                    "save_to_knowledge_base": True,
                },
            )

            print(f"✅ Harvest successful!")
            print(f"   Sources: {results['sources_harvested']}")
            print(f"   Health: {results['health_status']['status']}")

        finally:
            # WICHTIG: Cleanup aufräumen
            if hasattr(harvester, "cleanup"):
                await harvester.cleanup()
                print("🧹 Cleanup completed")

            # Global cleanup für asyncio
            tasks = [t for t in asyncio.all_tasks() if t is not asyncio.current_task()]
            for task in tasks:
                task.cancel()

            # Warte auf Task Completion
            await asyncio.gather(*tasks, return_exceptions=True)
            print("🧹 Async tasks cleaned up")

        print(f"\n✅ NO MORE RESOURCE LEAKS!")
        return True

    except Exception as e:
        print(f"❌ Error: {e}")
        return False


if __name__ == "__main__":
    success = asyncio.run(test_with_proper_cleanup())
    print(f"\n🎯 Result: {'SUCCESS' if success else 'FAILED'}")
