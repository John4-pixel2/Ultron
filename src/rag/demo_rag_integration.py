#!/usr/bin/env python3
"""
Demo script showing Supabase RAG integration with Code Mapper
Complete workflow from code mapping to intelligent search
"""

import asyncio
import json

# Import our modules
import sys
from datetime import datetime
from pathlib import Path

# Add project root to Python path
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

try:
    from runtime.code_mapper import CodeMapper

    print("✅ CodeMapper imported")
except ImportError as e:
    print(f"❌ CodeMapper missing: {e}")
    print("Make sure runtime/code_mapper.py exists")
    exit(1)

try:
    from src.rag.code_mapper_rag_integration import CodeMapperRAGIntegration

    print("✅ RAG Integration imported")
    HAS_RAG = True
except ImportError:
    print(
        "⚠️  RAG Integration not found (Expected if not set up yet). Running in MOCK mode."
    )
    HAS_RAG = False

    # Create a dummy class to prevent crashes later
    class CodeMapperRAGIntegration:
        def __init__(self, *args, **kwargs):
            raise Exception("RAG not configured - run in mock mode")

        async def search_project_code(self, q, **kwargs):
            return {"results": {}, "total_files": 0, "total_chunks": 0}

        async def generate_project_insights(self):
            return {"project_overview": {}, "recommendations": []}

        async def interactive_search_session(self):
            print("🔍 Interactive search requires RAG setup")
            pass


async def demo_complete_workflow():
    """Complete demo workflow"""
    print("🚀 Supabase RAG + Code Mapper Demo")
    print("=" * 60)

    # Step 1: Generate code sitemap
    print("\n📊 Step 1: Generating Code Sitemap")
    print("-" * 40)

    mapper = CodeMapper()
    mapper.scan_project()
    sitemap_path = mapper.generate_sitemap()

    print(f"✅ Sitemap generated: {sitemap_path}")
    print(f"📁 Files analyzed: {len(mapper.file_map)}")

    # Step 2: Initialize RAG integration
    print("\n🔗 Step 2: Initializing RAG Integration")
    print("-" * 40)

    if HAS_RAG:
        try:
            integration = CodeMapperRAGIntegration()
            print("✅ RAG integration initialized")
        except Exception as e:
            print(f"⚠️  RAG not available (missing credentials): {e}")
            print("📝 Demo will continue with mock search functionality")
            integration = None
    else:
        print("📝 RAG not installed - running in MOCK mode")
        integration = None

    # Step 3: Demo searches
    print("\n🔍 Step 3: Demo Code Searches")
    print("-" * 40)

    demo_queries = [
        "authentication system",
        "database connection",
        "error handling",
        "API endpoints",
        "test cases",
    ]

    for query in demo_queries:
        print(f"\n🔍 Searching: '{query}'")

        if integration:
            try:
                results = await integration.search_project_code(query)
                print(
                    f"   📊 Found {results['total_files']} files, {results['total_chunks']} chunks"
                )

                # Show top 2 results
                for file_name, file_data in list(results["results"].items())[:2]:
                    print(
                        f"   📄 {file_name} (relevance: {file_data['max_similarity']:.3f})"
                    )
                    for chunk in file_data["chunks"][:1]:
                        preview = (
                            chunk["content"][:60] + "..."
                            if len(chunk["content"]) > 60
                            else chunk["content"]
                        )
                        print(f"      {chunk['type']}: {preview}")

            except Exception as e:
                print(f"   ❌ Search failed: {e}")
        else:
            # Mock search based on file names
            matching_files = []
            for file_path in mapper.file_map.keys():
                file_name = Path(file_path).name.lower()
                if any(term in file_name for term in query.lower().split()):
                    matching_files.append(file_name)

            print(f"   📊 Found {len(matching_files)} matching files (mock search)")
            for file_name in matching_files[:3]:
                print(f"   📄 {file_name}")

    # Step 4: Project insights
    print("\n🧠 Step 4: Project Insights")
    print("-" * 40)

    if integration:
        try:
            insights = await integration.generate_project_insights()

            print(f"📁 Project Overview:")
            print(f"   Files: {insights['project_overview']['total_files']}")
            print(f"   Functions: {insights['project_overview']['total_functions']}")
            print(f"   Classes: {insights['project_overview']['total_classes']}")
            print(f"   Lines: {insights['project_overview']['total_lines']}")

            if insights["recommendations"]:
                print(f"\n💡 Recommendations:")
                for rec in insights["recommendations"][:3]:
                    print(f"   • {rec}")

        except Exception as e:
            print(f"❌ Insights generation failed: {e}")
    else:
        # Basic insights from code mapper
        print(f"📁 Basic Project Overview:")
        print(f"   Files: {len(mapper.file_map)}")
        print(f"   Entry Points: {len(mapper.entry_points)}")
        print(
            f"   Functions: {sum(len(meta['functions']) for meta in mapper.file_map.values())}"
        )
        print(
            f"   Classes: {sum(len(meta['classes']) for meta in mapper.file_map.values())}"
        )

    # Step 5: Show largest files
    print("\n📏 Step 5: Largest Project Files")
    print("-" * 40)

    largest_files = sorted(
        mapper.file_map.items(), key=lambda x: x[1]["size_lines"], reverse=True
    )[:5]
    for file_path, meta in largest_files:
        print(f"   {meta['size_lines']:4d} lines: {Path(file_path).name}")

    # Step 6: Entry points
    print("\n🚀 Step 6: Entry Points")
    print("-" * 40)

    if mapper.entry_points:
        for entry_point in mapper.entry_points[:5]:
            print(f"   🎯 {Path(entry_point).name}")
    else:
        print("   No entry points identified")

    print(f"\n✅ Demo Complete!")
    print(f"📁 Sitemap: {sitemap_path}")

    if integration:
        print(f"🔗 RAG features available")
        print(f"🧠 Try: python -m src.rag.code_mapper_rag_integration interactive")
    else:
        print(f"🔗 RAG features require Supabase + OpenAI setup")
        print(f"📝 Run: python src/rag/setup_rag.py to configure")


async def demo_interactive_search():
    """Interactive search demo"""
    print("\n🔍 Interactive Search Demo")
    print("=" * 40)
    print("Type 'quit' to exit, 'help' for commands")

    try:
        integration = CodeMapperRAGIntegration()
        await integration.interactive_search_session()
    except Exception as e:
        print(f"❌ Interactive search not available: {e}")
        print("📝 Configure Supabase + OpenAI credentials first")


def print_setup_instructions():
    """Print setup instructions"""
    print("\n🛠️  Setup Instructions")
    print("=" * 40)
    print("1. Install dependencies:")
    print("   pip install -r src/rag/requirements.txt")
    print("\n2. Configure environment:")
    print("   python src/rag/setup_rag.py")
    print("\n3. Setup Supabase database:")
    print("   - Run the SQL schema in Supabase SQL Editor")
    print("\n4. Index your code:")
    print("   python -m src.rag.supabase_code_rag index")
    print("\n5. Start searching:")
    print("   python -m src.rag.supabase_code_rag search --query 'your query'")


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Supabase RAG Demo")
    parser.add_argument(
        "--mode", choices=["demo", "interactive", "setup"], default="demo"
    )

    args = parser.parse_args()

    if args.mode == "demo":
        asyncio.run(demo_complete_workflow())
    elif args.mode == "interactive":
        asyncio.run(demo_interactive_search())
    elif args.mode == "setup":
        print_setup_instructions()
