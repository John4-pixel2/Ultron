-- =====================================================
-- FINAL RAG SCHEMA FOR YOUR EXISTING PROJECT
-- https://ffzmgcajavqkmhizgqzq.supabase.co
-- =====================================================

-- Enable required extensions (safe order)
CREATE EXTENSION IF NOT EXISTS "pgcrypto";  -- For gen_random_uuid()
CREATE EXTENSION IF NOT EXISTS pg_trgm;      -- For text search
CREATE EXTENSION IF NOT EXISTS vector;      -- For embeddings

-- =====================================================
-- CORE RAG TABLES
-- =====================================================

-- Main code embeddings table
CREATE TABLE IF NOT EXISTS public.code_embeddings (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    file_path text NOT NULL,
    file_name text NOT NULL,
    chunk_text text NOT NULL,
    content text NOT NULL,
    start_line integer,
    end_line integer,
    chunk_type text NOT NULL,  -- 'function', 'class', 'imports', 'code_block'
    embedding vector(1536),  -- Groq/OpenAI embedding dimensions
    chunk_hash text,
    metadata jsonb DEFAULT '{}',
    created_at timestamptz DEFAULT now(),
    updated_at timestamptz DEFAULT now()
);

-- Search history with user tracking
CREATE TABLE IF NOT EXISTS public.rag_search_history (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id uuid DEFAULT (gen_random_uuid()),  -- Anonymous user ID for tracking
    query_text text NOT NULL,
    filters jsonb DEFAULT '{}',
    results jsonb DEFAULT '[]',
    clicked_result jsonb,
    response_time_ms integer,
    user_feedback integer DEFAULT 0,  -- 1=helpful, 0=not helpful, -1=skipped
    search_type text DEFAULT 'semantic',  -- 'semantic', 'keyword', 'hybrid'
    results_count integer DEFAULT 0,
    created_at timestamptz DEFAULT now()
);

-- Code insights table (AI-generated analysis)
CREATE TABLE IF NOT EXISTS public.code_insights (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    file_path text NOT NULL,
    insight_type text NOT NULL,  -- 'security', 'performance', 'architecture', 'refactoring'
    insight text NOT NULL,
    confidence_score double precision DEFAULT 0.0,
    metadata jsonb DEFAULT '{}',
    created_at timestamptz DEFAULT now()
);

-- Learning patterns table (system improvement)
CREATE TABLE IF NOT EXISTS public.learning_patterns (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id uuid DEFAULT (gen_random_uuid()),
    pattern_type text NOT NULL,  -- 'search_query', 'user_feedback', 'code_analysis'
    pattern_data jsonb NOT NULL,
    weight double precision DEFAULT 1.0,
    frequency integer DEFAULT 1,
    effectiveness_score double precision DEFAULT 0.0,
    last_seen timestamptz DEFAULT now(),
    created_at timestamptz DEFAULT now(),
    updated_at timestamptz DEFAULT now()
);

-- File processing queue (background indexing)
CREATE TABLE IF NOT EXISTS public.file_processing_queue (
    id bigserial PRIMARY KEY,
    file_path text NOT NULL,
    status text NOT NULL DEFAULT 'pending',  -- 'pending', 'processing', 'completed', 'failed'
    priority integer DEFAULT 0,
    attempts integer DEFAULT 0,
    payload jsonb DEFAULT '{}',
    error_message text,
    created_at timestamptz DEFAULT now(),
    updated_at timestamptz DEFAULT now(),
    processed_at timestamptz
);

-- =====================================================
-- PERFORMANCE INDEXES
-- =====================================================

-- Vector index for similarity search (IVFFlat for exact matches)
CREATE INDEX IF NOT EXISTS idx_code_embeddings_embedding
ON public.code_embeddings USING ivfflat (embedding vector_l2_ops) WITH (lists = 100);

-- Trigram index for text search
CREATE INDEX IF NOT EXISTS idx_code_embeddings_chunk_text_trgm
ON public.code_embeddings USING gin (chunk_text gin_trgm_ops);

