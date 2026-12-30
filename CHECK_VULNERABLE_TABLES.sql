-- ============================================================
-- 🔍 CHECK COLUMNS FOR VULNERABLE TABLES
-- ============================================================

-- Check columns for health_check
SELECT column_name, data_type 
FROM information_schema.columns 
WHERE table_name = 'health_check';

-- Check columns for supervisor_logs
SELECT column_name, data_type 
FROM information_schema.columns 
WHERE table_name = 'supervisor_logs';

-- Alternative: Check ALL tables for owner-like columns
SELECT 
    table_name,
    column_name,
    data_type
FROM information_schema.columns
WHERE table_name IN ('health_check', 'supervisor_logs')
AND column_name IN ('owner', 'owner_id', 'user_id', 'created_by', 'id')
ORDER BY table_name, column_name;
