#!/usr/bin/env python3
"""
Quick Test Script - CrewAI Parallel Harvester
Ready to run immediately!
"""

import asyncio
import sys
from pathlib import Path

# Add project root to path
PROJECT_ROOT = Path(__file__).parent
sys.path.insert(0, str(PROJECT_ROOT))


async def quick_test():
    """Quick test of the CrewAI Parallel Harvester"""
    print("🚀 QUICK TEST - CrewAI Parallel Harvester")
    print("=" * 60)

    try:
        # Import the latest phase (Phase 4 - Production)
        from src.ai.crewai_parallel_harvester_phase4 import (
            ProductionConfig,
            ProductionHarvester,
        )

        # Initialize with production config
        config = ProductionConfig(
            max_concurrent_batches=3,
            cache_size=100,
            enable_monitoring=True,
            health_check_interval=5,
        )

        harvester = ProductionHarvester(PROJECT_ROOT, config)
        print("✅ Production Harvester initialized successfully!")

        # Test sources (real, publicly accessible)
        test_sources = [
            "https://docs.python.org/3/",
            "https://git1file.com/langchain-ai/langchain",
            "https://docs.crewai.com/",
            "https://git1file.com/openai/openai-python",
            "https://httpbin.org/html",
            "https://httpbin.org/json",
        ]

        print(f"\n📋 Testing with {len(test_sources)} real sources...")

        # Run production harvest
        results = await harvester.harvest_production(
            test_sources,
            options={
                "batch_size": 3,
                "enable_caching": True,
                "save_to_knowledge_base": True,
                "generate_reports": True,
            },
        )

        # Display results
        print(f"\n🎯 RESULTS:")
        print(f"   Session ID: {results['session_id'][:8]}")
        print(f"   Execution Time: {results['execution_time']:.2f}s")
        print(f"   Sources Harvested: {results['sources_harvested']}")
        print(f"   Health Status: {results['health_status']['status']}")

        # Performance metrics
        perf = results["production_reports"]["performance"]
        print(f"\n📊 PERFORMANCE:")
        print(f"   Throughput: {perf['throughput']:.2f} sources/sec")
        print(f"   Cache Efficiency: {perf['cache_efficiency']:.2%}")
        print(f"   Load Balance: {perf['load_balance_efficiency']:.2%}")

        # Knowledge metrics
        knowledge = results["production_reports"]["knowledge"]
        print(f"\n🧠 KNOWLEDGE:")
        print(f"   Sources Analyzed: {knowledge['sources_analyzed']}")
        print(f"   Technologies Found: {len(knowledge['technologies_discovered'])}")
        print(f"   Confidence Score: {knowledge['confidence_score']:.2f}")

        # Cache stats
        cache_stats = results["optimized_results"]["cache_stats"]
        print(f"\n💾 CACHE:")
        print(f"   Hit Rate: {cache_stats['hit_rate']:.2%}")
        print(f"   Size: {cache_stats['size']}/{cache_stats['max_size']}")

        print(f"\n✅ TEST COMPLETE - System is working!")
        print(f"📊 Dashboard data available for monitoring")

        return True

    except Exception as e:
        print(f"❌ Test failed: {e}")
        import traceback

        traceback.print_exc()
        return False


if __name__ == "__main__":
    success = asyncio.run(quick_test())
    if success:
        print(f"\n🎉 CrewAI Parallel Harvester is READY TO USE!")
    else:
        print(f"\n⚠️  Some components may need configuration")
