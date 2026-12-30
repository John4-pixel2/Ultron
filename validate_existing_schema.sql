-- =====================================================
-- VALIDIERUNG DES BESTEHENDEN SCHEMAS
-- Lesende Validierungen vor Änderungen
-- =====================================================

-- 1. RLS Policies für alle RLS-aktivierten Tabellen auflisten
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
    AND tablename IN ('feedback', 'analytics_events', 'sessions', 'agent_activities')
ORDER BY tablename, policyname;

-- 2. Alle Indizes für Tabellen im public-Schema auflisten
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
    AND table_name IN ('accounts', 'agent_activities', 'analytics_events', 'feedback', 'sessions')
    AND column_name IN ('user_id', 'created_at', 'status', 'last_activity')
ORDER BY table_name, column_name;

-- 4. Tabellengrößen und Zeilenzahlen
SELECT
    schemaname,
    tablename,
    pg_size_pretty(pg_total_relation_size(schemaname::text, tablename::text)) AS size,
    pg_total_relation_size(schemaname::text, tablename::text) AS bytes,
    n_live_tup as row_count
FROM pg_stat_user_tables
WHERE schemaname = 'public'
ORDER BY pg_total_relation_size(schemaname::text, tablename::text) DESC;

-- 5. RLS Status prüfen
SELECT
    schemaname,
    tablename,
    rowsecurity as rls_enabled
FROM pg_tables
WHERE schemaname = 'public'
ORDER BY tablename;
