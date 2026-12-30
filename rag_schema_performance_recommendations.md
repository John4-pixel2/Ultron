# Performance Optimierungs-Empfehlungen

==================================================

## ⚡ Index-Optimierungen

### 📊 code_embeddings
- **Kritische Indexe prüfen**: user_id, created_at, status
- **Vektor-Index**: IVFFlat mit lists=100 für optimale Performance
- **RLS-Spalten**: Index auf tenant_id/user_id für RLS-Performance
- **Chunk-Hash Index**: UNIQUE Constraint verhindert Duplikate

### 📊 rag_search_history
- **User-Id Index**: Schnelle User-Historie Abfragen
- **Created_at Index**: Zeit-basierte Analytics optimieren
- **Query Index**: Volltext-Suche optimieren

### 📊 file_processing_queue
- **Status Index**: Queue-Status schnell filtern
- **Priority Index**: Prioritäts-basierte Verarbeitung
- **Composite Index**: (priority, created_at) für optimale Queue-Verarbeitung

## 🔄 Partitionierungs-Empfehlungen

### 📅 Zeit-basierte Partitionierung

#### rag_search_history
```sql
-- Monatliche Partitionierung für bessere Performance
CREATE TABLE rag_search_history_y2024m01 PARTITION OF rag_search_history
FOR VALUES FROM ('2024-01-01') TO ('2024-02-01');
```

#### audit_log
```sql
-- Wöchentliche Partitionierung für Audit-Logs
CREATE TABLE audit_log_y2024w01 PARTITION OF audit_log
FOR VALUES FROM ('2024-01-01') TO ('2024-01-08');
```

### 📂 Datei-basierte Partitionierung

#### code_embeddings
```sql
-- Hash-basierte Partitionierung für große Repos
CREATE TABLE code_embeddings_hash_0 PARTITION OF code_embeddings
FOR VALUES WITH (MODULUS 8);
```

## 🎯 Query-Optimierungen

### Vektor-Suche Optimierung
```sql
-- Optimierte Vektor-Suche mit Index-Hinweis
EXPLAIN (ANALYZE, BUFFERS)
SELECT *,
       1 - (embedding <=> query_embedding) as similarity
FROM code_embeddings
WHERE embedding IS NOT NULL
  AND 1 - (embedding <=> query_embedding) > 0.7
ORDER BY embedding <=> query_embedding
LIMIT 10;
```

### RLS-Optimierte Queries
```sql
-- Tenant-aware Query mit Index-Nutzung
SELECT * FROM code_embeddings
WHERE metadata->>'tenant_id' = current_setting('request.jwt.claims', 'tenant_id')
  AND file_path ILIKE '%search_term%';
```

### Hybrid-Suche Optimierung
```sql
-- Kombinierte Suche mit optimaler Score-Gewichtung
WITH semantic_search AS (
  SELECT *, 1 - (embedding <=> query_embedding) as semantic_score
  FROM code_embeddings
  WHERE 1 - (embedding <=> query_embedding) > 0.6
),
keyword_search AS (
  SELECT *, similarity_score(LOWER(chunk_text), LOWER(search_term)) as keyword_score
  FROM code_embeddings
  WHERE chunk_text ILIKE '%' || search_term || '%'
)
SELECT s.*, k.keyword_score,
       (s.semantic_score * 0.7 + k.keyword_score * 0.3) as combined_score
FROM semantic_search s
JOIN keyword_search k ON s.id = k.id
ORDER BY combined_score DESC
LIMIT 20;
```

## 🔧 Konfigurations-Empfehlungen

### PostgreSQL Konfiguration
```sql
-- Arbeitsspeicher für Vektor-Operationen
SET work_mem = '256MB';
SET maintenance_work_mem = '512MB';

-- Vektor-Index Konfiguration
SET ivfflat.probes = 10;

-- Query-Plan Caching
SET plan_cache_mode = 'force_generic_plan';
```

### Supabase Konfiguration
```yaml
# Connection Pooling
pool_size: 20
max_overflow: 10
pool_timeout: 30

# Query Timeouts
statement_timeout: 30s
query_timeout: 25s

# RLS Performance
row_security = on
force_row_level_security = on
```

