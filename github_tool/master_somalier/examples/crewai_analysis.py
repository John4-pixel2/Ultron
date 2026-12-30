#!/usr/bin/env python3
"""
CrewAI Integration Example

Demonstrates CrewAI integration for multi-agent analysis.
"""

import asyncio

from master_somalier import MasterSomalier
from master_somalier.integrations import CrewAIIntegration


async def crewai_analysis():
    """CrewAI-powered analysis example."""

    # Initialize the sommelier
    sommelier = MasterSomalier()

    # Add CrewAI integration
    crewai = CrewAIIntegration(sommelier)
    sommelier.add_integration(crewai)

    # Define complex query
    query = "Analyze our technology stack for scalability and innovation opportunities"

    # Specify analysis type
    analysis_type = "scalability_innovation"

    print(f"🤖 Running CrewAI Analysis")
    print(f"🔍 Query: {query}")
    print(f"📊 Analysis Type: {analysis_type}")
    print("-" * 60)

    try:
        # Run CrewAI analysis
        result = await crewai.run_analysis(query, analysis_type)

        if result["success"]:
            print("✅ CrewAI analysis completed successfully!")
            print(f"📊 Result: {result['result']}")
        else:
            print(f"❌ CrewAI analysis failed: {result.get('error', 'Unknown error')}")

    except Exception as e:
        print(f"❌ Unexpected error: {e}")


if __name__ == "__main__":
    asyncio.run(crewai_analysis())
