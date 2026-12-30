-- ============================================================
-- 🔐 SERVICE_ROLE WRITE POLICIES (Optional Enhancement)
-- Add these if service_role needs write access to system tables
-- ============================================================

-- ============================================================
-- HEALTH_CHECK TABLE - Service Role Write Access
-- ============================================================

-- Policy: Allow service_role to INSERT health check records
CREATE POLICY "health_check_service_insert" ON health_check
  FOR INSERT TO service_role
  WITH CHECK (true);

-- Policy: Allow service_role to UPDATE (maintenance windows)
CREATE POLICY "health_check_service_update" ON health_check
  FOR UPDATE TO service_role
  USING (true)
  WITH CHECK (true);

-- Policy: Allow service_role to DELETE old records
CREATE POLICY "health_check_service_delete" ON health_check
  FOR DELETE TO service_role
  USING (true);

-- ============================================================
-- SUPERVISOR_LOGS TABLE - Service Role Write Access
-- ============================================================

-- Policy: Allow service_role to INSERT supervisor logs
CREATE POLICY "supervisor_logs_service_insert" ON supervisor_logs
  FOR INSERT TO service_role
  WITH CHECK (true);

-- Policy: Allow service_role to UPDATE log status
CREATE POLICY "supervisor_logs_service_update" ON supervisor_logs
  FOR UPDATE TO service_role
  USING (true)
  WITH CHECK (true);

-- Policy: Allow service_role to DELETE old logs (cleanup)
CREATE POLICY "supervisor_logs_service_delete" ON supervisor_logs
  FOR DELETE TO service_role
  USING (true);

-- ============================================================
-- ADMIN_SQL_LOG TABLE - Service Role Maintenance
-- ============================================================

-- Policy: Allow service_role to cleanup old audit logs
CREATE POLICY "admin_sql_log_service_delete" ON admin_sql_log
  FOR DELETE TO service_role
  USING (executed_at < NOW() - INTERVAL '90 days');

-- ============================================================
-- VERIFICATION
-- ============================================================

-- Check all policies for service_role
SELECT 
    tablename,
    policyname,
    cmd as operation,
    roles::text as applies_to
FROM pg_policies
WHERE roles @> '{service_role}'::name[]
ORDER BY tablename, policyname;

-- ============================================================
-- NOTES
-- ============================================================
-- - Run these ONLY if your application needs service_role writes
-- - service_role has elevated privileges - use with caution
-- - These policies allow unrestricted writes (true condition)
-- - Consider adding more specific checks for production
-- ============================================================
