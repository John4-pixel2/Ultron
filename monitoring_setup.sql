-- =====================================================
-- MONITORING SETUP
-- Performance-Monitoring und Alerting
-- =====================================================

-- 1. pg_stat_statements aktivieren (falls nicht bereits)
-- Dies muss in postgresql.conf konfiguriert werden:
-- shared_preload_libraries = 'pg_stat_statements'
-- pg_stat_statements.max = 10000
-- pg_stat_statements.track = all

-- 2. Performance-Metriken Views
CREATE OR REPLACE VIEW monitoring_slow_queries AS
SELECT
    query,
    calls,
    total_exec_time,
    mean_exec_time,
    max_exec_time,
    stddev_exec_time,
    rows,
    100.0 * shared_blks_hit / nullif(shared_blks_hit + shared_blks_read, 0) AS hit_percent
FROM pg_stat_statements
WHERE mean_exec_time > 500  -- Queries > 500ms
ORDER BY mean_exec_time DESC
LIMIT 20;

CREATE OR REPLACE VIEW monitoring_connection_stats AS
SELECT
    state,
    COUNT(*) as connection_count,
    AVG(EXTRACT(EPOCH FROM (now() - query_start))) as avg_query_duration
FROM pg_stat_activity
WHERE state IS NOT NULL
GROUP BY state
ORDER BY connection_count DESC;

CREATE OR REPLACE VIEW monitoring_table_bloat AS
SELECT
    schemaname,
    tablename,
    ROUND(
        (
            CASE
                WHEN otta = 0 THEN 0.0
                ELSE s.relpages::float / otta
            END - 1
        ) * 100
    ) AS bloat_percentage,
    pg_size_pretty(s.relpages * 8192) AS table_size
FROM (
    SELECT
        schemaname,
        tablename,
        cc.reltuples,
        cc.relpages,
        otta
    FROM (
        SELECT
            schemaname,
            tablename,
            cc.reltuples,
            cc.relpages,
            (
                CASE
                    WHEN cc.relpages = 0 THEN 0.0
                    ELSE CEIL(cc.reltuples / (
                        (
                            (8192 - 24) /
                            (MAX(COALESCE(null_frac, 0)) + 1)
                        ) /
                        (MAX(COALESCE(avg_width, 0)) + 24)
                    ))
                END
            ) AS otta
        FROM pg_class c
        JOIN pg_namespace n ON n.oid = c.relnamespace
        JOIN pg_stats s ON s.schemaname = n.nspname AND s.tablename = c.relname
        JOIN (
            SELECT
                schemaname,
                tablename,
                avg_width,
                null_frac,
                SUM(CASE WHEN attnum > 0 THEN 1 ELSE 0 END) as attnum
            FROM pg_stats
            GROUP BY schemaname, tablename, avg_width, null_frac
        ) cc ON cc.schemaname = s.schemaname AND cc.tablename = s.tablename
        WHERE c.relkind = 'r'
    ) cc
    JOIN pg_class s ON s.relname = cc.tablename
    JOIN pg_namespace n ON n.oid = s.relnamespace AND n.nspname = cc.schemaname
    WHERE n.nspname = 'public'
) s
JOIN pg_class cc ON cc.relname = s.tablename
JOIN pg_namespace nn ON nn.oid = cc.relnamespace AND nn.nspname = s.schemaname
WHERE s.reltuples > 0
ORDER BY bloat_percentage DESC;

-- 3. Index-Nutzungs-Überwachung
CREATE OR REPLACE VIEW monitoring_unused_indexes AS
SELECT
    schemaname,
    tablename,
    indexname,
    idx_scan as usage_count,
    pg_size_pretty(pg_relation_size(indexrelid)) AS index_size,
    CASE
        WHEN idx_scan = 0 THEN 'UNUSED - Consider dropping'
        WHEN idx_scan < 10 THEN 'RARELY USED - Review'
        ELSE 'USED'
    END as recommendation
FROM pg_stat_user_indexes
WHERE schemaname = 'public'
ORDER BY idx_scan ASC;

