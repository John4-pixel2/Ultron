-- ============================================================
-- 🚨 IMMEDIATE RLS FIX - Execute NOW (2 minutes)
-- Critical: accounts table is publicly accessible
-- ============================================================

-- 1. ENABLE RLS ON ACCOUNTS TABLE (CRITICAL!)
ALTER TABLE accounts ENABLE ROW LEVEL SECURITY;

-- 2. CREATE OWNER-ONLY POLICY
-- Users can only see/modify their own records
CREATE POLICY "accounts_owner_policy" ON accounts
  FOR ALL TO authenticated
  USING (auth.uid() = user_id)
  WITH CHECK (auth.uid() = user_id);

-- 3. VERIFY FIX (Run this to confirm)
SELECT 
    c.relname as table_name,
    c.relrowsecurity as rls_enabled,
    (SELECT COUNT(*) FROM pg_policies WHERE tablename = 'accounts') as policy_count
FROM pg_class c
WHERE c.relname = 'accounts';

-- Expected result:
-- table_name: accounts
-- rls_enabled: true ✅
-- policy_count: 1 ✅
