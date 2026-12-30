-- ============================================================
-- 🔍 RPC SECURITY AUDIT QUERIES
-- Run these to verify the secure setup is correct
-- ============================================================

-- 1. Check if exec_sql function exists and its security settings
SELECT 
    p.proname as function_name,
    p.prosecdef as is_security_definer,
    pg_get_userbyid(p.proowner) as owner,
    pg_get_function_identity_arguments(p.oid) as arguments,
    CASE 
        WHEN p.prosecdef THEN 'SECURITY DEFINER ✅'
        ELSE 'SECURITY INVOKER ⚠️'
    END as security_type
FROM pg_proc p
WHERE p.proname = 'exec_sql';

-- 2. Check GRANTs on exec_sql function
SELECT 
    grantee,
    privilege_type,
    is_grantable
FROM information_schema.routine_privileges
WHERE routine_name = 'exec_sql'
ORDER BY grantee;

-- 3. Check if security_agent_role exists and has correct grants
SELECT 
    r.rolname as role_name,
    r.rolsuper as is_superuser,
    r.rolcreatedb as can_create_db,
    r.rolcreaterole as can_create_role,
    ARRAY_AGG(p.proname) as granted_functions
FROM pg_roles r
LEFT JOIN aclexplode(
    (SELECT proacl FROM pg_proc WHERE proname = 'exec_sql')
) a ON a.grantee = r.oid
LEFT JOIN pg_proc p ON p.oid = a.relid
WHERE r.rolname IN ('security_agent_role', 'service_role', 'anon', 'authenticated', 'postgres')
GROUP BY r.rolname, r.rolsuper, r.rolcreatedb, r.rolcreaterole;

-- 4. Check admin_sql_log table structure and RLS
SELECT 
    c.relname as table_name,
    c.relrowsecurity as rls_enabled,
    pg_get_userbyid(c.relowner) as owner
FROM pg_class c
WHERE c.relname = 'admin_sql_log';

-- 5. Check RLS policies on admin_sql_log
SELECT 
    schemaname,
    tablename,
    policyname,
    permissive,
    roles::text,
    cmd,
    qual,
    with_check
FROM pg_policies
WHERE tablename = 'admin_sql_log';

-- 6. Verify the helper functions exist
SELECT 
    p.proname as function_name,
    pg_get_userbyid(p.proowner) as owner,
    p.prosecdef as is_security_definer,
    pg_get_function_identity_arguments(p.oid) as arguments
FROM pg_proc p
WHERE p.proname IN ('enable_rls_on_table', 'create_owner_policy', 'exec_sql')
ORDER BY p.proname;

-- 7. Check recent audit log entries (if any)
SELECT 
    id,
    executed_by,
    LEFT(sql_text, 100) as sql_preview,
    executed_at,
    success,
    error_message
FROM admin_sql_log
ORDER BY executed_at DESC
LIMIT 10;

-- 8. Test: Check if exec_sql is restricted properly
-- This should show only security_agent_role and postgres have EXECUTE
SELECT 
    'EXECUTE permission check' as check_type,
    CASE 
        WHEN EXISTS (
            SELECT 1 FROM information_schema.routine_privileges
            WHERE routine_name = 'exec_sql' 
            AND grantee IN ('anon', 'authenticated')
        ) THEN '⚠️ DANGER: anon/authenticated have EXECUTE!'
        ELSE '✅ GOOD: anon/authenticated do NOT have EXECUTE'
    END as status;

-- 9. Check accounts table RLS status (THE CRITICAL ONE)
SELECT 
    c.relname as table_name,
    c.relrowsecurity as rls_enabled,
    (SELECT COUNT(*) FROM pg_policies WHERE tablename = c.relname) as policy_count,
    CASE 
        WHEN c.relrowsecurity THEN '✅ RLS ENABLED'
        ELSE '❌ RLS DISABLED - SECURITY RISK!'
    END as security_status
FROM pg_class c
WHERE c.relname = 'accounts';

-- 10. List all policies on accounts table
SELECT 
    schemaname,
    tablename,
    policyname,
    permissive,
    roles::text,
    cmd,
    qual,
    with_check
FROM pg_policies
WHERE tablename = 'accounts';
