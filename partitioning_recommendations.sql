-- =====================================================
-- PARTITIONING RECOMMENDATIONS
-- Zeitbasierte Partitionierung für große Tabellen
-- =====================================================

-- HINWEIS: Partitionierung erfordert Tabellen-Rewrite!
-- Nur in Wartungsfenster mit Backup ausführen!

-- =====================================================
-- C - PARTITIONIERUNGSEMPFEHLUNGEN & OPTIONALES SETUP
-- =====================================================

-- 1. Analytics Events Partitionierung (höchste Priorität)
-- Monatliche Partitionen für analytics_events (10M+ Zeilen)

-- Schritt 1: Tabelle als Partitioned Table neu erstellen
-- ACHTUNG: Dies erfordert Daten-Migration!
/*
CREATE TABLE public.analytics_events_partitioned (
    LIKE public.analytics_events INCLUDING ALL
) PARTITION BY RANGE (created_at);

-- Partitionen für die nächsten 12 Monate erstellen
CREATE TABLE public.analytics_events_y2024m01 PARTITION OF public.analytics_events_partitioned
FOR VALUES FROM ('2024-01-01') TO ('2024-02-01');

CREATE TABLE public.analytics_events_y2024m02 PARTITION OF public.analytics_events_partitioned
FOR VALUES FROM ('2024-02-01') TO ('2024-03-01');

CREATE TABLE public.analytics_events_y2024m03 PARTITION OF public.analytics_events_partitioned
FOR VALUES FROM ('2024-03-01') TO ('2024-04-01');

CREATE TABLE public.analytics_events_y2024m04 PARTITION OF public.analytics_events_partitioned
FOR VALUES FROM ('2024-04-01') TO ('2024-05-01');

CREATE TABLE public.analytics_events_y2024m05 PARTITION OF public.analytics_events_partitioned
FOR VALUES FROM ('2024-05-01') TO ('2024-06-01');

CREATE TABLE public.analytics_events_y2024m06 PARTITION OF public.analytics_events_partitioned
FOR VALUES FROM ('2024-06-01') TO ('2024-07-01');

-- ... weitere Monate nach Bedarf

-- Indexe für partitionierte Tabelle
CREATE INDEX idx_analytics_events_partitioned_user_created
ON public.analytics_events_partitioned (user_id, created_at DESC);

CREATE INDEX idx_analytics_events_partitioned_event_created
ON public.analytics_events_partitioned (event_type, created_at DESC);
*/

-- 2. Agent Activities Partitionierung (mittlere Priorität)
-- Monatliche Partitionen für agent_activities (1M+ Zeilen)
/*
CREATE TABLE public.agent_activities_partitioned (
    LIKE public.agent_activities INCLUDING ALL
) PARTITION BY RANGE (created_at);

-- Partitionen erstellen
CREATE TABLE public.agent_activities_y2024m01 PARTITION OF public.agent_activities_partitioned
FOR VALUES FROM ('2024-01-01') TO ('2024-02-01');

CREATE TABLE public.agent_activities_y2024m02 PARTITION OF public.agent_activities_partitioned
FOR VALUES FROM ('2024-02-01') TO ('2024-03-01');

CREATE TABLE public.agent_activities_y2024m03 PARTITION OF public.agent_activities_partitioned
FOR VALUES FROM ('2024-03-01') TO ('2024-04-01');

-- Indexe für partitionierte Tabelle
CREATE INDEX idx_agent_activities_partitioned_user_created
ON public.agent_activities_partitioned (user_id, created_at DESC);

CREATE INDEX idx_agent_activities_partitioned_type_created
ON public.agent_activities_partitioned (agent_type, created_at DESC);
*/

-- 3. Alternative: Declarative Partitioning mit automatischer Partition-Erstellung
-- Automatische Partition-Erstellung für neue Monate
CREATE OR REPLACE FUNCTION create_monthly_partition(
    p_table_name text,
    p_start_date date
)
RETURNS void
LANGUAGE plpgsql
AS $$
DECLARE
    v_partition_name text;
    v_end_date date;
    v_sql text;