-- 4. RLS-Performance-Monitoring
CREATE OR REPLACE VIEW monitoring_rls_performance AS
SELECT
    schemaname,
    tablename,
    rowsecurity as rls_enabled,
    n_tup_ins as inserts,
    n_tup_upd as updates,
    n_tup_del as deletes,
    n_live_tup as live_rows,
    n_dead_tup as dead_rows,
    last_vacuum,
    last_autovacuum
FROM pg_stat_user_tables
WHERE schemaname = 'public'
    AND rowsecurity = true
ORDER BY (n_tup_ins + n_tup_upd + n_tup_del) DESC;

-- 5. Automatische Alert-Funktionen
CREATE OR REPLACE FUNCTION check_performance_alerts()
RETURNS TABLE(
    alert_type text,
    severity text,
    message text,
    details jsonb
)
LANGUAGE plpgsql
AS $$
DECLARE
    slow_query_count bigint;
    high_bloat_count bigint;
    unused_index_count bigint;
    connection_count bigint;
BEGIN
    -- Langsame Queries prüfen
    SELECT COUNT(*) INTO slow_query_count
    FROM monitoring_slow_queries;

    IF slow_query_count > 0 THEN
        RETURN QUERY SELECT
            'slow_queries'::text,
            'HIGH'::text,
            slow_query_count || ' slow queries detected (>500ms)'::text,
            jsonb_build_object('count', slow_query_count);
    END IF;

    -- High Bloat prüfen
    SELECT COUNT(*) INTO high_bloat_count
    FROM monitoring_table_bloat
    WHERE bloat_percentage > 20;

    IF high_bloat_count > 0 THEN
        RETURN QUERY SELECT
            'high_bloat'::text,
            'MEDIUM'::text,
            high_bloat_count || ' tables with high bloat (>20%)'::text,
            jsonb_build_object('count', high_bloat_count);
    END IF;

    -- Unused Indexe prüfen
    SELECT COUNT(*) INTO unused_index_count
    FROM monitoring_unused_indexes
    WHERE usage_count = 0;

    IF unused_index_count > 0 THEN
        RETURN QUERY SELECT
            'unused_indexes'::text,
            'LOW'::text,
            unused_index_count || ' unused indexes found'::text,
            jsonb_build_object('count', unused_index_count);
    END IF;

    -- Connection Count prüfen
    SELECT COUNT(*) INTO connection_count
    FROM pg_stat_activity
    WHERE state = 'active';

    IF connection_count > 50 THEN
        RETURN QUERY SELECT
            'high_connections'::text,
            'MEDIUM'::text,
            connection_count || ' active connections detected'::text,
            jsonb_build_object('count', connection_count);
    END IF;
END;
$$;

-- 6. Prometheus Exporter kompatible Queries
CREATE OR REPLACE VIEW prometheus_metrics AS
SELECT
    'supabase_table_size_bytes' as metric_name,
    tablename as label_value,
    pg_total_relation_size(schemaname::text, tablename::text) as metric_value,
    'table' as label_name
FROM pg_stat_user_tables
WHERE schemaname = 'public'

UNION ALL

SELECT
    'supabase_index_usage_total' as metric_name,
    indexname as label_value,
    idx_scan as metric_value,
    'index' as label_name
FROM pg_stat_user_indexes
WHERE schemaname = 'public'

UNION ALL

SELECT
    'supabase_connection_count' as metric_name,
    state as label_value,
    COUNT(*) as metric_value,
    'connection_state' as label_name
FROM pg_stat_activity
WHERE state IS NOT NULL
GROUP BY state

UNION ALL

SELECT
    'supabase_rls_enabled_tables' as metric_name,
    'enabled' as label_value,
    COUNT(*) as metric_value,
    'status' as label_name
FROM pg_tables
WHERE schemaname = 'public' AND rowsecurity = true

UNION ALL

SELECT
    'supabase_rls_disabled_tables' as metric_name,
    'disabled' as label_value,
    COUNT(*) as metric_value,
    'status' as label_name
FROM pg_tables
WHERE schemaname = 'public' AND rowsecurity = false;

