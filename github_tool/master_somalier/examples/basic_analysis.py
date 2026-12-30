#!/usr/bin/env python3
"""
Basic Master Somalier Example

Demonstrates basic usage of the Master Somalier for technology analysis.
"""

import asyncio

from master_somalier import MasterSomalier


async def basic_analysis():
    """Basic technology analysis example."""

    # Initialize the sommelier
    sommelier = MasterSomalier()

    # Define your query
    query = "What are the biggest potentials in our current system?"

    # Specify your role
    user_role = "manager"

    # Run analysis
    print(f"🔍 Analyzing: {query}")
    print(f"👤 User Role: {user_role}")
    print("-" * 60)

    try:
        result = await sommelier.analyze_potentials(query, user_role)

        if result["success"]:
            print("✅ Analysis completed successfully!")

            # Display strategic recommendations
            recommendations = result.get("strategic_recommendations", [])
            if recommendations:
                print("\n🎯 Strategic Recommendations:")
                for i, rec in enumerate(recommendations, 1):
                    print(f"   {i}. {rec['title']} ({rec['priority']})")
                    print(f"      → {rec['description']}")
                    print(f"      → Timeline: {rec['timeline']}")
                    print()

            # Display implementation roadmap
            roadmap = result.get("implementation_roadmap", {})
            if roadmap:
                print("🗺️ Implementation Roadmap:")
                for phase_name, phase_info in roadmap.items():
                    print(f"   📋 {phase_name.replace('_', ' ').title()}")
                    print(f"      → Timeline: {phase_info['timeline']}")
                    print(f"      → Objectives: {len(phase_info['objectives'])}")
                    print()
        else:
            print(f"❌ Analysis failed: {result.get('error', 'Unknown error')}")

    except Exception as e:
        print(f"❌ Unexpected error: {e}")


if __name__ == "__main__":
    asyncio.run(basic_analysis())
