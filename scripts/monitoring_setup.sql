-- ============================================================
-- 📊 MONITORING SETUP FOR SECURITY AUDIT LOG
-- Views and functions for monitoring SQL executions
-- ============================================================

-- 1. Daily Execution Summary View
CREATE OR REPLACE VIEW daily_sql_executions AS
SELECT 
    DATE(executed_at) as execution_date,
    executed_by,
    COUNT(*) as total_executions,
    SUM(CASE WHEN success THEN 1 ELSE 0 END) as successful,
    SUM(CASE WHEN NOT success THEN 1 ELSE 0 END) as failed,
    MIN(executed_at) as first_execution,
    MAX(executed_at) as last_execution
FROM admin_sql_log
WHERE executed_at > CURRENT_DATE - INTERVAL '30 days'
GROUP BY DATE(executed_at), executed_by
ORDER BY execution_date DESC;

-- 2. Failed Executions Alert View
CREATE OR REPLACE VIEW failed_sql_executions AS
SELECT 
    id,
    executed_by,
    LEFT(sql_text, 200) as sql_preview,
    executed_at,
    error_message
FROM admin_sql_log
WHERE success = false
AND executed_at > CURRENT_DATE - INTERVAL '7 days'
ORDER BY executed_at DESC;

-- 3. Security Critical Operations View
CREATE OR REPLACE VIEW security_critical_operations AS
SELECT 
    id,
    executed_by,
    sql_text,
    executed_at,
    success
FROM admin_sql_log
WHERE (
    sql_text ILIKE '%DROP%' OR
    sql_text ILIKE '%DELETE%' OR
    sql_text ILIKE '%GRANT%' OR
    sql_text ILIKE '%REVOKE%' OR
    sql_text ILIKE '%ALTER USER%' OR
    sql_text ILIKE '%CREATE POLICY%' OR
    sql_text ILIKE '%ENABLE ROW LEVEL%'
)
AND executed_at > CURRENT_DATE - INTERVAL '30 days'
ORDER BY executed_at DESC;

-- 4. Function to get execution summary
CREATE OR REPLACE FUNCTION get_execution_summary(days_back int DEFAULT 7)
RETURNS TABLE (
    metric text,
    value bigint
) AS $$
BEGIN
    RETURN QUERY
    SELECT 'Total Executions'::text, COUNT(*)::bigint
    FROM admin_sql_log
    WHERE executed_at > NOW() - (days_back || ' days')::interval;
    
    RETURN QUERY
    SELECT 'Successful'::text, COUNT(*)::bigint
    FROM admin_sql_log
    WHERE executed_at > NOW() - (days_back || ' days')::interval
    AND success = true;
    
    RETURN QUERY
    SELECT 'Failed'::text, COUNT(*)::bigint
    FROM admin_sql_log
    WHERE executed_at > NOW() - (days_back || ' days')::interval
    AND success = false;
    
    RETURN QUERY
    SELECT 'Unique Users'::text, COUNT(DISTINCT executed_by)::bigint
    FROM admin_sql_log
    WHERE executed_at > NOW() - (days_back || ' days')::interval;
END;
$$ LANGUAGE plpgsql SECURITY DEFINER;

-- 5. Create pg_cron job for daily cleanup (if pg_cron is available)
-- This keeps only last 90 days of logs
DO $$
BEGIN
    -- Check if pg_cron extension exists
    IF EXISTS (SELECT 1 FROM pg_extension WHERE extname = 'pg_cron') THEN
        -- Schedule daily cleanup at 3 AM
        PERFORM cron.schedule(
            'cleanup-old-sql-logs',
            '0 3 * * *',
            'DELETE FROM admin_sql_log WHERE executed_at < NOW() - INTERVAL ''90 days'';'
        );
        RAISE NOTICE 'pg_cron job scheduled for daily log cleanup';
    ELSE
        RAISE NOTICE 'pg_cron extension not available - manual cleanup required';
    END IF;
END
$$;

-- 6. Monitoring Queries (run these manually to check status)

-- Check recent activity
-- SELECT * FROM daily_sql_executions LIMIT 10;

-- Check for any failures
-- SELECT * FROM failed_sql_executions;

-- Check security critical operations
-- SELECT * FROM security_critical_operations LIMIT 20;

-- Get summary stats
-- SELECT * FROM get_execution_summary(7);

-- ============================================================
-- ✅ MONITORING SETUP COMPLETE
-- ============================================================
-- Usage:
--   SELECT * FROM daily_sql_executions;
--   SELECT * FROM failed_sql_executions;
--   SELECT * FROM security_critical_operations;
--   SELECT * FROM get_execution_summary(7);
-- ============================================================
