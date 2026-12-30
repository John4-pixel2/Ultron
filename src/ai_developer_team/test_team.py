#!/usr/bin/env python3
"""
Test the AI Developer Team
"""

import asyncio
from pathlib import Path

from .team_coordinator import AIDeveloperTeam


async def test_ai_team():
    """Test the AI Developer Team with a sample project"""
    workspace = Path(".")
    team = AIDeveloperTeam(workspace)

    print("🚀 Testing AI Developer Team")
    print("=" * 60)

    # Define a challenging project
    requirements = [
        "Build an AI-powered customer service platform",
        "Include real-time chat with AI responses",
        "Add customer analytics dashboard",
        "Implement multi-language support",
        "Ensure enterprise-grade security",
        "Optimize for high performance",
    ]

    # Execute with AI team
    result = await team.create_project("AI Customer Service Platform", requirements)
    print(f"\n🎉 {result}")

    # Show team performance
    team_status = team.get_team_status()
    print(f"\n📊 Team Performance:")
    print(f"   Success Rate: {team_status['team_metrics']['success_rate']:.1%}")
    print(f"   Tasks Completed: {team_status['team_metrics']['completed_tasks']}")

    print("\n🌟 AI Developer Team Test Complete!")


if __name__ == "__main__":
    asyncio.run(test_ai_team())
