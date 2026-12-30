-- ============================================================
-- 🔍 EINFACHE VERIFIKATION (ohne komplexe JOINs)
-- ============================================================

-- 1. Prüfe RLS Status (einfach)
SELECT relname, relrowsecurity 
FROM pg_class 
WHERE relname = 'accounts';

-- 2. Liste alle Policies auf accounts (einfach)
SELECT tablename, policyname, permissive, cmd 
FROM pg_policies 
WHERE tablename = 'accounts';

-- 3. Zeige Spalten-Typ von owner
SELECT column_name, data_type 
FROM information_schema.columns 
WHERE table_name = 'accounts' AND column_name = 'owner';
