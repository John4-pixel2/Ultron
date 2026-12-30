#!/usr/bin/env python3
"""
Demo script to test the Harvester Agent capabilities.
"""

import asyncio
import sys
from pathlib import Path

# Add project root to path
PROJECT_ROOT = Path(__file__).parent
sys.path.insert(0, str(PROJECT_ROOT))

from src.ai.knowledge.harvester import HarvesterAgent


async def demo_harvester():
    """Demonstrate Harvester capabilities with multiple URLs."""
    print("🌾 Knowledge Harvester Demo")
    print("=" * 50)

    harvester = HarvesterAgent(PROJECT_ROOT)

    # Test URLs
    test_urls = [
        "https://raw.githubusercontent.com/VoltAgent/awesome-agent-skills/main/README.md",
        "https://raw.githubusercontent.com/streamlit/streamlit/master/README.md",
        "https://raw.githubusercontent.com/fastapi/fastapi/master/README.md",
    ]

    for i, url in enumerate(test_urls, 1):
        print(f"\n📡 Test {i}: {url}")
        print("-" * 40)

        result = await harvester.harvest(url)

        if result.get("success"):
            insight = result.get("insight", {})
            print("✅ Harvest successful!")

            # Show key insights
            if "summary" in insight:
                print(f"📝 Summary: {insight['summary'][:100]}...")

            if "skills" in insight:
                print(f"🛠️  Skills found: {len(insight['skills'])}")
                for skill in insight["skills"][:3]:
                    print(f"   • {skill}")

            if "tools" in insight:
                print(f"🔧 Tools mentioned: {len(insight['tools'])}")
                for tool in insight["tools"][:3]:
                    print(f"   • {tool}")

        else:
            print(f"❌ Harvest failed: {result.get('error')}")

    # Show final summary
    print(f"\n📊 Final Summary:")
    print("=" * 30)

    # Check knowledge base
    kb_data = harvester.knowledge_manager._load_kb()
    external_insights = kb_data.get("external_insights", [])

    print(f"Total sources harvested: {len(external_insights)}")
    print(f"Knowledge base updated: {kb_data['metadata']['last_updated']}")

    print("\n🎉 Demo completed!")


if __name__ == "__main__":
    asyncio.run(demo_harvester())
