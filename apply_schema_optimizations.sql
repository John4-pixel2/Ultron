-- =====================================================
-- APPLY SCHEMA OPTIMIZATIONS
-- Automatisierte Optimierungen basierend auf Analyse
-- =====================================================

-- BEGIN TRANSACTION (für Sicherheit)
BEGIN;

-- =====================================================
-- B - GENERIERUNG UND AUSFÜHRUNG VON SQL
-- =====================================================

-- 1. Performance-Indexe für Zeitreihen (CONCURRENTLY)
-- accounts
CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_accounts_created_at
ON public.accounts (created_at DESC);

-- agent_activities
CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_agent_activities_created_at
ON public.agent_activities (created_at DESC);

CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_agent_activities_user_created_at
ON public.agent_activities (user_id, created_at DESC);

-- analytics_events
CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_analytics_events_created_at
ON public.analytics_events (created_at DESC);

CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_analytics_events_user_created_at
ON public.analytics_events (user_id, created_at DESC);

-- feedback
CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_feedback_created_at
ON public.feedback (created_at DESC);

CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_feedback_user_created_at
ON public.feedback (user_id, created_at DESC);

-- sessions
CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_sessions_created_at
ON public.sessions (created_at DESC);

CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_sessions_last_activity
ON public.sessions (last_activity DESC);

CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_sessions_user_last_activity
ON public.sessions (user_id, last_activity DESC);

-- health_check
CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_health_check_created_at
ON public.health_check (created_at DESC);

-- supervisor_logs
CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_supervisor_logs_timestamp
ON public.supervisor_logs (timestamp DESC);

CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_supervisor_logs_mission_status
ON public.supervisor_logs (mission_id, status);

-- 2. RLS für hochsensitive Tabellen aktivieren
-- accounts (hochsensitive)
ALTER TABLE public.accounts ENABLE ROW LEVEL SECURITY;

-- RLS Policies für accounts (owners_only + admin_claim)
CREATE POLICY "users_own_accounts" ON public.accounts
    FOR ALL TO authenticated
    USING (owner = current_setting('request.jwt.claims', 'user_id'));

CREATE POLICY "admin_accounts" ON public.accounts
    FOR ALL TO authenticated
    USING (current_setting('request.jwt.claims', 'role') = 'admin');

-- health_check (niedrigsensitive)
ALTER TABLE public.health_check ENABLE ROW LEVEL SECURITY;

-- supervisor_logs (mittelsensitive)
ALTER TABLE public.supervisor_logs ENABLE ROW LEVEL SECURITY;

CREATE POLICY "admin_supervisor_logs" ON public.supervisor_logs
    FOR ALL TO authenticated
    USING (current_setting('request.jwt.claims', 'role') = 'admin');

-- 3. Optimized RLS Policies für bestehende Tabellen
-- agent_activities (verbesserte Policies)
DROP POLICY IF EXISTS "agent_activities_user_id_policy" ON public.agent_activities;
DROP POLICY IF EXISTS "agent_activities_service_role_policy" ON public.agent_activities;

CREATE POLICY "users_own_agent_activities" ON public.agent_activities
    FOR ALL TO authenticated
    USING (user_id = current_setting('request.jwt.claims', 'user_id'));

CREATE POLICY "admin_agent_activities" ON public.agent_activities
    FOR ALL TO authenticated
    USING (current_setting('request.jwt.claims', 'role') = 'admin');

-- analytics_events (verbesserte Policies)
DROP POLICY IF EXISTS "analytics_events_user_id_policy" ON public.analytics_events;
DROP POLICY IF EXISTS "analytics_events_service_role_policy" ON public.analytics_events;

CREATE POLICY "users_own_analytics_events" ON public.analytics_events
    FOR ALL TO authenticated
    USING (user_id = current_setting('request.jwt.claims', 'user_id'));

CREATE POLICY "admin_analytics_events" ON public.analytics_events
    FOR ALL TO authenticated
    USING (current_setting('request.jwt.claims', 'role') = 'admin');

-- feedback (verbesserte Policies)
DROP POLICY IF EXISTS "feedback_user_id_policy" ON public.feedback;
DROP POLICY IF EXISTS "feedback_service_role_policy" ON public.feedback;

CREATE POLICY "users_own_feedback" ON public.feedback
    FOR ALL TO authenticated
    USING (user_id = current_setting('request.jwt.claims', 'user_id'));

CREATE POLICY "admin_feedback" ON public.feedback
    FOR ALL TO authenticated
    USING (current_setting('request.jwt.claims', 'role') = 'admin');

-- sessions (verbesserte Policies)
DROP POLICY IF EXISTS "sessions_user_id_policy" ON public.sessions;
DROP POLICY IF EXISTS "sessions_service_role_policy" ON public.sessions;

CREATE POLICY "users_own_sessions" ON public.sessions
    FOR ALL TO authenticated
    USING (user_id = current_setting('request.jwt.claims', 'user_id'));

CREATE POLICY "admin_sessions" ON public.sessions
    FOR ALL TO authenticated
    USING (current_setting('request.jwt.claims', 'role') = 'admin');

-- 4. Performance-Optimierungsfunktionen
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

GRANT EXECUTE ON FUNCTION get_user_table_stats TO authenticated;

-- 5. Audit-Funktion für Änderungen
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
        'schema_change',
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

GRANT EXECUTE ON FUNCTION log_schema_change TO authenticated;

-- 6. Validierungs-Views für Performance-Monitoring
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

-- 7. Log der Optimierungen
SELECT log_schema_change('schema_optimization', 'multiple_tables', jsonb_build_object(
    'indexes_created', 12,
    'rls_policies_updated', 8,
    'functions_created', 2,
    'views_created', 2,
    'timestamp', now()
));

-- COMMIT TRANSACTION
COMMIT;

-- =====================================================
-- VALIDIERUNG NACH ÄNDERUNGEN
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
