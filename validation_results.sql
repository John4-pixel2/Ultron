-- =====================================================
-- VALIDIERUNG ERGEBNISSE
-- Lesende Prüfungen vor Änderungen
-- =====================================================

-- 1. Aktuelle RLS-Policies für alle public-Tabellen
SELECT
    schemaname,
    tablename,
    policyname,
    permissive,
    roles,
    cmd,
    qual,
    with_check
FROM pg_policies
WHERE schemaname = 'public'
ORDER BY tablename, policyname;

-- 2. Alle Indizes im public-Schema
SELECT
    schemaname,
    tablename,
    indexname,
    indexdef,
    idx_scan,
    idx_tup_read,
    idx_tup_fetch
FROM pg_indexes i
LEFT JOIN pg_stat_user_indexes s ON i.schemaname = s.schemaname
    AND i.tablename = s.tablename
    AND i.indexname = s.indexname
WHERE i.schemaname = 'public'
ORDER BY i.tablename, i.indexname;

-- 3. Kritische Spalten prüfen (user_id, created_at, status)
SELECT
    table_name,
    column_name,
    data_type,
    is_nullable,
    column_default
FROM information_schema.columns
WHERE table_schema = 'public'
    AND table_name IN ('accounts', 'agent_activities', 'analytics_events', 'feedback', 'sessions', 'health_check', 'supervisor_logs')
    AND column_name IN ('user_id', 'created_at', 'status', 'last_activity', 'timestamp', 'owner')
ORDER BY table_name, column_name;

-- 4. RLS Status aller Tabellen
SELECT
    schemaname,
    tablename,
    rowsecurity as rls_enabled
FROM pg_tables
WHERE schemaname = 'public'
ORDER BY tablename;

-- 5. Tabellengrößen und Zeilenzahlen
SELECT
    schemaname,
    tablename,
    pg_size_pretty(pg_total_relation_size(schemaname::text, tablename::text)) AS size,
    pg_total_relation_size(schemaname::text, tablename::text) AS bytes,
    n_live_tup as row_count,
    n_dead_tup as dead_rows,
    last_vacuum,
    last_autovacuum,
    last_analyze,
    last_autoanalyze
FROM pg_stat_user_tables
WHERE schemaname = 'public'
ORDER BY pg_total_relation_size(schemaname::text, tablename::text) DESC;
