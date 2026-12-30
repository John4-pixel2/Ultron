"""
Harvester Commands for Manager AI Integration.

Provides command interface for the Harvester Agent.
"""

import asyncio
import sys
from pathlib import Path
from typing import Any, Dict, List

# Add project root to path
PROJECT_ROOT = Path(__file__).parent.parent.parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from src.ai.knowledge.harvester import HarvesterAgent


class HarvesterCommands:
    """Command interface for Harvester Agent."""

    def __init__(self):
        self.harvester = HarvesterAgent(PROJECT_ROOT)

    async def learn_from_url(self, url: str) -> Dict[str, Any]:
        """
        Command: Learn from external URL.

        Usage: "Learn from https://git1file.com/user/repo"
        """
        print(f"🧠 Manager AI: Switching to Research Mode...")
        print(f"🌾 Harvesting knowledge from: {url}")

        result = await self.harvester.harvest(url)

        if result.get("success"):
            insight = result.get("insight", {})

            # Generate Manager AI response
            response = {
                "status": "success",
                "message": f"✅ Successfully harvested knowledge from {url}",
                "insights": {
                    "summary": insight.get("summary", "No summary available")[:200],
                    "skills_found": len(insight.get("skills", [])),
                    "tools_found": len(insight.get("tools", [])),
                    "key_skills": insight.get("skills", [])[:5],
                    "key_tools": insight.get("tools", [])[:5],
                },
                "recommendations": self._generate_manager_recommendations(insight, url),
            }

            print(f"🎯 Found {response['insights']['skills_found']} new skills")
            print(f"🔧 Discovered {response['insights']['tools_found']} useful tools")

            return response
        else:
            return {
                "status": "error",
                "message": f"❌ Failed to harvest from {url}: {result.get('error')}",
            }

    def _generate_manager_recommendations(
        self, insight: Dict[str, Any], url: str
    ) -> List[str]:
        """Generate Manager AI recommendations based on harvested insights."""
        recommendations = []

        skills = insight.get("skills", [])
        tools = insight.get("tools", [])

        if skills:
            recommendations.append(
                f"Consider implementing {skills[0]} patterns in our codebase"
            )

        if tools:
            recommendations.append(f"Evaluate {tools[0]} for potential integration")

        if "dashboard" in url.lower() or "ui" in url.lower():
            recommendations.append("Apply these insights to enhance our dashboard")

        if "api" in url.lower():
            recommendations.append("Review our API design based on these patterns")

        recommendations.append("Schedule team review of harvested knowledge")

        return recommendations[:3]  # Limit to 3 recommendations

    def get_harvest_summary(self) -> Dict[str, Any]:
        """Get summary of all harvested knowledge."""
        return self.harvester.get_harvest_summary()

    async def research_mode(self, query: str) -> Dict[str, Any]:
        """
        Command: Research Mode - analyze query and suggest URLs.

        Usage: "Research autonomous agent frameworks"
        """
        print(f"🔍 Manager AI: Entering Research Mode for: {query}")

        # For now, suggest some relevant URLs based on query
        suggestions = self._suggest_urls(query)

        return {
            "status": "research_suggestions",
            "query": query,
            "suggested_urls": suggestions,
            "message": f"📚 Found {len(suggestions)} relevant sources to harvest",
        }

    def _suggest_urls(self, query: str) -> List[Dict[str, str]]:
        """Suggest URLs based on query keywords."""
        query_lower = query.lower()
        suggestions = []

        # Keyword-based URL suggestions
        if "agent" in query_lower:
            suggestions.append(
                {
                    "url": "https://raw.githubusercontent.com/VoltAgent/awesome-agent-skills/main/README.md",
                    "reason": "Comprehensive agent skills collection",
                }
            )

        if "dashboard" in query_lower or "ui" in query_lower:
            suggestions.append(
                {
                    "url": "https://raw.githubusercontent.com/streamlit/streamlit/master/README.md",
                    "reason": "Modern dashboard framework",
                }
            )

        if "api" in query_lower:
            suggestions.append(
                {
                    "url": "https://raw.githubusercontent.com/fastapi/fastapi/master/README.md",
                    "reason": "High-performance API framework",
                }
            )

        if "autonomous" in query_lower:
            suggestions.append(
                {
                    "url": "https://raw.githubusercontent.com/openai/openai-python/main/README.md",
                    "reason": "AI integration patterns",
                }
            )

        return suggestions[:3]  # Limit to 3 suggestions


# Manager AI Integration Example
async def manager_ai_process_command(command: str) -> Dict[str, Any]:
    """
    Simulate Manager AI processing Harvester commands.

    Examples:
    - "Learn from https://git1file.com/user/repo"
    - "Research autonomous agent frameworks"
    - "Show harvest summary"
    """
    harvester_cmd = HarvesterCommands()

    command_lower = command.lower()

    if "learn from" in command_lower and "http" in command:
        # Extract URL
        url_start = command.find("http")
        url = command[url_start:].strip()
        return await harvester_cmd.learn_from_url(url)

    elif "research" in command_lower:
        # Extract query
        query = command.replace("research", "").strip()
        return await harvester_cmd.research_mode(query)

    elif "summary" in command_lower:
        summary = harvester_cmd.get_harvest_summary()
        return {"status": "summary", "message": "📊 Harvest Summary", "data": summary}

    else:
        return {
            "status": "unknown_command",
            "message": f"❓ Unknown command: {command}",
            "suggestions": [
                "Try: 'Learn from <URL>'",
                "Try: 'Research <topic>'",
                "Try: 'Show harvest summary'",
            ],
        }


# Demo function
async def demo_manager_ai():
    """Demo Manager AI with Harvester integration."""
    print("🤖 Manager AI with Harvester Integration Demo")
    print("=" * 60)

    commands = [
        "Learn from https://raw.githubusercontent.com/VoltAgent/awesome-agent-skills/main/README.md",
        "Research autonomous agent frameworks",
        "Show harvest summary",
    ]

    for command in commands:
        print(f"\n🎙️  User: {command}")
        print("-" * 40)

        response = await manager_ai_process_command(command)

        print(f"🤖 Manager AI: {response['message']}")

        if response["status"] == "success":
            insights = response.get("insights", {})
            print(f"   📝 Summary: {insights.get('summary', 'N/A')}")
            print(f"   🛠️  Skills: {insights.get('skills_found', 0)} found")
            print(f"   🔧 Tools: {insights.get('tools_found', 0)} found")

            recommendations = response.get("recommendations", [])
            if recommendations:
                print("   💡 Recommendations:")
                for rec in recommendations:
                    print(f"      • {rec}")

        elif response["status"] == "research_suggestions":
            suggestions = response.get("suggested_urls", [])
            if suggestions:
                print("   📚 Suggested sources:")
                for suggestion in suggestions:
                    print(f"      • {suggestion['url']}")
                    print(f"        Reason: {suggestion['reason']}")

        elif response["status"] == "summary":
            data = response.get("data", {})
            print(f"   📊 Total sources: {data.get('total_sources', 0)}")
            print(f"   🧠 Total concepts: {data.get('total_concepts', 0)}")
            print(f"   🔧 Total tools: {data.get('total_tools', 0)}")

    print("\n🎉 Manager AI Demo completed!")


if __name__ == "__main__":
    asyncio.run(demo_manager_ai())
