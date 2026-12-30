#!/usr/bin/env python3
"""
Unified Code RAG System
Automatically detects and uses available AI models (OpenAI or Grok)
"""

import asyncio
import json
import os
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional


class UnifiedCodeRAG:
    """Unified RAG that works with OpenAI or Grok"""

    def __init__(self):
        self.backend = None
        self.backend_type = None
        self._detect_and_initialize()

    def _detect_and_initialize(self):
        """Detect available AI backend and initialize"""
        # Check for OpenAI
        if os.getenv("OPENAI_API_KEY") and os.getenv("SUPABASE_URL"):
            try:
                from .supabase_code_rag import SupabaseCodeRAG

                self.backend = SupabaseCodeRAG()
                self.backend_type = "OpenAI"
                print("🤖 Using OpenAI + Supabase for RAG")
                return
            except ImportError:
                pass

        # Check for Grok
        if os.getenv("GROK_API_KEY") and os.getenv("SUPABASE_URL"):
            try:
                from .grok_supabase_rag import GrokSupabaseRAG

                self.backend = GrokSupabaseRAG()
                self.backend_type = "Grok"
                print("🧠 Using Grok + Supabase for RAG")
                return
            except ImportError:
                pass

        # Fallback to mock mode
        print("⚠️  No AI backend available - running in mock mode")
        self.backend_type = "Mock"

    async def search_code(self, query: str, **kwargs) -> List[Dict]:
        """Search code using available backend"""
        if self.backend_type == "Mock":
            return self._mock_search(query)

        if self.backend_type == "OpenAI":
            return await self.backend.search_code(query, **kwargs)

        if self.backend_type == "Grok":
            return await self.backend.search_code_with_grok(query, **kwargs)

        return []

    def _mock_search(self, query: str) -> List[Dict]:
        """Mock search based on filename matching"""
        try:
            with open("memory/code_sitemap.json", "r") as f:
                sitemap = json.load(f)
        except:
            return []

        results = []
        query_lower = query.lower()

        for file_path, file_data in sitemap["files"].items():
            file_name = Path(file_path).name.lower()
            if any(term in file_name for term in query_lower.split()):
                results.append(
                    {
                        "file_path": file_path,
                        "content": f"Mock result for {file_name}",
                        "similarity": 0.8,
                        "chunk_type": "file",
                    }
                )

        return results[:5]

    async def ask_about_code(self, query: str, **kwargs) -> str:
        """Ask AI about code"""
        if self.backend_type == "Mock":
            return f"Mock answer for: {query}\n\nSet up OpenAI or Grok API keys for real AI responses."

        if self.backend_type == "OpenAI":
            context = await self.backend.get_context_for_query(query)
            return f"OpenAI analysis for: {query}\n\nContext: {context[:500]}..."

        if self.backend_type == "Grok":
            return await self.backend.ask_grok_about_code(query)

        return "No AI backend available"

    async def index_code(self, **kwargs) -> int:
        """Index code using available backend"""
        if self.backend_type == "Mock":
            print("📝 Mock indexing - no backend available")
            return 0

        if self.backend_type == "OpenAI":
            return await self.backend.index_code_from_sitemap(**kwargs)

        if self.backend_type == "Grok":
            return await self.backend.index_code_with_grok(**kwargs)

        return 0

    def get_status(self) -> Dict[str, Any]:
        """Get current system status"""
        return {
            "backend_type": self.backend_type,
            "available_backends": {
                "OpenAI": bool(os.getenv("OPENAI_API_KEY")),
                "Grok": bool(os.getenv("GROK_API_KEY")),
                "Supabase": bool(os.getenv("SUPABASE_URL")),
            },
            "capabilities": self._get_capabilities(),
        }

    def _get_capabilities(self) -> List[str]:
        """Get available capabilities"""
        if self.backend_type == "Mock":
            return ["filename_search", "basic_stats"]

        capabilities = ["semantic_search", "code_embeddings", "vector_storage"]

        if self.backend_type == "Grok":
            capabilities.extend(["grok_chat", "real_time_analysis"])

        if self.backend_type == "OpenAI":
            capabilities.extend(["openai_embeddings", "gpt_analysis"])

        return capabilities


# CLI interface
async def main():
    """CLI for Unified RAG"""
    import argparse

    parser = argparse.ArgumentParser(
        description="Unified Code RAG (Auto-detects AI backend)"
    )
    parser.add_argument("action", choices=["status", "search", "ask", "index"])
    parser.add_argument("--query", help="Search query or question")

    args = parser.parse_args()

    try:
        rag = UnifiedCodeRAG()

        if args.action == "status":
            status = rag.get_status()
            print(f"🔧 RAG System Status")
            print(f"=" * 30)
            print(f"Backend: {status['backend_type']}")
            print(f"Available Backends:")
            for backend, available in status["available_backends"].items():
                status_icon = "✅" if available else "❌"
                print(f"  {status_icon} {backend}")
            print(f"Capabilities: {', '.join(status['capabilities'])}")

        elif args.action == "search":
            if not args.query:
                print("❌ --query required for search")
                return

            results = await rag.search_code(args.query)
            print(f"🔍 Results ({len(results)} found):")
            for result in results:
                print(f"📄 {Path(result['file_path']).name}")
                if "similarity" in result:
                    print(f"   🎯 Similarity: {result['similarity']:.3f}")

        elif args.action == "ask":
            if not args.query:
                print("❌ --query required for ask")
                return

            answer = await rag.ask_about_code(args.query)
            print(f"🤖 AI Answer:")
            print(f"=" * 30)
            print(answer)

        elif args.action == "index":
            count = await rag.index_code()
            print(f"📚 Indexed {count} code chunks")

    except Exception as e:
        print(f"❌ Error: {e}")


if __name__ == "__main__":
    asyncio.run(main())
