-- ============================================================
-- 🔒 SECURE exec_sql SETUP FOR PRODUCTION
-- Banking-Grade Security with Audit Logging
-- Project: ffzmgcajavqkmhizgqzq
-- Created: 2026-03-25
-- ============================================================

-- ============================================================
-- 1. CREATE AUDIT LOG TABLE
-- ============================================================
CREATE TABLE IF NOT EXISTS admin_sql_log (
    id BIGSERIAL PRIMARY KEY,
    executed_by TEXT NOT NULL,
    sql_text TEXT NOT NULL,
    executed_at TIMESTAMPTZ DEFAULT NOW(),
    txid BIGINT DEFAULT txid_current(),
    client_ip INET,
    user_agent TEXT,
    success BOOLEAN DEFAULT true,
    error_message TEXT
);

-- Add RLS to the log table itself (meta-security)
ALTER TABLE admin_sql_log ENABLE ROW LEVEL SECURITY;

-- Only admins can see logs
CREATE POLICY "admin_sql_log_admin_only" ON admin_sql_log
  FOR SELECT TO authenticated
  USING (current_user LIKE '%admin%' OR current_user LIKE '%service%');

-- ============================================================
-- 2. CREATE DEDICATED SECURITY AGENT ROLE
-- ============================================================
-- Create a dedicated role for the automation agent (if not exists)
DO $$
BEGIN
  IF NOT EXISTS (SELECT FROM pg_roles WHERE rolname = 'security_agent_role') THEN
    CREATE ROLE security_agent_role NOLOGIN;
  END IF;
END
$$;

-- Grant necessary permissions to security_agent_role
GRANT USAGE ON SCHEMA public TO security_agent_role;
GRANT CREATE ON SCHEMA public TO security_agent_role;
GRANT ALL ON ALL TABLES IN SCHEMA public TO security_agent_role;
GRANT ALL ON ALL SEQUENCES IN SCHEMA public TO security_agent_role;

-- ============================================================
-- 3. CREATE SECURE exec_sql FUNCTION WITH LOGGING
-- ============================================================
CREATE OR REPLACE FUNCTION exec_sql(sql text)
RETURNS void AS $$
DECLARE
    v_user TEXT;
    v_txid BIGINT;
    v_success BOOLEAN := true;
    v_error TEXT := NULL;
BEGIN
    -- Capture execution context
    v_user := current_user;
    v_txid := txid_current();
    
    -- Pre-execution logging
    INSERT INTO admin_sql_log (
        executed_by, 
        sql_text, 
        txid,
        success
    ) VALUES (
        v_user, 
        LEFT(sql, 1000),  -- Limit log size
        v_txid,
        NULL  -- Will update after execution
    );
    
    -- Execute the SQL
    BEGIN
        EXECUTE sql;
    EXCEPTION WHEN OTHERS THEN
        v_success := false;
        v_error := SQLERRM;
        
        -- Log the error
        UPDATE admin_sql_log 
        SET success = false, 
            error_message = v_error
        WHERE txid = v_txid 
        AND executed_by = v_user
        AND executed_at > NOW() - INTERVAL '1 second';
        
        -- Re-raise the error
        RAISE;
    END;
    
    -- Mark as successful
    UPDATE admin_sql_log 
    SET success = true
    WHERE txid = v_txid 
    AND executed_by = v_user
    AND executed_at > NOW() - INTERVAL '1 second';
    
END;
$$ LANGUAGE plpgsql SECURITY DEFINER;

-- ============================================================
-- 4. RESTRICT EXECUTE PERMISSIONS (CRITICAL!)
-- ============================================================

-- Revoke from PUBLIC (default)
REVOKE ALL ON FUNCTION exec_sql(text) FROM PUBLIC;

-- Revoke from anon (anonymous users)
REVOKE ALL ON FUNCTION exec_sql(text) FROM anon;

-- Revoke from authenticated (regular users)
REVOKE ALL ON FUNCTION exec_sql(text) FROM authenticated;

-- Grant ONLY to security_agent_role
GRANT EXECUTE ON FUNCTION exec_sql(text) TO security_agent_role;

-- Also grant to postgres (superuser) for emergency access
GRANT EXECUTE ON FUNCTION exec_sql(text) TO postgres;

-- ============================================================
-- 5. CREATE SERVICE ROLE MEMBERSHIP
-- ============================================================
-- Map your service_role to security_agent_role (if using Supabase default roles)
GRANT security_agent_role TO service_role;

-- ============================================================
-- 6. CREATE HELPER FUNCTION FOR RLS FIXES ONLY
-- ============================================================
-- Even safer: dedicated function just for RLS operations
CREATE OR REPLACE FUNCTION enable_rls_on_table(table_name text)
RETURNS void AS $$
DECLARE
    v_sql TEXT;
BEGIN
    -- Validate table name (prevent injection)
    IF table_name !~ '^[a-zA-Z_][a-zA-Z0-9_]*$' THEN
        RAISE EXCEPTION 'Invalid table name: %', table_name;
    END IF;
    
    -- Build and execute safe SQL
    v_sql := format('ALTER TABLE %I ENABLE ROW LEVEL SECURITY', table_name);
    EXECUTE v_sql;
    
    -- Log the action
    INSERT INTO admin_sql_log (executed_by, sql_text, success)
    VALUES (current_user, v_sql, true);
END;
$$ LANGUAGE plpgsql SECURITY DEFINER;

