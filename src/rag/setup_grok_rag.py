#!/usr/bin/env python3
"""
Setup script for Grok + Supabase RAG integration
Optimized for users who already have Grok access
"""

import os
from pathlib import Path


def create_grok_env_file():
    """Create .env file with Grok-focused credentials"""
    env_content = """# Grok + Supabase Configuration
SUPABASE_URL=your_supabase_project_url
SUPABASE_KEY=your_supabase_anon_key
SUPABASE_SERVICE_KEY=your_supabase_service_key

# Grok Configuration (RECOMMENDED - you already have access!)
GROK_API_KEY=your_grok_api_key_from_xai

# OpenAI Configuration (Optional - only if you also have OpenAI)
# OPENAI_API_KEY=your_openai_api_key

# Database Connection (Optional)
DATABASE_URL=postgresql://postgres:[password]@db.[project].supabase.co:5432/postgres
"""

    env_path = Path(".env")
    if not env_path.exists():
        with open(env_path, "w") as f:
            f.write(env_content)
        print("✅ Created .env file with Grok configuration")
    else:
        print("ℹ️  .env file already exists")


def print_grok_setup_guide():
    """Print detailed Grok setup instructions"""
    print("🧠 Grok + Supabase Setup Guide")
    print("=" * 50)

    print("\n📋 Step 1: Get Grok API Key")
    print("-" * 30)
    print("1. Go to https://console.x.ai")
    print("2. Sign in with your X/Twitter account")
    print("3. Go to API Keys section")
    print("4. Create new API key")
    print("5. Copy the key (starts with 'xai-...')")

    print("\n📋 Step 2: Get Supabase Details")
    print("-" * 30)
    print("1. Go to https://supabase.com (or use existing)")
    print("2. Create/select project")
    print("3. Go to Project Settings → API")
    print("4. Copy Project URL and anon key")

    print("\n📋 Step 3: Configure Environment")
    print("-" * 30)
    print("Update your .env file:")
    print("GROK_API_KEY=xai-your-key-here")
    print("SUPABASE_URL=https://your-project.supabase.co")
    print("SUPABASE_KEY=your-anon-key-here")

    print("\n📋 Step 4: Setup Database")
    print("-" * 30)
    print("Run: python -m src.rag.grok_supabase_rag setup")
    print("Then run the SQL output in Supabase SQL Editor")

    print("\n📋 Step 5: Index Your Code")
    print("-" * 30)
    print("Run: python -m src.rag.grok_supabase_rag index")

    print("\n📋 Step 6: Start Searching!")
    print("-" * 30)
    print("# Semantic search")
    print("python -m src.rag.grok_supabase_rag search --query 'authentication logic'")

    print("\n# Ask Grok questions")
    print(
        "python -m src.rag.grok_supabase_rag ask --query 'How does error handling work?'"
    )


def main():
    """Main setup function"""
    print("🚀 Setting up Grok + Supabase RAG")
    print("🧠 Leveraging your existing Grok access!")
    print("=" * 50)

    # Create env file
    create_grok_env_file()

    # Show setup guide
    print_grok_setup_guide()

    print(f"\n✅ Setup guide ready!")
    print(f"🎯 Advantage: Grok is often cheaper and faster than OpenAI!")
    print(f"🔥 You're using the AI you already have access to!")


if __name__ == "__main__":
    main()
