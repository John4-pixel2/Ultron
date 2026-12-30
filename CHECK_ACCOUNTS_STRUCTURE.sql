-- ============================================================
-- 🔍 CHECK ACCOUNTS TABLE STRUCTURE
-- Find the correct column for RLS policy
-- ============================================================

-- 1. List all columns in accounts table
SELECT 
    column_name,
    data_type,
    is_nullable,
    column_default
FROM information_schema.columns
WHERE table_name = 'accounts'
ORDER BY ordinal_position;

-- 2. Check if there's an 'owner' or 'owner_id' column
SELECT 
    column_name,
    data_type
FROM information_schema.columns
WHERE table_name = 'accounts' 
AND column_name IN ('owner', 'owner_id', 'user_id', 'customer_number', 'id');

-- 3. Sample data to understand the structure
SELECT * FROM accounts LIMIT 3;
