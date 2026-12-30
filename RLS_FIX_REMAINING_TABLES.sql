-- ============================================================
-- 🚨 RLS FIX FOR REMAINING VULNERABLE TABLES
-- health_check and supervisor_logs (no owner columns)
-- ============================================================

-- ============================================================
-- 1. HEALTH_CHECK TABLE
-- Simple health check table - restrict to authenticated read-only
-- ============================================================

-- Enable RLS
ALTER TABLE health_check ENABLE ROW LEVEL SECURITY;

-- Policy: Allow authenticated users to read (SELECT only)
CREATE POLICY "health_check_authenticated_select" ON health_check
  FOR SELECT TO authenticated
  USING (true);

-- No INSERT/UPDATE/DELETE policies - table is likely write-protected
-- If writes needed, use service_role only

-- ============================================================
-- 2. SUPERVISOR_LOGS TABLE  
-- Mission logs - allow read for authenticated, restrict writes
-- ============================================================

-- Enable RLS
ALTER TABLE supervisor_logs ENABLE ROW LEVEL SECURITY;

-- Policy: Allow authenticated users to read all logs
CREATE POLICY "supervisor_logs_authenticated_select" ON supervisor_logs
  FOR SELECT TO authenticated
  USING (true);

-- Policy: Allow authenticated to insert their own logs
-- (Using session_id or other identifying info if available)
-- If no user identifier, restrict to service_role

-- Alternative: Restrict all writes to service_role only
-- No INSERT/UPDATE/DELETE for regular authenticated users

-- ============================================================
-- 3. VERIFICATION
-- ============================================================

-- Check RLS status for both tables
SELECT 
    c.relname as table_name,
    c.relrowsecurity as rls_enabled,
    (SELECT COUNT(*) FROM pg_policies WHERE tablename = c.relname) as policy_count
FROM pg_class c
WHERE c.relname IN ('health_check', 'supervisor_logs');

-- List policies for both tables
SELECT 
    tablename,
    policyname,
    cmd,
    qual as filter_condition
FROM pg_policies
WHERE tablename IN ('health_check', 'supervisor_logs')
ORDER BY tablename, policyname;

-- ============================================================
-- ✅ FIX COMPLETE
-- ============================================================
-- Both tables now have:
-- - RLS enabled
-- - Read-only access for authenticated users
-- - No direct write access (use service_role for writes)
-- ============================================================