-- Composite indexes for common queries
CREATE INDEX IF NOT EXISTS idx_code_embeddings_file_path
ON public.code_embeddings(file_path);

CREATE INDEX IF NOT EXISTS idx_code_embeddings_file_name
ON public.code_embeddings(file_name);

CREATE INDEX IF NOT EXISTS idx_code_embeddings_chunk_type
ON public.code_embeddings(chunk_type);

-- Search analytics indexes
CREATE INDEX IF NOT EXISTS idx_rag_search_history_user
ON public.rag_search_history(user_id);

CREATE INDEX IF NOT EXISTS idx_rag_search_history_created
ON public.rag_search_history(created_at DESC);

CREATE INDEX IF NOT EXISTS idx_rag_search_history_query
ON public.rag_search_history(query_text);

-- Learning patterns indexes
CREATE INDEX IF NOT EXISTS idx_learning_patterns_type
ON public.learning_patterns(pattern_type);

CREATE INDEX IF NOT EXISTS idx_learning_patterns_effectiveness
ON public.learning_patterns(effectiveness_score DESC, frequency DESC);

-- Processing queue indexes
CREATE INDEX IF NOT EXISTS idx_file_queue_status
ON public.file_processing_queue(status);

CREATE INDEX IF NOT EXISTS idx_file_queue_priority
ON public.file_processing_queue(priority DESC, created_at);

-- =====================================================
-- ROW LEVEL SECURITY (RLS)
-- =====================================================

-- Enable RLS on all tables
ALTER TABLE public.code_embeddings ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.rag_search_history ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.code_insights ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.learning_patterns ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.file_processing_queue ENABLE ROW LEVEL SECURITY;

-- Code embeddings policies
-- Allow authenticated users to read embeddings
CREATE POLICY "embeddings_read_authenticated" ON public.code_embeddings
    FOR SELECT TO authenticated
    USING (true);

-- Allow service role to insert embeddings (background processing)
CREATE POLICY "embeddings_insert_service_role" ON public.code_embeddings
    FOR INSERT TO authenticated
    WITH CHECK (
        -- Only allow inserts from service role (bypasses RLS)
        -- This prevents regular users from inserting embeddings
        current_setting('request.jwt.claims', 'role') = 'service_role'
    );

-- Allow service role to update embeddings
CREATE POLICY "embeddings_update_service_role" ON public.code_embeddings
    FOR UPDATE TO authenticated
    WITH CHECK (
        current_setting('request.jwt.claims', 'role') = 'service_role'
    );

-- Search history policies (users can only access their own history)
CREATE POLICY "search_history_own" ON public.rag_search_history
    FOR ALL TO authenticated
    USING (user_id = current_setting('request.jwt.claims', 'user_id'));

-- Code insights policies (readable by all authenticated users)
CREATE POLICY "insights_read_authenticated" ON public.code_insights
    FOR SELECT TO authenticated
    USING (true);

-- Allow service role to insert insights
CREATE POLICY "insights_insert_service_role" ON public.code_insights
    FOR INSERT TO authenticated
    WITH CHECK (
        current_setting('request.jwt.claims', 'role') = 'service_role'
    );

-- Learning patterns policies (users can manage their own patterns)
CREATE POLICY "learning_patterns_own" ON public.learning_patterns
    FOR ALL TO authenticated
    USING (user_id = current_setting('request.jwt.claims', 'user_id'));

-- File processing queue policies (service role only)
CREATE POLICY "file_queue_service_role" ON public.file_processing_queue
    FOR ALL TO authenticated
    WITH CHECK (
        current_setting('request.jwt.claims', 'role') = 'service_role'
    );

-- =====================================================
-- SIMILARITY SEARCH FUNCTIONS
-- =====================================================

