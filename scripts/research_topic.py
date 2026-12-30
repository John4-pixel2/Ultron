"""
Strategic Research Agent.

Queries the Knowledge Base and uses AI to synthesize strategic insights.
"""

import asyncio
import json
import sys
from pathlib import Path

from dotenv import load_dotenv

# Add project root to path
PROJECT_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

# Load environment variables
load_dotenv(PROJECT_ROOT / ".env")

from src.ai.grok_interface_clean import GrokAPIClient
from src.ai.knowledge.knowledge_manager import KnowledgeManager


async def research_topic(topic: str):
    print(f"🕵️  Researching topic: '{topic}'...")

    km = KnowledgeManager(PROJECT_ROOT)
    client = GrokAPIClient()

    # 1. Retrieve raw knowledge
    # We need to enhance get_relevant_knowledge to search external_insights too
    kb_data = km._load_kb()
    relevant_insights = []

    for entry in kb_data.get("external_insights", []):
        # Simple keyword match for now
        content_str = json.dumps(entry.get("insight", {}))
        if (
            topic.lower() in content_str.lower()
            or topic.lower() in entry.get("source", "").lower()
        ):
            relevant_insights.append(entry)

    if not relevant_insights:
        print(f"❌ No direct knowledge found for '{topic}'.")
        print("💡 Suggestion: Use the Harvester to learn about this topic first.")
        return

    print(f"📚 Found {len(relevant_insights)} relevant sources.")

    # 2. Synthesize insights using AI
    print("🧠 Synthesizing strategic summary...")

    context = json.dumps([i["insight"] for i in relevant_insights], indent=2)

    system_prompt = """
    You are a Strategic AI Advisor. Your goal is to analyze raw research data and provide a high-level strategic summary.

    Focus on:
    1. What are the key opportunities?
    2. What are the risks?
    3. How can we apply this to our project (Autonomous Banking Platform)?

    Output Format: Markdown.
    """

    user_prompt = f"""
    Topic: {topic}

    Raw Research Data:
    {context}

    Provide a strategic analysis.
    """

    # Use to_thread for sync client method
    response = await asyncio.to_thread(
        client.get_text_response, system_prompt, user_prompt
    )

    if response.get("success"):
        print("\n" + "=" * 60)
        print("🎓 STRATEGIC ANALYSIS")
        print("=" * 60)
        print(response.get("content"))
        print("=" * 60)
    else:
        print(f"❌ AI Synthesis failed: {response.get('error')}")


if __name__ == "__main__":
    if len(sys.argv) > 1:
        topic = " ".join(sys.argv[1:])
    else:
        topic = "agent skills"  # Default topic

    asyncio.run(research_topic(topic))
