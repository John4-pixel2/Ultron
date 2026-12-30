#!/usr/bin/env python3
"""
Integration between Code Mapper and Supabase RAG
Enhances the code mapper with semantic search and AI capabilities
"""

import asyncio
import json
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional

from supabase_code_rag import SupabaseCodeRAG


class CodeMapperRAGIntegration:
    """Enhances Code Mapper with RAG capabilities"""

    def __init__(
        self, supabase_url: str = None, supabase_key: str = None, openai_key: str = None
    ):
        self.rag = SupabaseCodeRAG(supabase_url, supabase_key, openai_key)
        self.sitemap_path = "memory/code_sitemap.json"

    async def enhance_sitemap_with_rag(self) -> Dict[str, Any]:
        """Load sitemap and enhance with RAG metadata"""
        print("🔍 Loading and enhancing sitemap with RAG...")

        try:
            # Load existing sitemap
            with open(self.sitemap_path, "r") as f:
                sitemap = json.load(f)

            # Add RAG metadata
            sitemap["rag_metadata"] = {
                "enhanced_at": datetime.now().isoformat(),
                "vector_store_enabled": True,
                "search_capabilities": [
                    "semantic_search",
                    "code_similarity",
                    "context_retrieval",
                    "ai_summaries",
                ],
            }

            # Add search statistics for each file
            for file_path, file_data in sitemap["files"].items():
                try:
                    # Get AI summary for file
                    summary = await self.rag.generate_code_summary(file_path)
                    file_data["ai_summary"] = summary

                    # Get similar code
                    similar = await self.rag.search_code(
                        f"similar to {Path(file_path).name}", top_k=3, threshold=0.5
                    )
                    file_data["similar_files"] = [
                        Path(s["file_path"]).name for s in similar
                    ]

                except Exception as e:
                    print(f"⚠️  Could not enhance {file_path}: {e}")
                    file_data["ai_summary"] = "Summary not available"
                    file_data["similar_files"] = []

            # Save enhanced sitemap
            enhanced_path = "memory/code_sitemap_enhanced.json"
            with open(enhanced_path, "w") as f:
                json.dump(sitemap, f, indent=2, default=str)

            print(f"✅ Enhanced sitemap saved to: {enhanced_path}")
            return sitemap

        except Exception as e:
            print(f"❌ Failed to enhance sitemap: {e}")
            return {}

    async def search_project_code(
        self, query: str, context_type: str = "general"
    ) -> Dict[str, Any]:
        """Search project code with context-aware results"""
        print(f"🔍 Searching project code: '{query}' (context: {context_type})")

        # Context-specific query enhancement
        context_queries = {
            "function": f"function implementation {query}",
            "class": f"class definition {query}",
            "import": f"import statement {query}",
            "error": f"error handling {query}",
            "test": f"test case {query}",
            "config": f"configuration {query}",
        }

        enhanced_query = context_queries.get(context_type, query)
        results = await self.rag.search_code(enhanced_query, top_k=10, threshold=0.6)

        # Organize results by file
        organized_results = {}
        for result in results:
            file_name = Path(result["file_path"]).name
            if file_name not in organized_results:
                organized_results[file_name] = {
                    "file_path": result["file_path"],
                    "chunks": [],
                    "max_similarity": 0,
                }

            organized_results[file_name]["chunks"].append(
                {
                    "type": result["chunk_type"],
                    "lines": f"{result['start_line']}-{result['end_line']}",
                    "content": result["content"],
                    "similarity": result["similarity"],
                }
            )

            organized_results[file_name]["max_similarity"] = max(
                organized_results[file_name]["max_similarity"], result["similarity"]
            )

        # Sort by relevance
        sorted_results = dict(
            sorted(
                organized_results.items(),
                key=lambda x: x[1]["max_similarity"],
                reverse=True,
            )
        )

        return {
            "query": query,
            "context_type": context_type,
            "results": sorted_results,
            "total_files": len(sorted_results),
            "total_chunks": len(results),
        }

    async def get_code_context_for_ai(self, query: str, max_files: int = 3) -> str:
        """Get relevant code context for AI responses"""
        search_results = await self.search_project_code(query)

        if not search_results["results"]:
            return "No relevant code found in the project."

        context_parts = []
        files_count = 0

        for file_name, file_data in search_results["results"].items():
            if files_count >= max_files:
                break

            context_parts.append(f"\n📄 {file_name}")
            context_parts.append(f"📍 Path: {file_data['file_path']}")

            for chunk in file_data["chunks"]:
                context_parts.append(
                    f"   {chunk['type'].title()} (lines {chunk['lines']}):"
                )
                context_parts.append(f"   ```python")
                context_parts.append(f"   {chunk['content']}")
                context_parts.append(f"   ```")

            files_count += 1

        return "\n".join(context_parts)

    async def analyze_project_patterns(self) -> Dict[str, Any]:
        """Analyze project patterns using RAG"""
        print("🔍 Analyzing project patterns...")

        patterns = {
            "common_imports": [],
            "frequent_functions": [],
            "class_hierarchy": [],
            "error_patterns": [],
            "test_coverage": [],
        }

        # Search for common patterns
        pattern_queries = {
            "common_imports": "import statements dependencies",
            "frequent_functions": "function definitions methods",
            "class_hierarchy": "class definitions inheritance",
            "error_patterns": "error handling exceptions try catch",
            "test_coverage": "test cases unit tests pytest",
        }

        for pattern_name, query in pattern_queries.items():
            results = await self.search_project_code(query, context_type=pattern_name)

            # Extract pattern insights
            if results["results"]:
                for file_name, file_data in list(results["results"].items())[:5]:
                    for chunk in file_data["chunks"]:
                        patterns[pattern_name].append(
                            {
                                "file": file_name,
                                "type": chunk["type"],
                                "content": (
                                    chunk["content"][:100] + "..."
                                    if len(chunk["content"]) > 100
                                    else chunk["content"]
                                ),
                                "relevance": chunk["similarity"],
                            }
                        )

        return patterns

    async def generate_project_insights(self) -> Dict[str, Any]:
        """Generate AI-powered insights about the project"""
        print("🧠 Generating project insights...")

        # Get project patterns
        patterns = await self.analyze_project_patterns()

        # Load sitemap for basic stats
        with open(self.sitemap_path, "r") as f:
            sitemap = json.load(f)

        insights = {
            "project_overview": {
                "total_files": len(sitemap["files"]),
                "total_functions": sitemap["analytics"]["total_functions"],
                "total_classes": sitemap["analytics"]["total_classes"],
                "total_lines": sitemap["analytics"]["total_lines"],
            },
            "code_patterns": patterns,
            "recommendations": [],
        }

        # Generate recommendations based on patterns
        if len(patterns["common_imports"]) > 10:
            insights["recommendations"].append(
                "Consider consolidating common imports into a utility module"
            )

        if len(patterns["error_patterns"]) < 5:
            insights["recommendations"].append(
                "Consider adding more error handling throughout the codebase"
            )

        if len(patterns["test_coverage"]) < 10:
            insights["recommendations"].append(
                "Consider increasing test coverage for better code reliability"
            )

        return insights

    async def interactive_search_session(self):
        """Interactive search session for developers"""
        print("🔍 Interactive Code Search Session")
        print("Type 'quit' to exit, 'help' for commands")
        print("=" * 50)

        while True:
            try:
                query = input("\n🔍 Enter search query: ").strip()

                if query.lower() == "quit":
                    break
                elif query.lower() == "help":
                    print("\n📋 Available commands:")
                    print("  quit - Exit search session")
                    print("  help - Show this help")
                    print("  Any text - Search code")
                    print("\n💡 Tips:")
                    print("  - Use specific terms: 'authentication', 'database', 'API'")
                    print(
                        "  - Add context: 'error handling', 'test case', 'configuration'"
                    )
                    continue

                if not query:
                    continue

                # Perform search
                results = await self.search_project_code(query)

                if not results["results"]:
                    print("   ❌ No results found")
                    continue

                print(
                    f"\n📊 Found {results['total_files']} files, {results['total_chunks']} code chunks"
                )

                # Display results
                for file_name, file_data in list(results["results"].items())[:5]:
                    print(f"\n📄 {file_name}")
                    print(f"   📍 {file_data['file_path']}")
                    print(f"   🎯 Relevance: {file_data['max_similarity']:.3f}")

                    for chunk in file_data["chunks"][:2]:  # Show top 2 chunks per file
                        print(f"   {chunk['type'].title()} (lines {chunk['lines']}):")
                        preview = (
                            chunk["content"][:100] + "..."
                            if len(chunk["content"]) > 100
                            else chunk["content"]
                        )
                        print(f"   {preview}")

            except KeyboardInterrupt:
                print("\n👋 Goodbye!")
                break
            except Exception as e:
                print(f"❌ Error: {e}")


