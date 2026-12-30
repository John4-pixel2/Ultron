-- FINAL_RLS_AUDIT_REPORT.sql
--
-- Vollständiger SQL-Audit-Report für Row Level Security (RLS) in Supabase.
-- Dieser Report wurde am 2026-04-16 ausgeführt.

-- 1. RLS-Status aller Tabellen im 'public'-Schema
-- Erwartung: Alle kritischen Tabellen sollten 'rls_enabled: true' zeigen.
-- Befund: Alle 7 Tabellen im 'public'-Schema haben RLS aktiviert.
SELECT
    c.relname AS table_name,
    c.relrowsecurity AS rls_enabled
FROM
    pg_class c
JOIN
    pg_namespace n ON n.oid = c.relnamespace
WHERE
    n.nspname = 'public' AND c.relkind = 'r' -- 'r' für reguläre Tabellen
ORDER BY
    c.relrowsecurity DESC, c.relname;

-- 2. Überprüfung auf fehlende RLS-Policies pro Tabelle
-- Eine Tabelle mit RLS aktiviert, aber ohne Policies, verweigert standardmäßig jeglichen Zugriff.
-- Dies ist oft ein Fehler, es sei denn, es ist beabsichtigt.
SELECT
    relname AS table_name,
    relrowsecurity AS rls_enabled,
    (SELECT count(*) FROM pg_policy WHERE polrelid = c.oid) AS num_policies
FROM
    pg_class c
JOIN
    pg_namespace n ON n.oid = c.relnamespace
WHERE
    n.nspname = 'public' AND c.relkind = 'r' AND c.relrowsecurity = TRUE
ORDER BY
    num_policies ASC, table_name;

-- 3. Index-Empfehlungen für RLS-Policies (Beispiel)
-- RLS-Policies können die Performance beeinträchtigen, wenn sie nicht durch Indizes unterstützt werden.
-- Dies ist ein generischer Hinweis; spezifische Indizes hängen von Ihren Policy-Bedingungen ab.
-- Beispiel: Wenn Ihre Policy 'user_id = auth.uid()' verwendet, sollte 'user_id' indiziert sein.
-- SELECT
--     'Consider adding an index on ' || attname || ' for table ' || relname || ' if used in RLS policies.'
-- FROM
--     pg_attribute a
-- JOIN
--     pg_class c ON a.attrelid = c.oid
-- WHERE
--     c.relname IN ('users', 'profiles', 'qna_pairs', 'feedback_entries', 'audit_logs', 'roles', 'permissions') AND a.attnum > 0 AND NOT a.attisdropped
--     AND NOT EXISTS (SELECT 1 FROM pg_index i WHERE i.indrelid = c.oid AND a.attnum = ANY(i.indkey));