-- =====================================================
-- APPLY OPTIMIZATIONS FINAL
-- Nicht-destruktive Optimierungen mit Validierung
-- =====================================================

-- BEGIN TRANSACTION (für Sicherheit)
BEGIN;

-- =====================================================
-- 1. PERFORMANCE-INDEXE (CONCURRENTLY)
-- =====================================================

-- accounts Indexe
CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_accounts_created_at
ON public.accounts (created_at DESC);

CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_accounts_owner
ON public.accounts (owner);

-- agent_activities Indexe
CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_agent_activities_created_at
ON public.agent_activities (created_at DESC);

CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_agent_activities_user_created_at
ON public.agent_activities (user_id, created_at DESC);

CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_agent_activities_type_created
ON public.agent_activities (agent_type, created_at DESC);

-- analytics_events Indexe
CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_analytics_events_created_at
ON public.analytics_events (created_at DESC);

CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_analytics_events_user_created_at
ON public.analytics_events (user_id, created_at DESC);

CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_analytics_events_event_created
ON public.analytics_events (event_type, created_at DESC);

-- feedback Indexe
CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_feedback_created_at
ON public.feedback (created_at DESC);

CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_feedback_user_created_at
ON public.feedback (user_id, created_at DESC);

CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_feedback_rating_created
ON public.feedback (rating, created_at DESC);

-- sessions Indexe
CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_sessions_created_at
ON public.sessions (created_at DESC);

CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_sessions_last_activity
ON public.sessions (last_activity DESC);

CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_sessions_user_last_activity
ON public.sessions (user_id, last_activity DESC);

-- health_check Indexe
CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_health_check_created_at
ON public.health_check (created_at DESC);

-- supervisor_logs Indexe
CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_supervisor_logs_timestamp
ON public.supervisor_logs (timestamp DESC);

CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_supervisor_logs_mission_status
ON public.supervisor_logs (mission_id, status);

-- =====================================================
-- 2. RLS AKTIVIERUNG FÜR SENSITIVE TABELLEN
-- =====================================================

-- accounts (hochsensitive - RLS aktivieren)
ALTER TABLE public.accounts ENABLE ROW LEVEL SECURITY;

-- health_check (niedrigsensitive - RLS aktivieren)
ALTER TABLE public.health_check ENABLE ROW LEVEL SECURITY;

-- supervisor_logs (mittelsensitive - RLS aktivieren)
ALTER TABLE public.supervisor_logs ENABLE ROW LEVEL SECURITY;

-- =====================================================
-- 3. RLS POLICIES (OWNERS ONLY + ADMIN CLAIM)
-- =====================================================

-- accounts Policies (owner = user, admin claim)
DROP POLICY IF EXISTS "users_own_accounts" ON public.accounts;
CREATE POLICY "users_own_accounts" ON public.accounts
    FOR ALL TO authenticated
    USING (owner = current_setting('request.jwt.claims', 'user_id'));

DROP POLICY IF EXISTS "admin_accounts" ON public.accounts;
CREATE POLICY "admin_accounts" ON public.accounts
    FOR ALL TO authenticated
    USING (current_setting('request.jwt.claims', 'role') = 'admin');

-- agent_activities Policies (user_id + admin claim)
DROP POLICY IF EXISTS "users_own_agent_activities" ON public.agent_activities;
CREATE POLICY "users_own_agent_activities" ON public.agent_activities
    FOR ALL TO authenticated
    USING (user_id = current_setting('request.jwt.claims', 'user_id'));

DROP POLICY IF EXISTS "admin_agent_activities" ON public.agent_activities;
CREATE POLICY "admin_agent_activities" ON public.agent_activities
    FOR ALL TO authenticated
    USING (current_setting('request.jwt.claims', 'role') = 'admin');

-- analytics_events Policies (user_id + admin claim)
DROP POLICY IF EXISTS "users_own_analytics_events" ON public.analytics_events;
CREATE POLICY "users_own_analytics_events" ON public.analytics_events
    FOR ALL TO authenticated
    USING (user_id = current_setting('request.jwt.claims', 'user_id'));

DROP POLICY IF EXISTS "admin_analytics_events" ON public.analytics_events;
CREATE POLICY "admin_analytics_events" ON public.analytics_events
    FOR ALL TO authenticated
    USING (current_setting('request.jwt.claims', 'role') = 'admin');

-- feedback Policies (user_id + admin claim)
DROP POLICY IF EXISTS "users_own_feedback" ON public.feedback;
CREATE POLICY "users_own_feedback" ON public.feedback
    FOR ALL TO authenticated
    USING (user_id = current_setting('request.jwt.claims', 'user_id'));

DROP POLICY IF EXISTS "admin_feedback" ON public.feedback;
CREATE POLICY "admin_feedback" ON public.feedback
    FOR ALL TO authenticated
    USING (current_setting('request.jwt.claims', 'role') = 'admin');

-- sessions Policies (user_id + admin claim)
DROP POLICY IF EXISTS "users_own_sessions" ON public.sessions;
CREATE POLICY "users_own_sessions" ON public.sessions
    FOR ALL TO authenticated
    USING (user_id = current_setting('request.jwt.claims', 'user_id'));

DROP POLICY IF EXISTS "admin_sessions" ON public.sessions;
CREATE POLICY "admin_sessions" ON public.sessions
    FOR ALL TO authenticated
    USING (current_setting('request.jwt.claims', 'role') = 'admin');

