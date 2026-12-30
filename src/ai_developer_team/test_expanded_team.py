#!/usr/bin/env python3
"""
Test the Expanded AI Developer Team with Terminal Operator and IDE Integrator
"""

import asyncio
from pathlib import Path

from .team_coordinator import AIDeveloperTeam


async def test_expanded_team():
    """Test the Expanded AI Developer Team"""
    workspace = Path(".")
    team = AIDeveloperTeam(workspace)

    print("🚀 Testing Expanded AI Developer Team")
    print("=" * 60)
    print("🆕 New Team Members:")
    print("   💻 Terminal Operator - Shell & Git")
    print("   🛠️ IDE Integrator - Code Polish")
    print("=" * 60)

    # Define a project that needs infrastructure
    requirements = [
        "Create a new microservice for payment processing",
        "Set up git repository structure",
        "Implement Stripe integration",
        "Ensure code is fully typed and documented for PyCharm",
    ]

    # Execute with AI team
    result = await team.create_project("Payment Microservice", requirements)
    print(f"\n🎉 {result}")

    # Show team performance
    team_status = team.get_team_status()
    print(f"\n📊 Team Performance:")

    # Highlight new agents
    for agent_id in ["terminal_operator", "ide_integrator"]:
        agent = team_status["team_members"][agent_id]
        print(f"   ✨ {agent['name']}: {agent['tasks_completed']} tasks completed")

    print(f"\n   Total Success Rate: {team_status['team_metrics']['success_rate']:.1%}")

    print("\n🌟 Expanded Team Test Complete!")


if __name__ == "__main__":
    asyncio.run(test_expanded_team())