## 📊 Monitoring-Metriken

### Kritische Performance-KPIs
1. **Vector Search Latency**: < 500ms (95th percentile)
2. **Queue Processing Time**: < 30s Durchschnitt
3. **RLS Overhead**: < 10% Query-Time
4. **Index Hit Rate**: > 95% für alle Queries
5. **Connection Pool Usage**: < 80% Auslastung

### Dashboard-Queries
```sql
-- Performance Dashboard
SELECT
    schemaname,
    tablename,
    attname as index_name,
    n_tup_ins as inserts,
    n_tup_upd as updates,
    n_tup_del as deletes,
    n_live_tup as current_rows,
    last_vacuum,
    last_analyze
FROM pg_stat_user_tables
WHERE schemaname = 'public'
ORDER BY n_live_tup DESC;

-- Index-Nutzung analysieren
SELECT
    schemaname,
    tablename,
    indexname,
    idx_tup_read,
    idx_tup_fetch,
    idx_scan
FROM pg_stat_user_indexes
WHERE schemaname = 'public'
ORDER BY idx_scan DESC;
```

## 🚨 Warnungen und Grenzwerte

### Performance-Warnungen
- **Queue Size > 1000**: Worker-Skalierung erforderlich
- **Vector Search > 1s**: Index-Optimierung nötig
- **RLS Overhead > 20%**: Policy-Überarbeitung
- **Connection Pool > 90%**: Pool-Erweiterung nötig

### Kapazitäts-Grenzen
- **Max Embeddings**: 10M bei 1536-dimensionalen Vektoren
- **Max Queue Items**: 100K vor Dead-Letter
- **Max Concurrent Users**: 1000 bei RLS-Overhead
- **Max Search Rate**: 1000 QPS bei Optimierung

## 🔄 Wartungs-Empfehlungen

### Tägliche Wartung
```sql
-- Statistiken aktualisieren
ANALYZE code_embeddings;
ANALYZE rag_search_history;

-- Vakuum für große Tabellen
VACUUM ANALYZE code_embeddings;
VACUUM ANALYZE rag_search_history;
```

### Wöchentliche Wartung
```sql
-- Indexe rebuild bei Fragmentierung > 10%
REINDEX INDEX CONCURRENTLY idx_code_embeddings_embedding;

-- Partitionen aufräumen
DROP TABLE IF EXISTS rag_search_history_y2024m01;
```

### Monatliche Wartung
```sql
-- Alte Partitionen löschen
DROP TABLE IF EXISTS rag_search_history_y2023m12;

-- Performance-Report generieren
SELECT * FROM pg_stat_statements
WHERE query LIKE '%code_embeddings%'
ORDER BY total_exec_time DESC
LIMIT 20;
```

## 🎯 Implementierungs-Pfad

### Phase 1: Sofort (Heute)
- [ ] Kritische Indexe erstellen/prüfen
- [ ] RLS Performance testen
- [ ] Monitoring-Metriken einrichten
- [ ] Connection Pool konfigurieren

### Phase 2: Kurzfristig (1 Woche)
- [ ] Partitionierung implementieren
- [ ] Query-Optimierungen durchführen
- [ ] Performance-Dashboard erstellen
- [ ] Warnungen einrichten

### Phase 3: Mittelfristig (1 Monat)
- [ ] Automatische Wartung
- [ ] Advanced Monitoring
- [ ] Kapazitäts-Planung
- [ ] Performance-Tuning basierend auf Metriken

## 📈 Erfolgsmessung

### Vorher/Nachher-Vergleich
- **Query Latency**: 50% Reduktion Ziel
- **Throughput**: 2x Verbesserung Ziel
- **Resource Usage**: 30% Effizienz-Steigerung
- **User Experience**: < 200ms Antwortzeit Ziel

### Continuous Improvement
- **A/B Testing**: Query-Optimierungen testen
- **Performance Profiling**: Regelmäßige Analyse
- **Capacity Planning**: Wachstumsprognosen
- **Cost Optimization**: Resource-Nutzung optimieren
