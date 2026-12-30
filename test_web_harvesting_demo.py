#!/usr/bin/env python3
"""
Web Harvesting Demo - Test SourceManager Integration with Master Somalier System
"""

import asyncio
from pathlib import Path

from master_somalier_system import MasterSomalierSystem


async def demo_web_harvesting():
    """Demonstrate web harvesting capabilities."""
    print("🌾 Web Harvesting Demo - Master Somalier System")
    print("=" * 60)

    system = MasterSomalierSystem(Path("."))

    # Test 1: Sabrina.dev Analysis (Special Case)
    print("\n🎯 Test 1: Sabrina.dev Automation Workflows")
    print("-" * 40)
    response1 = await system.process_user_request(
        "Analyze sabrina.dev automation workflows", "manager"
    )

    print(f"✅ Success: {response1.confidence:.1%} confidence")
    print(f"🌐 Web Harvesting: {response1.metadata.get('web_harvesting', False)}")
    print(f"📊 Source: {response1.metadata.get('source_analyzed', 'None')}")
    print(f"🤖 Agents: {', '.join(response1.contributing_agents)}")

    # Test 2: Direct URL Harvesting
    print("\n🌾 Test 2: Direct GitHub Repository Analysis")
    print("-" * 40)
    response2 = await system.process_user_request(
        "Harvest insights from https://git1file.com/langchain-ai/langchain for our system",
        "developer",
    )

    print(f"✅ Success: {response2.confidence:.1%} confidence")
    print(f"🌐 Web Harvesting: {response2.metadata.get('web_harvesting', False)}")
    print(f"📊 Source: {response2.metadata.get('source_analyzed', 'None')}")
    print(f"🤖 Agents: {', '.join(response2.contributing_agents)}")

    # Test 3: General Request (No Harvesting)
    print("\n📝 Test 3: General Request (No Web Harvesting)")
    print("-" * 40)
    response3 = await system.process_user_request(
        "Explain the benefits of microservices architecture", "developer"
    )

    print(f"✅ Success: {response3.confidence:.1%} confidence")
    print(f"🌐 Web Harvesting: {response3.metadata.get('web_harvesting', False)}")
    print(f"📊 Source: {response3.metadata.get('source_analyzed', 'None')}")
    print(f"🤖 Agents: {', '.join(response3.contributing_agents)}")

    # Summary
    print("\n📈 Summary")
    print("-" * 40)
    total_requests = 3
    harvesting_requests = sum(
        1
        for r in [response1, response2, response3]
        if r.metadata.get("web_harvesting", False)
    )

    print(f"Total Requests: {total_requests}")
    print(f"Web Harvesting Requests: {harvesting_requests}")
    print(f"Harvesting Success Rate: {harvesting_requests/total_requests:.1%}")

    # Show action items from harvesting requests
    print("\n🎯 Action Items from Harvesting:")
    print("-" * 40)
    for i, response in enumerate([response1, response2], 1):
        if response.metadata.get("web_harvesting", False):
            print(f"\nRequest {i}:")
            for item in response.action_items:
                if item.get("responsible_agent") == "source_manager":
                    print(f"  🌾 {item['action']} ({item['priority']})")
                else:
                    print(f"  🤖 {item['action']} ({item['priority']})")

    print("\n✅ Web Harvesting Demo Complete!")
    print("The Master Somalier System now has integrated web harvesting capabilities.")
    print(
        "It can analyze external sources and learn from them for enhanced decision-making."
    )


if __name__ == "__main__":
    asyncio.run(demo_web_harvesting())
