#!/usr/bin/env python3
"""
Simple test of existing RAG infrastructure
Tests your SupabaseAgent and AgentFactory with Grok
"""

import os
import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))


def test_existing_infrastructure():
    """Test what RAG infrastructure you already have"""
    print("🔍 Testing Your Existing RAG Infrastructure")
    print("=" * 50)

    # Test 1: Check for Grok API key
    grok_key = os.getenv("GROK_API_KEY")
    print(f"🧠 Grok API Key: {'✅ Available' if grok_key else '❌ Missing'}")

    # Test 2: Check for Supabase credentials
    supabase_url = os.getenv("SUPABASE_URL")
    supabase_key = os.getenv("SUPABASE_KEY")
    print(f"🗄️  Supabase URL: {'✅ Available' if supabase_url else '❌ Missing'}")
    print(f"🗄️  Supabase Key: {'✅ Available' if supabase_key else '❌ Missing'}")

    # Test 3: Try to import existing agents
    print(f"\n🤖 Testing Agent Imports:")

    try:
        from src.ai.supabase_agent import SupabaseAgent

        print(f"✅ SupabaseAgent imported successfully")

        # Test SupabaseAgent
        supabase_agent = SupabaseAgent()
        available = supabase_agent.is_available()
        print(f"   📊 SupabaseAgent available: {'✅' if available else '❌'}")

    except Exception as e:
        print(f"❌ SupabaseAgent import failed: {e}")

    try:
        from src.ai.agent_factory import AgentFactory

        print(f"✅ AgentFactory imported successfully")

        # Test AgentFactory
        factory = AgentFactory()
        health = factory.get_health_summary()
        print(f"   📊 AgentFactory status: {health.get('status', 'Unknown')}")
        print(f"   📊 Available clients: {health.get('real_clients_count', 0)}")

        # Get primary client
        primary_client = factory.get_primary_client()
        if primary_client:
            print(f"   🧠 Primary client: {primary_client.__class__.__name__}")
            print(f"   🧠 Model: {getattr(primary_client, 'model', 'Unknown')}")
            print(f"   🧠 Available: {primary_client.is_available()}")

    except Exception as e:
        print(f"❌ AgentFactory import failed: {e}")

    # Test 4: Check for code mapper sitemap
    sitemap_path = project_root / "memory" / "code_sitemap.json"
    if sitemap_path.exists():
        import json

        with open(sitemap_path, "r") as f:
            sitemap = json.load(f)
        print(f"\n📊 Code Sitemap:")
        print(f"   📁 Files: {len(sitemap.get('files', {}))}")
        print(f"   📊 Analytics: {sitemap.get('analytics', {})}")
    else:
        print(f"\n❌ Code sitemap not found at {sitemap_path}")

    print(f"\n🎯 RAG Readiness Summary:")

    # Calculate readiness score
    score = 0
    max_score = 5

    if grok_key:
        score += 1
        print(f"   ✅ Grok API available")
    else:
        print(f"   ❌ Grok API key needed")

    if supabase_url and supabase_key:
        score += 1
        print(f"   ✅ Supabase credentials available")
    else:
        print(f"   ❌ Supabase credentials needed")

    try:
        from src.ai.supabase_agent import SupabaseAgent

        if SupabaseAgent().is_available():
            score += 1
            print(f"   ✅ SupabaseAgent working")
        else:
            print(f"   ⚠️  SupabaseAgent available but not connected")
    except:
        print(f"   ❌ SupabaseAgent not working")

    try:
        from src.ai.agent_factory import AgentFactory

        if AgentFactory().get_primary_client():
            score += 1
            print(f"   ✅ AgentFactory with AI client working")
        else:
            print(f"   ⚠️  AgentFactory available but no AI client")
    except:
        print(f"   ❌ AgentFactory not working")

    if sitemap_path.exists():
        score += 1
        print(f"   ✅ Code sitemap available")
    else:
        print(f"   ❌ Code sitemap missing")

    print(f"\n📈 Readiness: {score}/{max_score} components ready")

    if score >= 4:
        print(f"🎉 EXCELLENT! Your existing infrastructure is ready for RAG!")
        print(f"💡 Next step: Run code indexing using your existing agents")
    elif score >= 2:
        print(f"🔧 GOOD FOUNDATION! Add missing credentials to enable full RAG")
    else:
        print(f"🛠️  SETUP NEEDED: Configure credentials and fix agent imports")

    return score >= 2


def show_integration_plan():
    """Show how to integrate RAG with existing infrastructure"""
    print(f"\n🚀 Integration Plan Using Your Existing Assets")
    print("=" * 50)

    print(
        f"""
🎯 YOUR EXISTING ASSETS:
├── 🧠 AgentFactory (with Grok API access)
├── 🗄️  SupabaseAgent (database operations)
└── 📊 Code Mapper (sitemap generation)

🔀 INTEGRATION WORKFLOW:
1. AgentFactory → Get Grok client for embeddings
2. SupabaseAgent → Store embeddings in database
3. Code Mapper → Provide file structure
4. Grok API → Generate embeddings and answer questions

💡 ADVANTAGES OF THIS APPROACH:
✅ No new dependencies needed
✅ Uses your existing Grok API key
✅ Leverages proven SupabaseAgent
✅ Integrates with AgentFactory ecosystem
✅ Maintains your existing architecture

🛠️  IMPLEMENTATION STEPS:
1. Extend SupabaseAgent to handle custom tables
2. Add embedding methods to Grok client
3. Create RAG search using similarity functions
4. Index your 669 code files
5. Start semantic code search!

🎯 RESULT:
Your existing agents become RAG-enabled
without any major architectural changes!
"""
    )


if __name__ == "__main__":
    ready = test_existing_infrastructure()
    show_integration_plan()

    if ready:
        print(f"\n✨ You're ready to implement RAG with your existing infrastructure!")
    else:
        print(f"\n🔧 Complete the setup first, then implement RAG integration.")
