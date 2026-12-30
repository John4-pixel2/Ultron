#!/usr/bin/env python3
"""
Setup script for Supabase RAG integration
Handles database setup and configuration
"""

import asyncio
import os
from pathlib import Path

from supabase_code_rag import SupabaseCodeRAG


def create_env_file():
    """Create .env file with required credentials"""
    env_content = """# Supabase Configuration
SUPABASE_URL=your_supabase_project_url
SUPABASE_KEY=your_supabase_anon_key
SUPABASE_SERVICE_KEY=your_supabase_service_key

# OpenAI Configuration
OPENAI_API_KEY=your_openai_api_key

# Optional: Database Connection (for direct SQL execution)
DATABASE_URL=postgresql://postgres:[password]@db.[project].supabase.co:5432/postgres
"""

    env_path = Path(".env")
    if not env_path.exists():
        with open(env_path, "w") as f:
            f.write(env_content)
        print("✅ Created .env file - please update with your credentials")
    else:
        print("ℹ️  .env file already exists")


async def setup_supabase_rag():
    """Complete setup process"""
    print("🚀 Setting up Supabase RAG for Code Mapper")
    print("=" * 50)

    # Check environment
    create_env_file()

    # Verify credentials
    required_vars = ["SUPABASE_URL", "SUPABASE_KEY", "OPENAI_API_KEY"]
    missing = [var for var in required_vars if not os.getenv(var)]

    if missing:
        print(f"❌ Missing environment variables: {missing}")
        print("Please update your .env file with the required credentials")
        return False

    try:
        # Initialize RAG system
        rag = SupabaseCodeRAG()

        # Setup database schema
        print("\n🔧 Setting up database schema...")
        await rag.setup_database()

        print("\n✅ Setup complete!")
        print("\n📋 Next steps:")
        print("1. Run the SQL schema in your Supabase SQL Editor")
        print("2. Index your code: python -m src.rag.supabase_code_rag index")
        print(
            "3. Search your code: python -m src.rag.supabase_code_rag search --query 'your query'"
        )

        return True

    except Exception as e:
        print(f"❌ Setup failed: {e}")
        return False


if __name__ == "__main__":
    asyncio.run(setup_supabase_rag())