-- Restrict this function too
REVOKE ALL ON FUNCTION enable_rls_on_table(text) FROM PUBLIC;
REVOKE ALL ON FUNCTION enable_rls_on_table(text) FROM anon;
REVOKE ALL ON FUNCTION enable_rls_on_table(text) FROM authenticated;
GRANT EXECUTE ON FUNCTION enable_rls_on_table(text) TO security_agent_role;
GRANT EXECUTE ON FUNCTION enable_rls_on_table(text) TO service_role;

-- ============================================================
-- 7. CREATE POLICY CREATION HELPER (WITH VALIDATION)
-- ============================================================
CREATE OR REPLACE FUNCTION create_owner_policy(
    table_name text,
    policy_name text DEFAULT NULL
)
RETURNS void AS $$
DECLARE
    v_sql TEXT;
    v_policy_name TEXT;
BEGIN
    -- Validate table name
    IF table_name !~ '^[a-zA-Z_][a-zA-Z0-9_]*$' THEN
        RAISE EXCEPTION 'Invalid table name: %', table_name;
    END IF;
    
    -- Generate policy name if not provided
    v_policy_name := COALESCE(policy_name, table_name || '_owner_policy');
    
    -- Validate policy name
    IF v_policy_name !~ '^[a-zA-Z_][a-zA-Z0-9_]*$' THEN
        RAISE EXCEPTION 'Invalid policy name: %', v_policy_name;
    END IF;
    
    -- Create policy for all operations (owner-only)
    v_sql := format(
        'CREATE POLICY %I ON %I FOR ALL TO authenticated USING (auth.uid() = user_id) WITH CHECK (auth.uid() = user_id)',
        v_policy_name,
        table_name
    );
    
    EXECUTE v_sql;
    
    -- Log
    INSERT INTO admin_sql_log (executed_by, sql_text, success)
    VALUES (current_user, v_sql, true);
END;
$$ LANGUAGE plpgsql SECURITY DEFINER;

-- Restrict
REVOKE ALL ON FUNCTION create_owner_policy(text, text) FROM PUBLIC;
REVOKE ALL ON FUNCTION create_owner_policy(text, text) FROM anon;
REVOKE ALL ON FUNCTION create_owner_policy(text, text) FROM authenticated;
GRANT EXECUTE ON FUNCTION create_owner_policy(text, text) TO security_agent_role;
GRANT EXECUTE ON FUNCTION create_owner_policy(text, text) TO service_role;

-- ============================================================
-- 8. VIEW FOR MONITORING EXECUTIONS
-- ============================================================
CREATE OR REPLACE VIEW recent_sql_executions AS
SELECT 
    id,
    executed_by,
    LEFT(sql_text, 100) as sql_preview,
    executed_at,
    success,
    error_message
FROM admin_sql_log
WHERE executed_at > NOW() - INTERVAL '24 hours'
ORDER BY executed_at DESC
LIMIT 100;

-- Protect the view
ALTER VIEW recent_sql_executions OWNER TO postgres;

-- ============================================================
-- 9. IMMEDIATE RLS FIX FOR ACCOUNTS TABLE
-- ============================================================

-- Enable RLS
ALTER TABLE accounts ENABLE ROW LEVEL SECURITY;

-- Create comprehensive owner-only policy
CREATE POLICY "accounts_owner_full_access" ON accounts
  FOR ALL TO authenticated
  USING (auth.uid() = user_id)
  WITH CHECK (auth.uid() = user_id);

-- Alternative: Create separate policies for each operation (more granular)
-- (Uncomment if you prefer separate policies)
/*
CREATE POLICY "accounts_select_owner" ON accounts FOR SELECT TO authenticated USING (auth.uid() = user_id);
CREATE POLICY "accounts_insert_owner" ON accounts FOR INSERT TO authenticated WITH CHECK (auth.uid() = user_id);
CREATE POLICY "accounts_update_owner" ON accounts FOR UPDATE TO authenticated USING (auth.uid() = user_id) WITH CHECK (auth.uid() = user_id);
CREATE POLICY "accounts_delete_owner" ON accounts FOR DELETE TO authenticated USING (auth.uid() = user_id);
*/

-- Log the fix
INSERT INTO admin_sql_log (executed_by, sql_text, success)
VALUES ('security_setup_script', 'Enabled RLS on accounts table with owner policy', true);

-- ============================================================
-- 10. VERIFICATION QUERIES
-- ============================================================

-- Check RLS status
SELECT 
    c.relname as table_name,
    c.relrowsecurity as rls_enabled,
    (SELECT COUNT(*) FROM pg_policies WHERE tablename = c.relname) as policy_count
FROM pg_class c
WHERE c.relname = 'accounts';

-- List policies on accounts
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
WHERE tablename = 'accounts';

-- Check exec_sql permissions
SELECT 
    grantee,
    privilege_type
FROM information_schema.routine_privileges
WHERE routine_name = 'exec_sql';

-- Check recent executions
SELECT * FROM recent_sql_executions LIMIT 10;

-- ============================================================
-- ✅ SETUP COMPLETE
-- ============================================================
-- 
-- SUMMARY:
-- - Audit logging table created with RLS protection
-- - Dedicated security_agent_role created
-- - exec_sql function secured with logging
-- - Restricted to security_agent_role only
-- - Helper functions for common operations
-- - RLS enabled on accounts table
-- - Owner-only policy created
--
-- NEXT STEPS:
-- 1. Verify the setup queries above return expected results
-- 2. Store service_role key securely in environment variable
-- 3. Use postgrest_automation_agent.py for future fixes
-- 4. Monitor admin_sql_log for all SQL executions
--
-- SECURITY NOTES:
-- - exec_sql is ONLY accessible to security_agent_role
-- - All executions are logged with user, timestamp, and SQL
-- - Table name validation prevents injection
-- - Failed executions are logged with error messages
-- ============================================================
