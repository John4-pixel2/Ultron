"""
The Harvester Agent.

Responsible for ingesting external knowledge (URLs, Repos) and distilling it into
actionable insights for the AQUAL system.
"""

import asyncio
import json
import logging
import sys
import urllib.error
import urllib.request
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List

from dotenv import load_dotenv

# Add project root to path
PROJECT_ROOT = Path(__file__).parent.parent.parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

# Load environment variables
load_dotenv(PROJECT_ROOT / ".env")

from src.ai.knowledge.knowledge_manager import KnowledgeManager

# We need the AI client to distill information
try:
    from src.ai.grok_interface_clean import GrokAPIClient
except ImportError:
    GrokAPIClient = None

logger = logging.getLogger("Harvester")


class HarvesterAgent:
    def __init__(self, project_root: Path):
        self.project_root = project_root
        self.knowledge_manager = KnowledgeManager(project_root)
        self.client = GrokAPIClient() if GrokAPIClient else None

    def fetch_content(self, url: str) -> str:
        """Fetches raw content from a URL using urllib."""
        try:
            # Simple heuristic for GitHub URLs to get raw content if possible
            if "github.com" in url and "blob" in url:
                raw_url = url.replace(
                    "github.com", "raw.githubusercontent.com"
                ).replace("/blob/", "/")
            else:
                raw_url = url

            # Create request with user agent
            req = urllib.request.Request(raw_url)
            req.add_header("User-Agent", "Knowledge-Harvester/1.0")

            with urllib.request.urlopen(req, timeout=30) as response:
                content = response.read().decode("utf-8", errors="ignore")
                return content[:10000]  # Limit content size for now

        except urllib.error.HTTPError as e:
            return f"Error: HTTP {e.code} - {e.reason}"
        except urllib.error.URLError as e:
            return f"Error: URL Error - {e.reason}"
        except Exception as e:
            return f"Error fetching URL: {e}"

    async def distill_insight(self, content: str, source_url: str) -> Dict[str, Any]:
        """Uses AI to extract key insights from the content."""
        if not self.client:
            return {
                "summary": "AI Client unavailable. Raw content fetched.",
                "skills": [],
                "tools": [],
                "relevance": "Unknown",
            }

        system_prompt = """
        You are a 'Knowledge Distiller'. Your task is to analyze technical content (code, documentation, articles) and extract actionable insights for a software development team.

        Identify:
        1. Key Concepts (What is this?)
        2. New Skills (What can we learn?)
        3. Tools/Libraries (What can we use?)
        4. Relevance (How does this apply to an autonomous AI banking platform?)

        Output JSON.
        """

        user_prompt = f"""
        Source: {source_url}
        Content:
        {content[:4000]}... (truncated)

        Distill this into a structured insight.
        """

        # Use the synchronous get_json_response in a thread if needed, or direct if async supported
        # GrokAPIClient.get_json_response is synchronous in our clean implementation
        response = await asyncio.to_thread(
            self.client.get_json_response, system_prompt, user_prompt
        )

        if response.get("success"):
            return response.get("content")
        else:
            return {
                "error": "Failed to distill content",
                "details": response.get("error"),
            }

    async def harvest(self, url: str) -> Dict[str, Any]:
        """Main entry point: Fetch -> Distill -> Store."""
        print(f"🌾 Harvesting: {url}")

        content = await asyncio.to_thread(self.fetch_content, url)

        if content.startswith("Error"):
            print(f"❌ {content}")
            return {"success": False, "error": content}

        print("⚗️  Distilling insights (using Real AI)...")
        insight = await self.distill_insight(content, url)

        # Store in Knowledge Base
        entry = {
            "type": "external_knowledge",
            "source": url,
            "insight": insight,
            "timestamp": datetime.now().isoformat(),
        }

        self._save_to_kb(entry)

        print("✅ Insight harvested and stored.")
        # Print a preview of what was learned
        if isinstance(insight, dict):
            print("\n🧠 Learned Concepts:")
            print(json.dumps(insight.get("Key Concepts", "N/A"), indent=2))

        return {"success": True, "insight": insight}

    def _save_to_kb(self, entry: Dict[str, Any]):
        """Helper to save generic insights."""
        # Load existing KB
        kb_data = self.knowledge_manager._load_kb()

        if "external_insights" not in kb_data:
            kb_data["external_insights"] = []

        kb_data["external_insights"].append(entry)
        self.knowledge_manager._save_kb(kb_data)

    def get_harvest_summary(self) -> Dict[str, Any]:
        """Get summary of harvested knowledge."""
        kb_data = self.knowledge_manager._load_kb()
        external_insights = kb_data.get("external_insights", [])

        total_concepts = sum(
            len(insight.get("insight", {}).get("skills", []))
            for insight in external_insights
        )
        total_tools = sum(
            len(insight.get("insight", {}).get("tools", []))
            for insight in external_insights
        )

        return {
            "total_sources": len(external_insights),
            "total_concepts": total_concepts,
            "total_tools": total_tools,
            "last_updated": kb_data.get("metadata", {}).get("last_updated"),
            "recent_sources": [insight["source"] for insight in external_insights[-5:]],
        }


async def main():
    # Test run
    harvester = HarvesterAgent(PROJECT_ROOT)
    # Example: Awesome Agent Skills
    url = "https://raw.githubusercontent.com/VoltAgent/awesome-agent-skills/main/README.md"
    await harvester.harvest(url)


if __name__ == "__main__":
    asyncio.run(main())