# CLI interface
async def main():
    """CLI for Code Mapper RAG Integration"""
    import argparse

    parser = argparse.ArgumentParser(description="Code Mapper RAG Integration")
    parser.add_argument(
        "action", choices=["enhance", "search", "patterns", "insights", "interactive"]
    )
    parser.add_argument("--query", help="Search query")
    parser.add_argument("--context", default="general", help="Search context")

    args = parser.parse_args()

    try:
        integration = CodeMapperRAGIntegration()

        if args.action == "enhance":
            await integration.enhance_sitemap_with_rag()

        elif args.action == "search":
            if not args.query:
                print("❌ --query required for search")
                return

            results = await integration.search_project_code(args.query, args.context)
            print(
                f"\n📊 Search Results: {results['total_files']} files, {results['total_chunks']} chunks"
            )

            for file_name, file_data in results["results"].items():
                print(
                    f"\n📄 {file_name} (relevance: {file_data['max_similarity']:.3f})"
                )
                for chunk in file_data["chunks"]:
                    print(
                        f"   {chunk['type']} (lines {chunk['lines']}): {chunk['content'][:80]}..."
                    )

        elif args.action == "patterns":
            patterns = await integration.analyze_project_patterns()
            print("\n🔍 Project Patterns:")
            for pattern_type, items in patterns.items():
                print(f"\n{pattern_type.replace('_', ' ').title()}:")
                for item in items[:3]:
                    print(f"   📄 {item['file']}: {item['content']}")

        elif args.action == "insights":
            insights = await integration.generate_project_insights()
            print("\n🧠 Project Insights:")
            print(f"📁 Files: {insights['project_overview']['total_files']}")
            print(f"⚡ Functions: {insights['project_overview']['total_functions']}")
            print(f"🏗️  Classes: {insights['project_overview']['total_classes']}")
            print(f"📏 Lines: {insights['project_overview']['total_lines']}")

            if insights["recommendations"]:
                print("\n💡 Recommendations:")
                for rec in insights["recommendations"]:
                    print(f"   • {rec}")

        elif args.action == "interactive":
            await integration.interactive_search_session()

    except Exception as e:
        print(f"❌ Error: {e}")


if __name__ == "__main__":
    asyncio.run(main())