BEGIN
    v_partition_name := p_table_name || '_y' || EXTRACT(YEAR FROM p_start_date) || 'm' || LPAD(EXTRACT(MONTH FROM p_start_date)::text, 2, '0');
    v_end_date := p_start_date + INTERVAL '1 month';

    v_sql := format('CREATE TABLE IF NOT EXISTS public.%I PARTITION OF public.%I FOR VALUES FROM (%L) TO (%L);',
                   v_partition_name, p_table_name, p_start_date, v_end_date);

    EXECUTE v_sql;

    -- Log der Partition-Erstellung
    INSERT INTO public.supervisor_logs (mission_id, status, message, details)
    VALUES (
        'partition_management',
        'completed',
        'Created partition: ' || v_partition_name,
        jsonb_build_object(
            'table', p_table_name,
            'partition', v_partition_name,
            'start_date', p_start_date,
            'end_date', v_end_date
        )
    );
END;
$$;

-- 4. Automatische Partition-Verwaltungsfunktion
CREATE OR REPLACE FUNCTION manage_partitions()
RETURNS TABLE(
    action text,
    table_name text,
    partition_name text,
    status text
)
LANGUAGE plpgsql
AS $$
DECLARE
    v_current_month date;
    v_next_month date;
    v_partition_name text;
    v_tables text[] := ARRAY['analytics_events', 'agent_activities'];
    v_table text;
BEGIN
    v_current_month := DATE_TRUNC('month', CURRENT_DATE);
    v_next_month := v_current_month + INTERVAL '1 month';

    -- Für jede große Tabelle prüfen und Partitionen erstellen
    FOREACH v_table IN ARRAY v_tables
    LOOP
        -- Aktuelle Monat erstellen falls nicht vorhanden
        v_partition_name := v_table || '_y' || EXTRACT(YEAR FROM v_current_month) || 'm' || LPAD(EXTRACT(MONTH FROM v_current_month)::text, 2, '0');

        BEGIN
            PERFORM create_monthly_partition(v_table, v_current_month);
            RETURN QUERY SELECT 'CREATE', v_table, v_partition_name, 'SUCCESS'::text;
        EXCEPTION WHEN duplicate_table THEN
            RETURN QUERY SELECT 'EXISTS', v_table, v_partition_name, 'ALREADY_EXISTS'::text;
        END;

        -- Nächsten Monat vorab erstellen
        v_partition_name := v_table || '_y' || EXTRACT(YEAR FROM v_next_month) || 'm' || LPAD(EXTRACT(MONTH FROM v_next_month)::text, 2, '0');

        BEGIN
            PERFORM create_monthly_partition(v_table, v_next_month);
            RETURN QUERY SELECT 'CREATE', v_table, v_partition_name, 'SUCCESS'::text;
        EXCEPTION WHEN duplicate_table THEN
            RETURN QUERY SELECT 'EXISTS', v_table, v_partition_name, 'ALREADY_EXISTS'::text;
        END;
    END LOOP;
END;
$$;

-- 5. Alte Partitionen aufräumen (nach 6 Monaten)
CREATE OR REPLACE FUNCTION cleanup_old_partitions(
    p_retention_months integer DEFAULT 6
)
RETURNS TABLE(
    action text,
    table_name text,
    partition_name text,
    status text
)
LANGUAGE plpgsql
AS $$
DECLARE
    v_cutoff_date date;
    v_partition_name text;
    v_tables text[] := ARRAY['analytics_events', 'agent_activities'];
    v_table text;
    v_sql text;
BEGIN
    v_cutoff_date := CURRENT_DATE - (p_retention_months || ' months')::INTERVAL;

    FOREACH v_table IN ARRAY v_tables
    LOOP
        -- Alte Partitionen identifizieren
        FOR v_partition_name IN
            SELECT tablename
            FROM pg_tables
            WHERE schemaname = 'public'
                AND tablename LIKE v_table || '_y%'
                AND tablename < v_table || '_y' || EXTRACT(YEAR FROM v_cutoff_date) || 'm' || LPAD(EXTRACT(MONTH FROM v_cutoff_date)::text, 2, '0')
        LOOP
            BEGIN
                v_sql := 'DROP TABLE IF EXISTS public.' || quote_ident(v_partition_name) || ' CASCADE;';
                EXECUTE v_sql;

                RETURN QUERY SELECT 'DROP', v_table, v_partition_name, 'SUCCESS'::text;

                -- Log des Löschvorgangs
                INSERT INTO public.supervisor_logs (mission_id, status, message, details)
                VALUES (
                    'partition_cleanup',
                    'completed',
                    'Dropped old partition: ' || v_partition_name,
                    jsonb_build_object(
                        'table', v_table,
                        'partition', v_partition_name,
                        'cutoff_date', v_cutoff_date,
                        'retention_months', p_retention_months
                    )
                );

            EXCEPTION WHEN OTHERS THEN
                RETURN QUERY SELECT 'ERROR', v_table, v_partition_name, SQLERRM::text;
            END;
        END LOOP;
    END LOOP;
