#!/usr/bin/env python3
"""
FAST Groq RAG - Optimized for speed
Uses your existing Groq client with intelligent filtering
"""

import json
import os
from pathlib import Path
from typing import Any, Dict, List

# Use ONLY your existing AgentFactory
from src.ai.agent_factory import AgentFactory


class GroqRAGFast:
    """
    Fast RAG that minimizes Groq API calls while maximizing accuracy
    """

    def __init__(self):
        print("🚀 Initializing FAST RAG with existing Groq...")

        # Use your existing AgentFactory
        self.agent_factory = AgentFactory()
        self.groq_client = self.agent_factory.get_primary_client()

        print(f"✅ Groq Client: {self.groq_client.__class__.__name__}")
        print(f"✅ Model: {self.groq_client.model}")
        print(f"✅ Available: {self.groq_client.is_available()}")

    def load_code_sitemap(self) -> Dict[str, Any]:
        """Load your existing code sitemap"""
        sitemap_path = Path("memory/code_sitemap.json")
        if sitemap_path.exists():
            with open(sitemap_path, "r") as f:
                return json.load(f)
        return {}

    def search_fast(self, query: str, top_k: int = 5) -> List[Dict[str, Any]]:
        """Fast search with minimal Groq calls"""
        sitemap = self.load_code_sitemap()
        if not sitemap:
            return []

        print(f"🔍 Fast searching 669 files...")
        query_lower = query.lower()

        # Step 1: Quick filename/function/class matching (no API calls)
        candidates = []
        for file_path, file_data in sitemap.get("files", {}).items():
            score = 0
            file_name = Path(file_path).name.lower()

            # Filename matching
            if any(term in file_name for term in query_lower.split()):
                score += 1.0

            # Function name matching
            for func in file_data.get("functions", []):
                if any(term in func.lower() for term in query_lower.split()):
                    score += 0.5

            # Class name matching
            for cls in file_data.get("classes", []):
                if any(term in cls.lower() for term in query_lower.split()):
                    score += 0.5

            if score > 0:
                try:
                    with open(file_path, "r", encoding="utf-8") as f:
                        content = f.read()[:500]  # First 500 chars

                    candidates.append(
                        {
                            "file_path": file_path,
                            "file_name": Path(file_path).name,
                            "content_preview": content,
                            "quick_score": score,
                            "functions": file_data.get("functions", []),
                            "classes": file_data.get("classes", []),
                            "size_lines": file_data.get("size_lines", 0),
                        }
                    )
                except Exception as e:
                    print(f"⚠️  Could not read {file_path}: {e}")

        # Step 2: Sort by quick score (no API calls)
        candidates.sort(key=lambda x: x["quick_score"], reverse=True)
        top_candidates = candidates[:10]  # Only analyze top 10

        print(f"📊 Analyzing top {len(top_candidates)} candidates with Groq...")

        # Step 3: Use Groq only on top candidates (minimal API calls)
        for i, candidate in enumerate(top_candidates):
            try:
                prompt = f"""Rate this file's relevance to: "{query}"
File: {candidate['file_name']}
Functions: {', '.join(candidate['functions'][:3])}
Classes: {', '.join(candidate['classes'][:3])}
Preview: {candidate['content_preview'][:200]}

Rate 0.0-1.0 (number only):"""

                response = self.groq_client.get_text_response(
                    "You are a helpful AI assistant.", prompt
                )

                if response.get("success"):
                    content = response.get("content", "").strip()
                    try:
                        groq_score = float(content)
                        candidate["final_score"] = candidate["quick_score"] + groq_score
                    except ValueError:
                        candidate["final_score"] = candidate["quick_score"]
                else:
                    candidate["final_score"] = candidate["quick_score"]

                print(
                    f"   ✅ Analyzed {i+1}/{len(top_candidates)}: {candidate['file_name']}"
                )

            except Exception as e:
                print(f"   ⚠️  Failed to analyze {candidate['file_name']}: {e}")
                candidate["final_score"] = candidate["quick_score"]

        # Step 4: Final sorting
        # Ensure all candidates have final_score
        for candidate in candidates:
            if "final_score" not in candidate:
                candidate["final_score"] = candidate.get("quick_score", 0)

        candidates.sort(key=lambda x: x["final_score"], reverse=True)
        return candidates[:top_k]

    def ask_about_results(self, query: str, results: List[Dict]) -> str:
        """Ask Groq about search results"""
        if not results:
            return "No relevant code found."

        try:
            context_parts = [f"Question: {query}\n"]
            context_parts.append("Most relevant files:\n")

            for i, result in enumerate(results[:3], 1):
                context_parts.append(f"{i}. {result['file_name']}")
                context_parts.append(f"   Score: {result['final_score']:.2f}")
                context_parts.append(
                    f"   Functions: {', '.join(result['functions'][:5])}"
                )
                context_parts.append(f"   Classes: {', '.join(result['classes'][:5])}")
                context_parts.append(
                    f"   Preview: {result['content_preview'][:200]}..."
                )
                context_parts.append("")

            context = "\n".join(context_parts)

            prompt = f"""Based on these search results, answer the question comprehensively:

{context}

Provide a detailed, helpful answer about the code."""

            response = self.groq_client.get_text_response(
                "You are a helpful AI assistant that analyzes code.", prompt
            )

            if response.get("success"):
                return response.get("content", "No response generated")
            else:
                return f"Analysis failed: {response.get('error', 'Unknown error')}"

        except Exception as e:
            return f"Failed to get Groq response: {e}"

    def get_status(self) -> Dict[str, Any]:
        """Get system status"""
        factory_health = self.agent_factory.get_health_summary()
        sitemap = self.load_code_sitemap()

        return {
            "fast_rag_ready": True,
            "agent_factory": factory_health,
            "groq_client": {
                "name": self.groq_client.__class__.__name__,
                "model": self.groq_client.model,
                "available": self.groq_client.is_available(),
            },
            "code_sitemap": {
                "files": len(sitemap.get("files", {})),
                "functions": sitemap.get("analytics", {}).get("total_functions", 0),
                "classes": sitemap.get("analytics", {}).get("total_classes", 0),
                "available": bool(sitemap),
            },
            "capabilities": [
                "fast_search",
                "minimal_api_calls",
                "groq_qa",
                "intelligent_ranking",
            ],
        }


