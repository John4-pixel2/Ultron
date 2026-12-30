#!/usr/bin/env python3
"""
Simple RAG using ONLY your existing Groq client
No Supabase required - works with your existing AgentFactory and Groq
"""

import hashlib
import json
import os
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List

# Use ONLY your existing AgentFactory
from src.ai.agent_factory import AgentFactory


class GroqRAGSimple:
    """
    Ultra-simple RAG that uses ONLY your existing Groq client
    No new dependencies, no database setup - just intelligent code search
    """

    def __init__(self):
        print("🧠 Initializing Simple RAG with EXISTING Groq...")

        # Use your existing AgentFactory
        self.agent_factory = AgentFactory()

        # Get your existing Groq client (already working!)
        self.groq_client = self.agent_factory.get_primary_client()

        print(
            f"✅ AgentFactory Status: {self.agent_factory.get_health_summary()['status']}"
        )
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

    def search_code_intelligently(
        self, query: str, top_k: int = 5
    ) -> List[Dict[str, Any]]:
        """Intelligent code search using Groq analysis"""
        sitemap = self.load_code_sitemap()
        if not sitemap:
            return []

        print(f"🔍 Searching 669 files with Groq analysis...")

        # Get query analysis from Groq
        query_analysis = self._analyze_query_with_groq(query)

        results = []
        query_lower = query.lower()

        for file_path, file_data in sitemap.get("files", {}).items():
            file_name = Path(file_path).name.lower()

            # Calculate relevance score
            score = 0

            # Filename matching
            if any(term in file_name for term in query_lower.split()):
                score += 0.5

            # Function name matching
            for func in file_data.get("functions", []):
                if any(term in func.lower() for term in query_lower.split()):
                    score += 0.3

            # Class name matching
            for cls in file_data.get("classes", []):
                if any(term in cls.lower() for term in query_lower.split()):
                    score += 0.3

            # Use Groq to analyze content relevance
            if score > 0:
                content_score = self._analyze_content_relevance(file_path, query)
                score += content_score

            if score > 0.1:  # Minimum threshold
                try:
                    with open(file_path, "r", encoding="utf-8") as f:
                        content = f.read()[:1000]  # First 1000 chars

                    results.append(
                        {
                            "file_path": file_path,
                            "file_name": Path(file_path).name,
                            "content_preview": content[:300],
                            "relevance_score": score,
                            "functions": file_data.get("functions", []),
                            "classes": file_data.get("classes", []),
                            "size_lines": file_data.get("size_lines", 0),
                            "last_modified": file_data.get("last_modified", ""),
                        }
                    )

                except Exception as e:
                    print(f"⚠️  Could not read {file_path}: {e}")

        # Sort by relevance score
        results.sort(key=lambda x: x["relevance_score"], reverse=True)
        return results[:top_k]

    def _analyze_query_with_groq(self, query: str) -> Dict[str, Any]:
        """Use Groq to understand the query intent"""
        try:
            prompt = f"""Analyze this search query and extract key concepts:
Query: "{query}"

Return JSON with:
- intent (what user wants to find)
- key_terms (important technical terms)
- code_patterns (what kind of code to look for)
- file_types (likely file types)

Keep response concise and focused."""

            response = self.groq_client.get_text_response(
                "You are a helpful AI assistant.", prompt
            )

            if response.get("success"):
                return {
                    "analysis": response.get("content", ""),
                    "intent": query,
                    "key_terms": query.lower().split(),
                }

        except Exception as e:
            print(f"⚠️  Query analysis failed: {e}")

        return {"analysis": "", "intent": query, "key_terms": query.lower().split()}

    def _analyze_content_relevance(self, file_path: str, query: str) -> float:
        """Use Groq to analyze if file content is relevant to query"""
        try:
            # Read first part of file
            with open(file_path, "r", encoding="utf-8") as f:
                content = f.read()[:500]  # First 500 chars

            prompt = f"""Rate relevance of this code to the search query.
Query: "{query}"
File: {Path(file_path).name}
Code preview:
{content}

Rate relevance from 0.0 to 1.0 where:
- 1.0 = highly relevant, exactly what user wants
- 0.5 = somewhat relevant, related concepts
- 0.0 = not relevant

Return only the number (e.g., "0.8"):"""

            response = self.groq_client.get_text_response(
                "You are a helpful AI assistant.", prompt
            )

            if response.get("success"):
                content = response.get("content", "").strip()
                try:
                    score = float(content)
                    return min(max(score, 0.0), 1.0)  # Clamp between 0 and 1
                except ValueError:
                    pass

        except Exception as e:
            print(f"⚠️  Content analysis failed for {file_path}: {e}")

        return 0.0

    def ask_groq_about_search_results(self, query: str, results: List[Dict]) -> str:
        """Ask Groq to analyze search results and provide insights"""
        try:
            # Build context from top results
            context_parts = [f"Question: {query}\n"]
            context_parts.append("Relevant files found:\n")

            for i, result in enumerate(results[:3], 1):
                context_parts.append(f"{i}. {result['file_name']}")
                context_parts.append(
                    f"   Functions: {', '.join(result['functions'][:5])}"
                )
                context_parts.append(f"   Classes: {', '.join(result['classes'][:5])}")
                context_parts.append(f"   Size: {result['size_lines']} lines")
                context_parts.append(
                    f"   Preview: {result['content_preview'][:200]}..."
                )
                context_parts.append("")

            context = "\n".join(context_parts)

            prompt = f"""Based on the search results, answer the user's question comprehensively.

{context}

Provide a detailed answer that:
1. Explains what the code does
2. Points to the most relevant files
3. Explains key functions/classes
4. Gives practical insights

Be specific and helpful."""

            response = self.groq_client.get_text_response(
                "You are a helpful AI assistant that analyzes code.", prompt
            )

            if response.get("success"):
                return response.get("content", "No response generated")
            else:
                return f"Grok response failed: {response.get('error', 'Unknown error')}"

        except Exception as e:
            return f"Failed to get Grok response: {e}"

    def get_project_insights(self) -> str:
        """Get overall project insights from Groq"""
        try:
            sitemap = self.load_code_sitemap()

            # Get top files by size
            files = sitemap.get("files", {})
            largest_files = sorted(
                files.items(), key=lambda x: x[1].get("size_lines", 0), reverse=True
            )[:5]

            # Get entry points
            entry_points = [
                path for path, data in files.items() if data.get("has_main")
            ]

            context_parts = [
                f"Project Analysis Request",
                f"Total files: {len(files)}",
                f"Total functions: {sitemap.get('analytics', {}).get('total_functions', 0)}",
                f"Total classes: {sitemap.get('analytics', {}).get('total_classes', 0)}",
                f"Entry points: {len(entry_points)}",
                f"\nLargest files:",
            ]

            for file_path, data in largest_files:
                context_parts.append(
                    f"- {Path(file_path).name}: {data.get('size_lines', 0)} lines"
                )

            context_parts.append(f"\nEntry points:")
            for entry_point in entry_points[:5]:
                context_parts.append(f"- {Path(entry_point).name}")

            context = "\n".join(context_parts)

            prompt = f"""Analyze this codebase and provide insights:

{context}

Provide insights on:
1. Project complexity and structure
2. Potential areas for refactoring
3. Code organization patterns
4. Recommendations for improvement"""

            response = self.groq_client.get_text_response(
                "You are a helpful AI assistant that analyzes code.", prompt
            )

            if response.get("success"):
                return response.get("content", "No insights generated")
            else:
                return f"Analysis failed: {response.get('error', 'Unknown error')}"

        except Exception as e:
            return f"Failed to analyze project: {e}"

    def get_status(self) -> Dict[str, Any]:
        """Get system status"""
        factory_health = self.agent_factory.get_health_summary()
        sitemap = self.load_code_sitemap()

        return {
            "groq_rag_ready": True,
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
                "intelligent_search",
                "groq_qa",
                "content_analysis",
                "project_insights",
                "relevance_scoring",
            ],
        }


