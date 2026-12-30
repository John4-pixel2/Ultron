-- =====================================================
-- RAG DATABASE SCHEMA for Code Intelligence
-- =====================================================
-- Run this in your Supabase SQL Editor: https://app.supabase.com/project/_/sql

-- Enable pgvector for embeddings (required for vector similarity)
CREATE EXTENSION IF NOT EXISTS vector;

-- Main code embeddings table
CREATE TABLE IF NOT EXISTS code_embeddings (
    id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
    file_path TEXT NOT NULL,
    file_name TEXT NOT NULL,
    content TEXT NOT NULL,
    start_line INTEGER,
    end_line INTEGER,
    chunk_type TEXT NOT NULL,  -- 'function', 'class', 'imports', 'code_block'
    embedding vector(1536),  -- Groq/OpenAI embedding dimensions
    metadata JSONB,  -- Additional metadata like functions, classes, etc.
    file_hash TEXT,  -- For detecting file changes
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW(),

    -- Indexes for fast search
    INDEX idx_file_path (file_path),
    INDEX idx_file_name (file_name),
    INDEX idx_chunk_type (chunk_type),
    INDEX idx_created_at (created_at),
    INDEX idx_file_hash (file_hash)
);

-- Search history table (tracks all RAG searches)
CREATE TABLE IF NOT EXISTS rag_search_history (
    id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
    query TEXT NOT NULL,
    results JSONB,  -- Store search results
    search_type TEXT DEFAULT 'semantic',  -- 'semantic', 'keyword', 'hybrid'
    results_count INTEGER DEFAULT 0,
    response_time_ms INTEGER,  -- Performance tracking
    user_feedback INTEGER DEFAULT 0,  -- 1=helpful, 0=not helpful
    created_at TIMESTAMP DEFAULT NOW(),

    INDEX idx_query (query),
    INDEX idx_search_type (search_type),
    INDEX idx_created_at (created_at),
    INDEX idx_user_feedback (user_feedback)
);

-- Code insights table (AI-generated insights about code)
CREATE TABLE IF NOT EXISTS code_insights (
    id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
    file_path TEXT NOT NULL,
    insight_type TEXT NOT NULL,  -- 'security', 'performance', 'architecture', 'refactoring'
    insight TEXT NOT NULL,
    confidence_score FLOAT DEFAULT 0.0,  -- AI confidence in the insight
    metadata JSONB,  -- Additional context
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
    pattern_data JSONB NOT NULL,  -- The actual pattern
    frequency INTEGER DEFAULT 1,  -- How often this pattern occurs
    effectiveness_score FLOAT DEFAULT 0.0,  -- How effective this pattern is
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW(),

    INDEX idx_pattern_type (pattern_type),
    INDEX idx_frequency (frequency),
    INDEX idx_effectiveness (effectiveness_score)
);

-- File processing queue (tracks files to be processed)
CREATE TABLE IF NOT EXISTS file_processing_queue (
    id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
    file_path TEXT NOT NULL,
    status TEXT DEFAULT 'pending',  -- 'pending', 'processing', 'completed', 'failed'
    priority INTEGER DEFAULT 0,  -- Higher number = higher priority
    error_message TEXT,
    attempts INTEGER DEFAULT 0,
    created_at TIMESTAMP DEFAULT NOW(),
    processed_at TIMESTAMP,

    INDEX idx_status (status),
    INDEX idx_priority (priority),
    INDEX idx_created_at (created_at)
);

-- =====================================================
-- SIMILARITY SEARCH FUNCTIONS
-- =====================================================

-- Main semantic search function (optimized for pgvector)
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

-- Hybrid search (semantic + keyword)
CREATE OR REPLACE FUNCTION hybrid_code_search(
    query_embedding vector(1536),
    query_keywords TEXT DEFAULT NULL,
    match_threshold FLOAT DEFAULT 0.6,
    match_count INT DEFAULT 10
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
    similarity FLOAT,
    keyword_score FLOAT
)
LANGUAGE sql
AS $$
    SELECT
        ce.*,
        1 - (ce.embedding <=> query_embedding) as similarity,
        CASE
            WHEN query_keywords IS NOT NULL THEN
                (LENGTH(ce.content) - LENGTH(REPLACE(LOWER(ce.content), LOWER(query_keywords), ''))::FLOAT) / LENGTH(ce.content)
            ELSE 0.0
        END as keyword_score
    FROM code_embeddings ce
    WHERE 1 - (ce.embedding <=> query_embedding) > match_threshold
        AND (query_keywords IS NULL OR ce.content ILIKE '%' || query_keywords || '%')
    ORDER BY (similarity * 0.7 + keyword_score * 0.3) DESC
    LIMIT match_count;
$$;

-- =====================================================
-- LEARNING AND ANALYTICS FUNCTIONS
-- =====================================================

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

-- =====================================================
-- VIEWS FOR ANALYTICS
-- =====================================================