-- 7. Automatische Wartungsfunktionen
CREATE OR REPLACE FUNCTION auto_maintenance_recommendations()
RETURNS TABLE(
    recommendation_type text,
    priority text,
    table_name text,
    action text,
    sql_command text
)
LANGUAGE plpgsql
AS $$
BEGIN
    -- VACUUM Empfehlungen
    RETURN QUERY
    SELECT
        'vacuum'::text,
        CASE WHEN dead_rows > live_rows * 0.1 THEN 'HIGH' ELSE 'MEDIUM' END,
        tablename::text,
        'Run VACUUM ANALYZE'::text,
        'VACUUM ANALYZE public.' || tablename::text
    FROM pg_stat_user_tables
    WHERE schemaname = 'public'
        AND dead_rows > live_rows * 0.05;

    -- Index-Rebuild Empfehlungen
    RETURN QUERY
    SELECT
        'reindex'::text,
        'MEDIUM'::text,
        tablename::text,
        'Rebuild fragmented indexes'::text,
        'REINDEX INDEX CONCURRENTLY ' || indexname::text
    FROM monitoring_unused_indexes
    WHERE recommendation = 'UNUSED - Consider dropping'
        AND schemaname = 'public';

    -- Partitionierungs-Empfehlungen
    RETURN QUERY
    SELECT
        'partition'::text,
        'LOW'::text,
        tablename::text,
        'Consider time-based partitioning'::text,
        'CREATE TABLE ' || tablename || '_y2024m01 PARTITION OF ' || tablename || ' FOR VALUES FROM (''2024-01-01'') TO (''2024-02-01'');'
    FROM pg_stat_user_tables
    WHERE schemaname = 'public'
        AND n_live_tup > 100000;
END;
$$;

-- 8. Grant Berechtigungen für Monitoring
GRANT SELECT ON monitoring_slow_queries TO authenticated;
GRANT SELECT ON monitoring_connection_stats TO authenticated;
GRANT SELECT ON monitoring_table_bloat TO authenticated;
GRANT SELECT ON monitoring_unused_indexes TO authenticated;
GRANT SELECT ON monitoring_rls_performance TO authenticated;
GRANT SELECT ON prometheus_metrics TO authenticated;
GRANT EXECUTE ON FUNCTION check_performance_alerts() TO authenticated;
GRANT EXECUTE ON FUNCTION auto_maintenance_recommendations() TO authenticated;

-- 9. Beispiel für regelmäßige Performance-Checks
-- Dies kann in einem Cron-Job oder Scheduled Function ausgeführt werden
CREATE OR REPLACE FUNCTION daily_performance_check()
RETURNS void
LANGUAGE plpgsql
AS $$
DECLARE
    alert_record RECORD;
BEGIN
    -- Performance-Alerts prüfen und loggen
    FOR alert_record IN
        SELECT * FROM check_performance_alerts()
    LOOP
        INSERT INTO public.supervisor_logs (mission_id, status, message, details)
        VALUES (
            'daily_performance_check',
            'alert',
            'Performance Alert: ' || alert_record.message,
            alert_record.details
        );
    END LOOP;

    -- Wartungsempfehlungen loggen
    INSERT INTO public.supervisor_logs (mission_id, status, message, details)
    VALUES (
        'daily_performance_check',
        'completed',
        'Daily performance check completed',
        jsonb_build_object('timestamp', now())
    );
END;
$$;

GRANT EXECUTE ON FUNCTION daily_performance_check() TO authenticated;

-- 10. Nützliche Admin-Queries
-- Alle aktuellen Performance-Alerts anzeigen
-- SELECT * FROM check_performance_alerts();

-- Wartungsempfehlungen anzeigen
-- SELECT * FROM auto_maintenance_recommendations();

-- Langsamste Queries der letzten 24 Stunden
-- SELECT * FROM monitoring_slow_queries LIMIT 10;

-- Tabellen mit höchstem Bloat
-- SELECT * FROM monitoring_table_bloat WHERE bloat_percentage > 10;

-- Unbenutzte Indexe identifizieren
-- SELECT * FROM monitoring_unused_indexes WHERE usage_count < 5;

-- Prometheus-kompatible Metriken exportieren
-- SELECT * FROM prometheus_metrics;