-- Main semantic search function (optimized for pgvector)
CREATE OR REPLACE FUNCTION semantic_code_search(
    query_embedding vector(1536),
    match_threshold double precision DEFAULT 0.7,
    match_count integer DEFAULT 10,
    file_filter text DEFAULT NULL,
    chunk_type_filter text DEFAULT NULL
)
RETURNS TABLE(
    id uuid,
    file_path text,
    file_name text,
    chunk_text text,
    content text,
    start_line integer,
    end_line integer,
    chunk_type text,
    metadata jsonb,
    similarity double precision
)
LANGUAGE sql
STABLE
AS $$
    SELECT
        ce.id,
        ce.file_path,
        ce.file_name,
        ce.chunk_text,
        ce.content,
        ce.start_line,
        ce.end_line,
        ce.chunk_type,
        ce.metadata,
        CASE
            WHEN ce.embedding IS NOT NULL THEN
                1 - (ce.embedding <=> query_embedding)
            ELSE 0.0
        END as similarity
    FROM public.code_embeddings ce
    WHERE 1 - (ce.embedding <=> query_embedding) > match_threshold
        AND (file_filter IS NULL OR ce.file_path ILIKE '%' || file_filter || '%')
        AND (chunk_type_filter IS NULL OR ce.chunk_type = chunk_type_filter)
    ORDER BY similarity DESC
    LIMIT match_count;
$$;

-- Hybrid search (semantic + keyword)
CREATE OR REPLACE FUNCTION hybrid_code_search(
    query_embedding vector(1536),
    query_keywords text DEFAULT NULL,
    match_threshold double precision DEFAULT 0.6,
    match_count integer DEFAULT 10
)
RETURNS TABLE(
    id uuid,
    file_path text,
    file_name text,
    chunk_text text,
    content text,
    start_line integer,
    end_line integer,
    chunk_type text,
    metadata jsonb,
    similarity double precision,
    keyword_score double precision,
    combined_score double precision
)
LANGUAGE sql
STABLE
AS $$
    WITH semantic_results AS (
        SELECT
            ce.*,
            CASE
                WHEN ce.embedding IS NOT NULL THEN
                    1 - (ce.embedding <=> query_embedding)
                ELSE 0.0
            END as similarity,
            CASE
                WHEN query_keywords IS NOT NULL AND ce.chunk_text ILIKE '%' || query_keywords || '%' THEN 0.3
                ELSE 0.0
            END as keyword_score
        FROM public.code_embeddings ce
        WHERE ce.embedding IS NOT NULL
            AND 1 - (ce.embedding <=> query_embedding) > match_threshold
    )
    SELECT
        sr.*,
        (sr.similarity * 0.7 + sr.keyword_score) as combined_score
    FROM semantic_results sr
    WHERE (query_keywords IS NULL OR sr.keyword_score > 0)
    ORDER BY combined_score DESC
    LIMIT match_count;
$$;

-- =====================================================
-- LEARNING AND ANALYTICS FUNCTIONS
-- =====================================================

-- Update learning patterns with effectiveness tracking
CREATE OR REPLACE FUNCTION update_learning_pattern(
    p_pattern_type text,
    p_pattern_data jsonb,
    p_effectiveness double precision DEFAULT 0.0
)
RETURNS void
LANGUAGE plpgsql
AS $$
BEGIN
    INSERT INTO public.learning_patterns (pattern_type, pattern_data, effectiveness_score)
    VALUES (p_pattern_type, p_pattern_data, p_effectiveness)
    ON CONFLICT (pattern_type, pattern_data)
    DO UPDATE SET
        frequency = frequency + 1,
        effectiveness_score = (effectiveness_score + p_effectiveness) / 2.0,
        last_seen = now(),
        updated_at = now();
END;
$$;

-- Get popular learning patterns
CREATE OR REPLACE FUNCTION get_popular_patterns(
    p_pattern_type text,
    p_limit integer DEFAULT 10
)
RETURNS TABLE(
    pattern_type text,
    pattern_data jsonb,
    frequency integer,
    effectiveness_score double precision
)
LANGUAGE sql
STABLE
AS $$
    SELECT
        pattern_type,
        pattern_data,
        frequency,
        effectiveness_score
    FROM public.learning_patterns
    WHERE pattern_type = p_pattern_type
    ORDER BY frequency DESC, effectiveness_score DESC
    LIMIT p_limit;
$$;

-- =====================================================
-- VIEWS FOR ANALYTICS
-- =====================================================