# CLI interface
def main():
    """CLI for Simple Groq RAG"""
    import argparse

    parser = argparse.ArgumentParser(description="Simple RAG with EXISTING Groq")
    parser.add_argument("action", choices=["status", "search", "ask", "insights"])
    parser.add_argument("--query", help="Search query or question")

    args = parser.parse_args()

    try:
        rag = GroqRAGSimple()

        if args.action == "status":
            status = rag.get_status()
            print("🧠 Simple Groq RAG Status")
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

            results = rag.search_code_intelligently(args.query)
            print(f"🔍 Intelligent Search Results for '{args.query}':")

            if not results:
                print("   No relevant files found")
                return

            for i, result in enumerate(results, 1):
                print(f"\n{i}. 📄 {result['file_name']}")
                print(f"   🎯 Relevance: {result['relevance_score']:.3f}")
                print(f"   📏 Size: {result['size_lines']} lines")
                print(f"   ⚡ Functions: {', '.join(result['functions'][:3])}")
                print(f"   🏗️  Classes: {', '.join(result['classes'][:3])}")
                print(f"   👀 Preview: {result['content_preview'][:150]}...")

        elif args.action == "ask":
            if not args.query:
                print("❌ --query required for ask")
                return

            # Search for relevant code first
            results = rag.search_code_intelligently(args.query)

            if not results:
                print(f"❌ No relevant code found for '{args.query}'")
                return

            print(f"🔍 Found {len(results)} relevant files...")

            # Ask Groq for detailed analysis
            answer = rag.ask_groq_about_search_results(args.query, results)
            print(f"\n🤖 Groq's Analysis for '{args.query}':")
            print("=" * 50)
            print(answer)

        elif args.action == "insights":
            insights = rag.get_project_insights()
            print(f"🧠 Groq's Project Insights:")
            print("=" * 50)
            print(insights)

    except Exception as e:
        print(f"❌ Error: {e}")


if __name__ == "__main__":
    main()
