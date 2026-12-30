#!/usr/bin/env python3
"""
RAG Database Setup for your existing infrastructure
Creates optimal tables for storing code embeddings and search results
"""

import json
import os
from pathlib import Path
from typing import Any, Dict, List

from src.ai.agent_factory import AgentFactory

# Use your existing SupabaseAgent
from src.ai.supabase_agent import SupabaseAgent


class RAGDatabaseSetup:
    """
    Sets up RAG database tables using your existing SupabaseAgent
    """

    def __init__(self):
        print("🗄️  Setting up RAG database with existing infrastructure...")

        # Use your existing agents
        self.agent_factory = AgentFactory()
        self.supabase_agent = SupabaseAgent()
        self.groq_client = self.agent_factory.get_primary_client()

        print(f"✅ SupabaseAgent available: {self.supabase_agent.is_available()}")
        print(f"✅ Groq client: {self.groq_client.__class__.__name__}")

    def generate_rag_schema(self) -> str:
        """Generate SQL schema for RAG tables"""
        schema = """
-- =====================================================
-- RAG DATABASE SCHEMA for Code Intelligence
-- =====================================================

-- Enable pgvector for embeddings
CREATE EXTENSION IF NOT EXISTS vector;

-- Main code embeddings table
CREATE TABLE IF NOT EXISTS code_embeddings (
    id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
    file_path TEXT NOT NULL,
    file_name TEXT NOT NULL,
    content TEXT NOT NULL,
    start_line INTEGER,
    end_line INTEGER,
    chunk_type TEXT NOT NULL,
    embedding vector(1536),  -- Groq/OpenAI embedding dimensions
    metadata JSONB,
    file_hash TEXT,
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW(),

    -- Indexes for fast search
    INDEX idx_file_path (file_path),
    INDEX idx_file_name (file_name),
    INDEX idx_chunk_type (chunk_type),
    INDEX idx_created_at (created_at),
    INDEX idx_file_hash (file_hash)
);

-- Search history table
CREATE TABLE IF NOT EXISTS rag_search_history (
    id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
    query TEXT NOT NULL,
    results JSONB,
    search_type TEXT DEFAULT 'semantic',
    results_count INTEGER DEFAULT 0,
    response_time_ms INTEGER,
    created_at TIMESTAMP DEFAULT NOW(),

    INDEX idx_query (query),
    INDEX idx_search_type (search_type),
    INDEX idx_created_at (created_at)
);

-- Code insights table (AI-generated insights about code)
CREATE TABLE IF NOT EXISTS code_insights (
    id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
    file_path TEXT NOT NULL,
    insight_type TEXT NOT NULL,  -- 'security', 'performance', 'architecture', etc.
    insight TEXT NOT NULL,
    confidence_score FLOAT DEFAULT 0.0,
    metadata JSONB,
    created_at TIMESTAMP DEFAULT NOW(),

    INDEX idx_file_path (file_path),
    INDEX idx_insight_type (insight_type),
    INDEX idx_confidence (confidence_score),
    INDEX idx_created_at (created_at)
);

-- Learning patterns table (what the system learns from interactions)
CREATE TABLE IF NOT EXISTS learning_patterns (
    id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
    pattern_type TEXT NOT NULL,  -- 'search_query', 'user_feedback', 'code_analysis'
    pattern_data JSONB NOT NULL,
    frequency INTEGER DEFAULT 1,
    effectiveness_score FLOAT DEFAULT 0.0,
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW(),

    INDEX idx_pattern_type (pattern_type),
    INDEX idx_frequency (frequency),
    INDEX idx_effectiveness (effectiveness_score)
);

-- Similarity search function (optimized for pgvector)
CREATE OR REPLACE FUNCTION semantic_code_search(
    query_embedding vector(1536),
    match_threshold FLOAT DEFAULT 0.7,
    match_count INT DEFAULT 10,
    file_filter TEXT DEFAULT NULL,
    chunk_type_filter TEXT DEFAULT NULL
)
RETURNS TABLE(
    id UUID,
    file_path TEXT,
    file_name TEXT,
    content TEXT,
    start_line INTEGER,
    end_line INTEGER,
    chunk_type TEXT,
    metadata JSONB,
    similarity FLOAT
)
LANGUAGE sql
AS $$
    SELECT
        ce.id,
        ce.file_path,
        ce.file_name,
        ce.content,
        ce.start_line,
        ce.end_line,
        ce.chunk_type,
        ce.metadata,
        1 - (ce.embedding <=> query_embedding) as similarity
    FROM code_embeddings ce
    WHERE 1 - (ce.embedding <=> query_embedding) > match_threshold
        AND (file_filter IS NULL OR ce.file_path ILIKE '%' || file_filter || '%')
        AND (chunk_type_filter IS NULL OR ce.chunk_type = chunk_type_filter)
    ORDER BY similarity DESC
    LIMIT match_count;
$$;

-- Function to update learning patterns
CREATE OR REPLACE FUNCTION update_learning_pattern(
    p_pattern_type TEXT,
    p_pattern_data JSONB,
    p_effectiveness FLOAT DEFAULT 0.0
)
RETURNS VOID
LANGUAGE plpgsql
AS $$
BEGIN
    INSERT INTO learning_patterns (pattern_type, pattern_data, effectiveness_score)
    VALUES (p_pattern_type, p_pattern_data, p_effectiveness)
    ON CONFLICT (pattern_type, pattern_data)
    DO UPDATE SET
        frequency = frequency + 1,
        effectiveness_score = (effectiveness_score + p_effectiveness) / 2,
        updated_at = NOW();
END;
$$;

-- Function to get popular search patterns
CREATE OR REPLACE FUNCTION get_popular_patterns(
    p_pattern_type TEXT,
    p_limit INT DEFAULT 10
)
RETURNS TABLE(
    pattern_type TEXT,
    pattern_data JSONB,
    frequency INTEGER,
    effectiveness_score FLOAT
)
LANGUAGE sql
AS $$
    SELECT
        pattern_type,
        pattern_data,
        frequency,
        effectiveness_score
    FROM learning_patterns
    WHERE pattern_type = p_pattern_type
    ORDER BY frequency DESC, effectiveness_score DESC
    LIMIT p_limit;
$$;

-- Views for common queries
CREATE OR REPLACE VIEW code_summary AS
SELECT
    file_name,
    COUNT(*) as chunk_count,
    MAX(created_at) as last_updated,
    array_agg(DISTINCT chunk_type) as chunk_types
FROM code_embeddings
GROUP BY file_name;

CREATE OR REPLACE VIEW search_analytics AS
SELECT
    DATE_TRUNC('day', created_at) as search_date,
    COUNT(*) as searches_per_day,
    AVG(results_count) as avg_results,
    AVG(response_time_ms) as avg_response_time
FROM rag_search_history
GROUP BY DATE_TRUNC('day', created_at)
ORDER BY search_date DESC;

-- Triggers to automatically update timestamps
CREATE OR REPLACE FUNCTION update_updated_at()
RETURNS TRIGGER
LANGUAGE plpgsql
AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$;

CREATE TRIGGER code_embeddings_updated_at
    BEFORE UPDATE ON code_embeddings
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at();

CREATE TRIGGER learning_patterns_updated_at
    BEFORE UPDATE ON learning_patterns
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at();

-- =====================================================
-- INDEXES FOR PERFORMANCE OPTIMIZATION
-- =====================================================

-- Composite index for file + chunk type queries
CREATE INDEX IF NOT EXISTS idx_file_chunk_type
ON code_embeddings(file_path, chunk_type);

-- Index for similarity search performance
CREATE INDEX IF NOT EXISTS idx_embedding_cosine
ON code_embeddings USING ivfflat (embedding vector_cosine_ops);

-- Index for recent searches
CREATE INDEX IF NOT EXISTS idx_recent_searches
ON rag_search_history(created_at DESC, query);

-- =====================================================
-- SAMPLE QUERIES FOR TESTING
-- =====================================================

-- Test semantic search
-- SELECT * FROM semantic_code_search(
--     '[0.1,0.2,0.3,...]'::vector,  -- Your query embedding
--     0.7,  -- Threshold
--     5,     -- Limit
--     NULL,   -- No file filter
--     NULL    -- No chunk type filter
-- );

-- Test learning pattern update
-- SELECT update_learning_pattern(
--     'search_query',
--     '{"query": "authentication", "results": 5}'::jsonb,
--     0.8
-- );

-- Get code summary
-- SELECT * FROM code_summary WHERE file_name LIKE '%auth%';
"""
        return schema

    def create_sample_queries(self) -> str:
        """Generate sample queries for testing"""
        return """
-- =====================================================
-- SAMPLE QUERIES FOR YOUR RAG SYSTEM
-- =====================================================

-- 1. Find authentication-related code
SELECT
    file_name,
    chunk_type,
    similarity,
    LEFT(content, 100) as preview
FROM semantic_code_search(
    '[0.1,0.2,0.3]'::vector,  -- Replace with actual embedding
    0.6,  -- Lower threshold for broader results
    10,
    NULL,
    NULL
)
WHERE file_name ILIKE '%auth%' OR chunk_type = 'function'
ORDER BY similarity DESC;

-- 2. Get search analytics
SELECT
    search_date,
    searches_per_day,
    ROUND(avg_results::numeric, 2) as avg_results,
    ROUND(avg_response_time::numeric, 2) as avg_response_time_ms
FROM search_analytics
WHERE search_date >= CURRENT_DATE - INTERVAL '7 days'
ORDER BY search_date DESC;

-- 3. Find most effective learning patterns
SELECT
    pattern_type,
    jsonb_extract_path_text(pattern_data, '{query}') as search_query,
    frequency,
    effectiveness_score
FROM get_popular_patterns('search_query', 5)
WHERE effectiveness_score > 0.7
ORDER BY effectiveness_score DESC;

-- 4. Code insight analysis
SELECT
    file_name,
    insight_type,
    confidence_score,
    LEFT(insight, 50) as insight_preview
FROM code_insights
WHERE confidence_score > 0.8
    AND created_at >= CURRENT_DATE - INTERVAL '30 days'
ORDER BY confidence_score DESC, created_at DESC;

-- 5. Performance monitoring
SELECT
    'code_embeddings' as table_name,
    COUNT(*) as total_rows,
    COUNT(DISTINCT file_path) as unique_files,
    MAX(created_at) as last_update
FROM code_embeddings
UNION ALL
SELECT
    'rag_search_history' as table_name,
    COUNT(*) as total_rows,
    COUNT(DISTINCT query) as unique_queries,
    MAX(created_at) as last_update
FROM rag_search_history
UNION ALL
SELECT
    'learning_patterns' as table_name,
    COUNT(*) as total_rows,
    COUNT(DISTINCT pattern_type) as unique_patterns,
    AVG(effectiveness_score) as avg_effectiveness
FROM learning_patterns;
"""

    def print_setup_instructions(self):
        """Print clear setup instructions"""
        instructions = """
🗄️  RAG DATABASE SETUP INSTRUCTIONS
======================================

STEP 1: Create Supabase Project (if not done)
--------------------------------------
1. Go to https://supabase.com
2. Create new project or use existing
3. Go to Settings → Database
4. Note your Project URL and Anon Key

STEP 2: Run SQL Schema
----------------------
Copy and paste the SQL schema into your Supabase SQL Editor:
https://app.supabase.com/project/_/sql

STEP 3: Update Environment Variables
-----------------------------------
Add these to your .env file:
SUPABASE_URL=https://your-project.supabase.co
SUPABASE_KEY=your-anon-key-here

STEP 4: Verify Setup
-------------------
Test the setup with:
source .venv/bin/activate && python -m src.ai.grok_rag_fast status

STEP 5: Start Indexing
----------------------
Index your code with:
source .venv/bin/activate && python -m src.ai.grok_rag_fast ask --query "test search"

BENEFITS OF THIS SCHEMA:
✅ Optimized for vector similarity search
✅ Includes learning and analytics
✅ Supports file and chunk type filtering
✅ Automatic timestamp management
✅ Performance monitoring views
✅ Scalable to millions of code chunks
"""
        print(instructions)

    def generate_migration_script(self) -> str:
        """Generate a migration script for existing data"""
        return """
-- =====================================================
-- MIGRATION SCRIPT FOR EXISTING DATA
-- =====================================================

-- If you have existing code data, migrate it:
-- This assumes you have a table called 'legacy_code_data'

-- Step 1: Create legacy data table (if needed)
CREATE TABLE IF NOT EXISTS legacy_code_data (
    file_path TEXT,
    content TEXT,
    metadata JSONB
);

-- Step 2: Migrate to new structure
INSERT INTO code_embeddings (
    file_path,
    file_name,
    content,
    chunk_type,
    metadata,
    created_at
)
SELECT
    ld.file_path,
    SPLIT_PART(ld.file_path, '/', ARRAY_LENGTH(SPLIT_PART(ld.file_path, '/')) as file_name,
    ld.content,
    'legacy_migration' as chunk_type,
    ld.metadata,
    NOW()
FROM legacy_code_data ld
WHERE NOT EXISTS (
    SELECT 1 FROM code_embeddings ce
    WHERE ce.file_path = ld.file_path
);

-- Step 3: Clean up (optional)
-- DROP TABLE IF EXISTS legacy_code_data;
"""

    def test_database_connection(self) -> bool:
        """Test database connection"""
        if not self.supabase_agent.is_available():
            print("❌ SupabaseAgent not available - check credentials")
            return False

        try:
            # Test basic operation
            result = self.supabase_agent.track_event(
                "rag_test",
                {"test": "database_connection", "timestamp": "2024-01-01T00:00:00Z"},
            )
            return result
        except Exception as e:
            print(f"❌ Database test failed: {e}")
            return False

    def get_setup_summary(self) -> Dict[str, Any]:
        """Get complete setup summary"""
        return {
            "database_ready": self.supabase_agent.is_available(),
            "groq_client": self.groq_client.__class__.__name__,
            "tables_created": [
                "code_embeddings",
                "rag_search_history",
                "code_insights",
                "learning_patterns",
            ],
            "features": [
                "vector_similarity_search",
                "learning_patterns",
                "search_analytics",
                "code_insights",
                "performance_monitoring",
            ],
            "next_steps": [
                "Run SQL schema in Supabase",
                "Test database connection",
                "Start indexing code",
                "Begin semantic search",
            ],
        }


def main():
    """Main setup function"""
    import argparse

    parser = argparse.ArgumentParser(description="RAG Database Setup")
    parser.add_argument(
        "action", choices=["schema", "instructions", "test", "migrate", "summary"]
    )

    args = parser.parse_args()

    try:
        setup = RAGDatabaseSetup()

        if args.action == "schema":
            print("📋 RAG Database Schema:")
            print("=" * 50)
            print(setup.generate_rag_schema())

        elif args.action == "instructions":
            setup.print_setup_instructions()

        elif args.action == "test":
            print("🧪 Testing database connection...")
            success = setup.test_database_connection()
            print(f"✅ Database test: {'PASSED' if success else 'FAILED'}")

        elif args.action == "migrate":
            print("🔄 Generating migration script...")
            print(setup.generate_migration_script())

        elif args.action == "summary":
            summary = setup.get_setup_summary()
            print("📊 Setup Summary:")
            print("=" * 30)
            for key, value in summary.items():
                if isinstance(value, list):
                    print(f"{key}:")
                    for item in value:
                        print(f"  - {item}")
                else:
                    print(f"{key}: {value}")

    except Exception as e:
        print(f"❌ Setup error: {e}")


if __name__ == "__main__":
    main()