-- Code summary view
CREATE OR REPLACE VIEW code_summary AS
SELECT
    file_name,
    COUNT(*) as chunk_count,
    MAX(created_at) as last_updated,
    array_agg(DISTINCT chunk_type) as chunk_types,
    COUNT(DISTINCT file_path) as file_count
FROM code_embeddings
GROUP BY file_name
ORDER BY chunk_count DESC;

-- Search analytics view
CREATE OR REPLACE VIEW search_analytics AS
SELECT
    DATE_TRUNC('day', created_at) as search_date,
    COUNT(*) as searches_per_day,
    AVG(results_count) as avg_results,
    AVG(response_time_ms) as avg_response_time_ms,
    SUM(CASE WHEN user_feedback = 1 THEN 1 ELSE 0 END) as helpful_count,
    SUM(CASE WHEN user_feedback = 0 THEN 1 ELSE 0 END) as not_helpful_count
FROM rag_search_history
GROUP BY DATE_TRUNC('day', created_at)
ORDER BY search_date DESC;

-- Learning effectiveness view
CREATE OR REPLACE VIEW learning_effectiveness AS
SELECT
    pattern_type,
    COUNT(*) as total_patterns,
    AVG(frequency) as avg_frequency,
    AVG(effectiveness_score) as avg_effectiveness,
    MAX(effectiveness_score) as max_effectiveness
FROM learning_patterns
GROUP BY pattern_type
ORDER BY avg_effectiveness DESC;

-- =====================================================
-- TRIGGERS FOR AUTOMATIC UPDATES
-- =====================================================

-- Auto-update timestamps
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
-- PERFORMANCE INDEXES
-- =====================================================

-- Composite index for file + chunk type queries
CREATE INDEX IF NOT EXISTS idx_file_chunk_type
ON code_embeddings(file_path, chunk_type);

-- Vector index for similarity search (IVFFlat for exact matches)
CREATE INDEX IF NOT EXISTS idx_embedding_cosine
ON code_embeddings USING ivfflat (embedding vector_cosine_ops);

-- Vector index for similarity search (IVFFlat for approximate)
CREATE INDEX IF NOT EXISTS idx_embedding_l2
ON code_embeddings USING ivfflat (embedding vector_l2_ops);

-- Index for recent searches
CREATE INDEX IF NOT EXISTS idx_recent_searches
ON rag_search_history(created_at DESC, query);

-- Index for learning patterns lookup
CREATE INDEX IF NOT EXISTS idx_learning_pattern_lookup
ON learning_patterns(pattern_type, pattern_data);

-- =====================================================
-- SAMPLE QUERIES FOR TESTING
-- =====================================================

-- Test semantic search
/*
SELECT
    file_name,
    chunk_type,
    similarity,
    LEFT(content, 100) as preview
FROM semantic_code_search(
    '[0.1,0.2,0.3]'::vector,  -- Replace with actual embedding
    0.7,  -- Threshold
    10,     -- Limit
    NULL,   -- No file filter
    NULL    -- No chunk type filter
)
WHERE file_name ILIKE '%auth%' OR chunk_type = 'function'
ORDER BY similarity DESC;
*/

-- Test hybrid search
/*
SELECT
    file_name,
    similarity,
    keyword_score,
    (similarity * 0.7 + keyword_score * 0.3) as combined_score
FROM hybrid_code_search(
    '[0.1,0.2,0.3]'::vector,
    'authentication',  -- Keywords
    0.6,
    10
)
ORDER BY combined_score DESC;
*/

-- Get search analytics
/*
SELECT
    search_date,
    searches_per_day,
    ROUND(avg_results::numeric, 2) as avg_results,
    ROUND(avg_response_time_ms::numeric, 2) as avg_response_time_ms,
    helpful_count,
    not_helpful_count
FROM search_analytics
WHERE search_date >= CURRENT_DATE - INTERVAL '7 days'
ORDER BY search_date DESC;
*/

-- Get most effective learning patterns
/*
SELECT
    pattern_type,
    jsonb_extract_path_text(pattern_data, '{query}') as search_query,
    frequency,
    effectiveness_score
FROM get_popular_patterns('search_query', 5)
WHERE effectiveness_score > 0.7
ORDER BY effectiveness_score DESC;
*/

-- =====================================================
-- SETUP COMPLETE
-- =====================================================

-- Your RAG database is now ready for:
-- ✅ Vector similarity search
-- ✅ Hybrid semantic + keyword search
-- ✅ Learning and pattern recognition
-- ✅ Search analytics and monitoring
-- ✅ Performance optimization
-- ✅ Scalable to millions of code chunks

-- Next steps:
-- 1. Add SUPABASE_URL and SUPABASE_KEY to .env
-- 2. Test connection with your RAG system
-- 3. Start indexing your 669 code files
-- 4. Begin intelligent semantic search
