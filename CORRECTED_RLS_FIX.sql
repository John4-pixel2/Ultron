-- ============================================================
-- 🚨 CORRECTED RLS FIX FOR ACCOUNTS TABLE
-- Using 'owner' column (text) with auth.uid() cast to text
-- ============================================================

-- 1. ENABLE RLS ON ACCOUNTS TABLE
ALTER TABLE accounts ENABLE ROW LEVEL SECURITY;

-- 2. CREATE OWNER POLICY
-- auth.uid() returns uuid, owner is text → cast to text for comparison
CREATE POLICY "accounts_owner_policy" ON accounts
  FOR ALL TO authenticated
  USING (auth.uid()::text = owner)
  WITH CHECK (auth.uid()::text = owner);

-- 3. VERIFY THE FIX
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

-- 4. LIST THE POLICY (optional verification)
SELECT 
    tablename,
    policyname,
    roles::text,
    cmd,
    qual as using_expression
FROM pg_policies
WHERE tablename = 'accounts';
