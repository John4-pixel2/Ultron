-- ============================================================
-- 🔍 RLS SECURITY AUDIT - All Tables
-- Check RLS status for all tables in public schema
-- ============================================================

-- 1. List ALL tables and their RLS status
SELECT 
    c.relname as table_name,
    c.relrowsecurity as rls_enabled,
    (SELECT COUNT(*) FROM pg_policies WHERE tablename = c.relname) as policy_count,
    pg_size_pretty(pg_total_relation_size(c.oid)) as table_size,
    pg_get_userbyid(c.relowner) as owner,
    CASE 
        WHEN c.relrowsecurity THEN '✅ SECURE'
        ELSE '❌ VULNERABLE'
    END as security_status
FROM pg_class c
JOIN pg_namespace n ON n.oid = c.relnamespace
WHERE n.nspname = 'public'
AND c.relkind = 'r'  -- regular tables only
ORDER BY c.relrowsecurity ASC, c.relname;

-- 2. Tables WITHOUT RLS (CRITICAL!)
SELECT 
    c.relname as table_name,
    '❌ NO RLS - PUBLICLY ACCESSIBLE!' as warning
FROM pg_class c
JOIN pg_namespace n ON n.oid = c.relnamespace
WHERE n.nspname = 'public'
AND c.relkind = 'r'
AND NOT c.relrowsecurity
ORDER BY c.relname;

-- 3. Tables WITH RLS but NO policies (WARNING!)
SELECT 
    c.relname as table_name,
    c.relrowsecurity as rls_enabled,
    0 as policy_count,
    '⚠️ RLS enabled but NO policies - table may be inaccessible!' as warning
FROM pg_class c
JOIN pg_namespace n ON n.oid = c.relnamespace
LEFT JOIN (
    SELECT tablename, COUNT(*) as cnt 
    FROM pg_policies 
    GROUP BY tablename
) p ON p.tablename = c.relname
WHERE n.nspname = 'public'
AND c.relkind = 'r'
AND c.relrowsecurity
AND (p.cnt IS NULL OR p.cnt = 0)
ORDER BY c.relname;

-- 4. Summary Statistics
SELECT 
    'Total Tables' as metric,
    COUNT(*)::text as value
FROM pg_class c
JOIN pg_namespace n ON n.oid = c.relnamespace
WHERE n.nspname = 'public' AND c.relkind = 'r'
UNION ALL
SELECT 
    'With RLS' as metric,
    COUNT(*)::text
FROM pg_class c
JOIN pg_namespace n ON n.oid = c.relnamespace
WHERE n.nspname = 'public' AND c.relkind = 'r' AND c.relrowsecurity
UNION ALL
SELECT 
    'Without RLS (VULNERABLE)' as metric,
    COUNT(*)::text
FROM pg_class c
JOIN pg_namespace n ON n.oid = c.relnamespace
WHERE n.nspname = 'public' AND c.relkind = 'r' AND NOT c.relrowsecurity
UNION ALL
SELECT 
    'Total Policies' as metric,
    COUNT(*)::text
FROM pg_policies;

-- 5. All policies overview
SELECT 
    tablename,
    policyname,
    permissive,
    roles::text as applies_to,
    cmd as operation
FROM pg_policies
ORDER BY tablename, policyname;

-- ============================================================
-- 📋 RECOMMENDED ACTIONS
-- ============================================================
-- For each table WITHOUT RLS:
-- 1. ALTER TABLE <table_name> ENABLE ROW LEVEL SECURITY;
-- 2. CREATE POLICY "<table_name>_owner_policy" ON <table_name>
--      FOR ALL TO authenticated USING (auth.uid()::text = owner);
-- 3. Verify: SELECT * FROM pg_policies WHERE tablename = '<table_name>';
-- ============================================================