END;
$$;

-- 6. Partitionierungs-Status-View
CREATE OR REPLACE VIEW partitioning_status AS
SELECT
    schemaname,
    tablename,
    CASE
        WHEN relkind = 'p' THEN 'PARTITIONED'
        WHEN relkind = 'r' THEN 'REGULAR'
        ELSE 'OTHER'
    END as table_type,
    pg_size_pretty(pg_total_relation_size(schemaname::text, tablename::text)) AS size,
    n_live_tup as row_count
FROM pg_stat_user_tables t
JOIN pg_class c ON c.relname = t.tablename
WHERE t.schemaname = 'public'
    AND t.tablename IN ('analytics_events', 'agent_activities', 'accounts')
ORDER BY n_live_tup DESC;

-- 7. Partition-Management-Cron (Beispiel)
-- Dies kann als Scheduled Function oder externer Cron-Job ausgeführt werden
CREATE OR REPLACE FUNCTION monthly_partition_maintenance()
RETURNS void
LANGUAGE plpgsql
AS $$
BEGIN
    -- Neue Partitionen erstellen
    PERFORM * FROM manage_partitions();

    -- Alte Partitionen aufräumen (6 Monate Aufbewahrung)
    PERFORM * FROM cleanup_old_partitions(6);

    -- Log der Wartung
    INSERT INTO public.supervisor_logs (mission_id, status, message, details)
    VALUES (
        'partition_maintenance',
        'completed',
        'Monthly partition maintenance completed',
        jsonb_build_object('timestamp', now())
    );
END;
$$;

-- 8. Grant Berechtigungen
GRANT EXECUTE ON FUNCTION create_monthly_partition(text, date) TO authenticated;
GRANT EXECUTE ON FUNCTION manage_partitions() TO authenticated;
GRANT EXECUTE ON FUNCTION cleanup_old_partitions(integer) TO authenticated;
GRANT EXECUTE ON FUNCTION monthly_partition_maintenance() TO authenticated;
GRANT SELECT ON partitioning_status TO authenticated;

-- =====================================================
-- NUTZUNGSBEISPIELE
-- =====================================================

-- 1. Aktuellen Partitionierungs-Status prüfen
-- SELECT * FROM partitioning_status;

-- 2. Manuell neue Partitionen erstellen
-- SELECT * FROM manage_partitions();

-- 3. Alte Partitionen aufräumen
-- SELECT * FROM cleanup_old_partitions(3); -- 3 Monate Aufbewahrung

-- 4. Monatliche Wartung ausführen
-- SELECT monthly_partition_maintenance();

-- =====================================================
-- WICHTIGE HINWEISE
-- =====================================================

-- 1. BACKUP: Vor der Partitionierung unbedingt Backup erstellen!
-- 2. WARTUNGSFENSTER: Partitionierung erfordert Tabellen-Lock
-- 3. DATEN-MIGRATION: Bestehende Daten müssen migriert werden
-- 4. APPLICATION-COMPATIBILITÄT: Queries müssen angepasst werden
-- 5. INDEXE: Partition-spezifische Indexe erforderlich
-- 6. FOREIGN KEYS: Einschränkungen bei partitionierten Tabellen
-- 7. PERFORMANCE: Partitionierung hilft bei Zeitreihen-Queries

-- =====================================================
-- MIGRATIONS-PLAN
-- =====================================================

-- Phase 1: Vorbereitung (1 Tag)
-- 1. Backup erstellen
-- 2. Wartungsfenster planen
-- 3. Application-Tests mit partitionierten Tabellen

-- Phase 2: Migration (1-2 Stunden)
-- 1. Neue partitionierte Tabellen erstellen
-- 2. Daten migrieren (INSERT INTO ... SELECT FROM)
-- 3. Indexe erstellen
-- 4. RLS-Policies übertragen

-- Phase 3: Umschaltung (30 Minuten)
-- 1. Application stoppen
-- 2. Tabellen umbenennen (alt -> _old, neu -> produktiv)
-- 3. Application starten
-- 4. Tests durchführen

-- Phase 4: Aufräumen (1 Tag)
-- 1. Alte Tabellen nach erfolgreichen Tests löschen
-- 2. Monitoring einrichten
-- 3. Automatische Wartung konfigurieren