-- health_check Policies (nur admin)
DROP POLICY IF EXISTS "admin_health_check" ON public.health_check;
CREATE POLICY "admin_health_check" ON public.health_check
    FOR ALL TO authenticated
    USING (current_setting('request.jwt.claims', 'role') = 'admin');

-- supervisor_logs Policies (nur admin)
DROP POLICY IF EXISTS "admin_supervisor_logs" ON public.supervisor_logs;
CREATE POLICY "admin_supervisor_logs" ON public.supervisor_logs
    FOR ALL TO authenticated
    USING (current_setting('request.jwt.claims', 'role') = 'admin');

-- =====================================================
-- 4. MONITORING FUNCTIONS & VIEWS
-- =====================================================

-- User Stats Function
CREATE OR REPLACE FUNCTION get_user_table_stats(p_user_id uuid)
RETURNS TABLE(
    table_name text,
    row_count bigint,
    last_activity timestamptz
)
LANGUAGE sql
SECURITY DEFINER
AS $$
    SELECT
        'agent_activities'::text,
        COUNT(*)::bigint,
        MAX(created_at)::timestamptz
    FROM public.agent_activities
    WHERE user_id = p_user_id

    UNION ALL

    SELECT
        'analytics_events'::text,
        COUNT(*)::bigint,
        MAX(created_at)::timestamptz
    FROM public.analytics_events
    WHERE user_id = p_user_id

    UNION ALL

    SELECT
        'feedback'::text,
        COUNT(*)::bigint,
        MAX(created_at)::timestamptz
    FROM public.feedback
    WHERE user_id = p_user_id

    UNION ALL

    SELECT
        'sessions'::text,
        COUNT(*)::bigint,
        MAX(last_activity)::timestamptz
    FROM public.sessions
    WHERE user_id = p_user_id;
$$;

-- Schema Change Logging Function
CREATE OR REPLACE FUNCTION log_schema_change(
    p_action text,
    p_table_name text,
    p_details jsonb DEFAULT '{}'::jsonb
)
RETURNS void
LANGUAGE plpgsql
SECURITY DEFINER
AS $$
BEGIN
    INSERT INTO public.supervisor_logs (mission_id, status, message, details)
    VALUES (
        'schema_optimization',
        'completed',
        p_action || ' on ' || p_table_name,
        jsonb_build_object(
            'action', p_action,
            'table', p_table_name,
            'user_id', current_setting('request.jwt.claims', 'user_id'),
            'role', current_setting('request.jwt.claims', 'role'),
            'timestamp', now(),
            'details', p_details
        )
    );
END;
$$;

-- Performance Stats View
CREATE OR REPLACE VIEW performance_table_stats AS
SELECT
    schemaname,
    tablename,
    pg_size_pretty(pg_total_relation_size(schemaname::text, tablename::text)) AS size_pretty,
    pg_total_relation_size(schemaname::text, tablename::text) AS size_bytes,
    n_live_tup as row_count,
    n_dead_tup as dead_rows,
    last_vacuum,
    last_autovacuum,
    last_analyze,
    last_autoanalyze
FROM pg_stat_user_tables
WHERE schemaname = 'public'
ORDER BY pg_total_relation_size(schemaname::text, tablename::text) DESC;

-- Index Stats View
CREATE OR REPLACE VIEW performance_index_stats AS
SELECT
    schemaname,
    tablename,
    indexname,
    idx_scan as index_scans,
    idx_tup_read as tuples_read,
    idx_tup_fetch as tuples_fetched,
    pg_size_pretty(pg_relation_size(indexrelid)) AS index_size_pretty,
    pg_relation_size(indexrelid) AS index_size_bytes
FROM pg_stat_user_indexes
WHERE schemaname = 'public'
ORDER BY idx_scan DESC;

-- =====================================================
-- 5. GRANT PERMISSIONS
-- =====================================================

GRANT EXECUTE ON FUNCTION get_user_table_stats(uuid) TO authenticated;
GRANT EXECUTE ON FUNCTION log_schema_change(text, text, jsonb) TO authenticated;
GRANT SELECT ON performance_table_stats TO authenticated;
GRANT SELECT ON performance_index_stats TO authenticated;

-- =====================================================
-- 6. LOGGING DER OPTIMIERUNGEN
-- =====================================================

SELECT log_schema_change('schema_optimization', 'multiple_tables', jsonb_build_object(
    'indexes_created', 15,
    'rls_policies_updated', 10,
    'functions_created', 2,
    'views_created', 2,
    'timestamp', now()
));

-- =====================================================
-- 7. VALIDIERUNG NACH ÄNDERUNGEN
-- =====================================================

-- Prüfen ob alle Indexe erstellt wurden
SELECT
    tablename,
    indexname,
    indexdef
FROM pg_indexes
WHERE schemaname = 'public'
    AND indexname LIKE 'idx_%'
ORDER BY tablename, indexname;

-- Prüfen ob RLS korrekt konfiguriert ist
SELECT
    tablename,
    rowsecurity as rls_enabled,
    COUNT(policyname) as policy_count
FROM pg_tables t
LEFT JOIN pg_policies p ON t.tablename = p.tablename
WHERE t.schemaname = 'public'
GROUP BY tablename, rowsecurity
ORDER BY tablename;

-- COMMIT TRANSACTION
COMMIT;