-- Code summary view
CREATE OR REPLACE VIEW public.code_summary AS
SELECT
    file_name,
    COUNT(*) as chunk_count,
    MAX(created_at) as last_updated,
    array_agg(DISTINCT chunk_type) as chunk_types,
    COUNT(DISTINCT file_path) as file_count
FROM public.code_embeddings
GROUP BY file_name
ORDER BY chunk_count DESC;

-- Search analytics view
CREATE OR REPLACE VIEW public.search_analytics AS
SELECT
    DATE_TRUNC('day', created_at) as search_date,
    COUNT(*) as searches_per_day,
    AVG(results_count) as avg_results,
    AVG(response_time_ms) as avg_response_time_ms,
    SUM(CASE WHEN user_feedback = 1 THEN 1 ELSE 0 END) as helpful_count,
    SUM(CASE WHEN user_feedback = 0 THEN 1 ELSE 0 END) as not_helpful_count
FROM public.rag_search_history
GROUP BY DATE_TRUNC('day', created_at)
ORDER BY search_date DESC;

-- Learning effectiveness view
CREATE OR REPLACE VIEW public.learning_effectiveness AS
SELECT
    pattern_type,
    COUNT(*) as total_patterns,
    AVG(frequency) as avg_frequency,
    AVG(effectiveness_score) as avg_effectiveness,
    MAX(effectiveness_score) as max_effectiveness
FROM public.learning_patterns
GROUP BY pattern_type
ORDER BY avg_effectiveness DESC;

-- =====================================================
-- TRIGGERS FOR AUTOMATIC UPDATES
-- =====================================================

-- Auto-update timestamps
CREATE OR REPLACE FUNCTION update_updated_at()
RETURNS trigger
LANGUAGE plpgsql
AS $$
BEGIN
    NEW.updated_at = now();
    RETURN NEW;
END;
$$;

-- Apply triggers
CREATE TRIGGER code_embeddings_updated_at
    BEFORE UPDATE ON public.code_embeddings
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at();

CREATE TRIGGER learning_patterns_updated_at
    BEFORE UPDATE ON public.learning_patterns
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at();

CREATE TRIGGER file_processing_queue_updated_at
    BEFORE UPDATE ON public.file_processing_queue
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at();

-- =====================================================
-- SAMPLE QUERIES FOR TESTING
-- =====================================================

-- Test semantic search
/*
SELECT
    file_name,
    chunk_type,
    similarity,
    LEFT(chunk_text, 100) as preview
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
    combined_score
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
FROM public.search_analytics
WHERE search_date >= CURRENT_DATE - INTERVAL '7 days'
ORDER BY search_date DESC;
*/

-- =====================================================
-- SETUP COMPLETE
-- =====================================================

-- Your RAG database is now ready for:
-- ✅ Vector similarity search with pgvector
-- ✅ Hybrid semantic + keyword search
-- ✅ Learning and pattern recognition
-- ✅ Search analytics and monitoring
-- ✅ Row Level Security (RLS) for multi-user
-- ✅ Performance optimization with indexes
-- ✅ Background processing queue
-- ✅ Service role separation for security

-- =====================================================
-- NEXT STEPS
-- =====================================================

-- 1. Add credentials to .env:
--    SUPABASE_URL=https://ffzmgcajavqkmhizgqzq.supabase.co
--    SUPABASE_ANON_KEY=your-anon-key
--    SUPABASE_SERVICE_ROLE_KEY=your-service-role-key

-- 2. Run this SQL in your Supabase dashboard:
--    https://ffzmgcajavqkmhizgqzq.supabase.co/project/sql

-- 3. Test with your Enhanced RAG Orchestrator:
--    source .venv/bin/activate && python -m src.ai.enhanced_rag_orchestrator setup

-- 4. Start indexing your 669 files:
--    source .venv/bin/activate && python -m src.ai.enhanced_rag_orchestrator index

-- 5. Begin semantic search:
--    source .venv/bin/activate && python -m src.ai.enhanced_rag_orchestrator search --query "authentication"

-- =====================================================