# CLI interface
def main():
    """CLI for Fast Groq RAG"""
    import argparse

    parser = argparse.ArgumentParser(description="Fast RAG with EXISTING Groq")
    parser.add_argument("action", choices=["status", "search", "ask"])
    parser.add_argument("--query", help="Search query or question")

    args = parser.parse_args()

    try:
        rag = GroqRAGFast()

        if args.action == "status":
            status = rag.get_status()
            print("🚀 Fast Groq RAG Status")
            print("=" * 40)
            print(f"Ready: ✅ (Uses existing Groq client)")
            print(f"Agent Factory: {status['agent_factory']['status']}")
            print(
                f"Groq Client: {status['groq_client']['name']} ({status['groq_client']['model']})"
            )
            print(f"Code Files: {status['code_sitemap']['files']}")
            print(f"Functions: {status['code_sitemap']['functions']}")
            print(f"Classes: {status['code_sitemap']['classes']}")
            print(f"Capabilities: {', '.join(status['capabilities'])}")

        elif args.action == "search":
            if not args.query:
                print("❌ --query required for search")
                return

            results = rag.search_fast(args.query)
            print(f"🔍 Fast Search Results for '{args.query}':")

            if not results:
                print("   No relevant files found")
                return

            for i, result in enumerate(results, 1):
                print(f"\n{i}. 📄 {result['file_name']}")
                print(f"   🎯 Final Score: {result['final_score']:.2f}")
                print(f"   📏 Size: {result['size_lines']} lines")
                print(f"   ⚡ Functions: {', '.join(result['functions'][:3])}")
                print(f"   🏗️  Classes: {', '.join(result['classes'][:3])}")
                print(f"   👀 Preview: {result['content_preview'][:150]}...")

        elif args.action == "ask":
            if not args.query:
                print("❌ --query required for ask")
                return

            print(f"🔍 Fast searching for '{args.query}'...")
            results = rag.search_fast(args.query)

            if not results:
                print(f"❌ No relevant code found for '{args.query}'")
                return

            print(f"🤖 Asking Groq about {len(results)} results...")
            answer = rag.ask_about_results(args.query, results)
            print(f"\n🤖 Groq's Analysis for '{args.query}':")
            print("=" * 50)
            print(answer)

    except Exception as e:
        print(f"❌ Error: {e}")


if __name__ == "__main__":
    main()
