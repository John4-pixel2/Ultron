# 🗄️ SUPABASE NUTZUNG - KOMPLETTE DOKUMENTATION

## Übersicht

Supabase wird als **zentrale PostgreSQL-Datenbank** mit folgenden Features genutzt:
- PostgreSQL Datenbank (hosted)
- Row Level Security (RLS)
- Vektor-Speicher (pgvector) für RAG
- Edge Functions
- Authentication (Auth)
- Storage

---

## 1. KERN-COMPONENTEN

### 1.1 Core Client (`src/core/supabase_client.py`)
**Zweck:** Zentraler Client für alle DB-Operationen

**Features:**
- Circuit Breaker Pattern (5 Fehler → 60s Timeout)
- Retry-Logik (3 Versuche, Exponential Backoff)
- Connection Pooling
- Metriken-Integration

**Tabellen-Zugriff:**
```python
# Accounts (Banking)
.get_all_accounts_data()      # Alle Konten laden
.save_all_accounts_data()      # Konten speichern

# Feedback System
.submit_feedback()             # User-Feedback
.get_recent_feedback()         # Feedback abrufen

# Analytics
.track_event()                 # Events tracken
.get_analytics_summary()       # Zusammenfassung
```

**Genutzte Tabellen:**
- `accounts` - Bankkonten-Daten
- `feedback` - User-Feedback
- `analytics_events` - Tracking-Events
- `sessions` - Session-Management

---

### 1.2 Database Agent (`src/ai/database_agent.py`)
**Zweck:** Schema-Management für AI Components

**Features:**
- `ai_components` Tabelle verwaltet
- Schema-Validierung
- Connection-Handling

```python
CREATE TABLE ai_components (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name TEXT NOT NULL UNIQUE,
    component_type TEXT NOT NULL,
    description TEXT,
    file_path TEXT,
    created_at TIMESTAMPTZ DEFAULT now()
);
```

---

### 1.3 Supabase Agent (`src/ai/supabase_agent.py`)
**Zweck:** High-Level Interface für andere Agents

**Methoden:**
- `submit_feedback()` - Feedback einreichen
- `get_recent_feedback()` - Feedback holen
- `track_event()` - Analytics-Events
- `get_analytics_summary()` - Dashboard-Daten
- `log_agent_activity()` - Agent-Logging

---

## 2. RAG SYSTEM (Retrieval Augmented Generation)

### 2.1 Supabase Code RAG (`src/rag/supabase_code_rag.py`)
**Zweck:** Code-Speicherung mit Embeddings

**Datenbank-Schema:**
```sql
-- Vektor-Erweiterung
CREATE EXTENSION IF NOT EXISTS vector;

-- Code-Embeddings
CREATE TABLE code_embeddings (
    id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
    file_path TEXT NOT NULL,
    content TEXT NOT NULL,
    start_line INTEGER,
    end_line INTEGER,
    chunk_type TEXT,
    embedding vector(1536),  -- OpenAI Embedding
    metadata JSONB,
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW(),
    file_hash TEXT
);

-- Ähnlichkeits-Suche
CREATE OR REPLACE FUNCTION similarity_search(
    query_embedding vector(1536),
    match_threshold FLOAT DEFAULT 0.7,
    match_count INT DEFAULT 10
)
```

**Features:**
- Semantische Code-Suche
- pgvector für Vektor-Ähnlichkeit
- OpenAI Embeddings (1536-Dimensionen)
- Code-Chunking

---

### 2.2 Grok RAG Integration (`src/rag/grok_supabase_rag.py`)
**Zweck:** Grok API + Supabase für erweitertes RAG

**Features:**
- Grok-Client für Embeddings
- Supabase für Storage
- Hybride Suche (Keyword + Semantic)

---

### 2.3 Enhanced RAG Orchestrator (`src/ai/enhanced_rag_orchestrator.py`)
**Zweck:** Komplette RAG-Pipeline

**Komponenten:**
- Groq Client (AgentFactory)
- Supabase Storage
- Code-Indexing
- Semantic Search

**Workflow:**
1. Code aus Sitemap laden
2. Embeddings generieren (OpenAI/Grok)
3. In Supabase speichern
4. Semantische Suche ermöglichen

---

## 3. BANKING APP INTEGRATION

### 3.1 Accounts Management
**Tabelle:** `accounts`

**Nutzer:**
- `banking_system_oop.py`
- `bank_accounts.json` (lokaler Cache)
- `bank_accounts_dev.json` (Dev-Daten)

**Felder (typisch):**
```json
{
  "id": "uuid",
  "account_number": "string",
  "account_type": "checking|savings",
  "balance": "decimal",
  "currency": "EUR|USD",
  "owner_id": "uuid",
  "created_at": "timestamp"
}
```

---

## 4. SECURITY & RLS

### 4.1 Row Level Security (RLS)
**Location:** `supabase/functions/rls-automation/`

**Edge Function:** `index.ts`
- Automatische RLS-Policy-Generierung
- Security-Scanning
- Auto-Fix für fehlende RLS

**Genutzte SQL-Files:**
- `RLS_FIX_GUIDE.md`
- `RLS_FIX_REMAINING_TABLES.sql`
- `RLS_SECURITY_AUDIT_ALL_TABLES.sql`
- `CORRECTED_RLS_FIX.sql`

---

### 4.2 Security Integration
**Script:** `scripts/supabase_security_integration.py`

**Features:**
- Sicherheitsberichte analysieren
- Automatische Fixes
- Policy-Generierung

---

## 5. WAVE-MONITOR (NEU!)

### 5.1 Structured Logging
**Zweck:** Logs für Supervisor-Brain verständlich machen

**Speicherort:**
- Lokal: `logs/wave_monitor_structured.jsonl`
- Zukünftig: Supabase Tabelle `wave_logs`

**Schema:**
```json
{
  "timestamp": "2026-03-31T00:40:18.981056",
  "wave_id": "wave_004017_001",
  "log_level": "WARNING",
  "event_type": "complete",
  "message": "Wave completed: 5 files, 1 issues",
  "metadata": {
    "files_processed": 5,
    "issues_found": 1,
    "fixes_applied": 0,
    "duration_sec": 1.53,
    "errors": [],
    "phase_results": {...}
  }
}
```

**Tabelle (vorgeschlagen):**
```sql
CREATE TABLE wave_logs (
    id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
    timestamp TIMESTAMPTZ DEFAULT NOW(),
    wave_id TEXT NOT NULL,
    log_level TEXT,
    event_type TEXT,
    message TEXT,
    metadata JSONB,
    created_at TIMESTAMPTZ DEFAULT NOW()
);
```

---

## 6. ANALYTICS & TRACKING

### 6.1 Analytics Events
**Tabelle:** `analytics_events`

**Tracking:**
- Session-Dauer
- User-Interaktionen
- Feature-Nutzung
- Error-Tracking

### 6.2 Feedback System
**Tabelle:** `feedback`

**Speichert:**
- User-Ratings
- Kommentare
- Feature-Requests
- Bug-Reports

### 6.3 Sessions
**Tabelle:** `sessions`

**Features:**
- Last-Activity Tracking
- Session-Timeout (5 Min)
- Aktive Sessions-Zählung

---

## 7. AUTHENTICATION

### 7.1 Auth-Integration
**Nutzung:** JWT-basierte Authentication

**Rollen:**
- Developer
- Manager
- User
- Admin

**Implementierung:**
- `banking_auth_demo.py`
- `banking_auth_framework.py`

---

## 8. STORAGE

### 8.1 File Upload System
**Modul:** `file_upload_system.py`

**Nutzt:** Supabase Storage Buckets

---

## 9. EDGE FUNCTIONS

### 9.1 RLS Automation
**Function:** `rls-automation`

**Zweck:**
- Automatische RLS-Policy-Erstellung
- Security-Monitoring
- Compliance-Checks

---

## 10. TESTING & VALIDATION

### 10.1 Test-Files
- `tests/unit/test_supabase_client.py`
- `tests/integration/test_supabase_integration.py`
- `tests/test_utils/supabase_mocks.py`

### 10.2 Validation Scripts
- `validate_supabase_project.py`
- `scripts/test_supabase_integration.py`
- `scripts/test_supabase_simple.py`

---

## 11. ZUSAMMENFASSUNG DER TABELLEN

| Tabelle | Zweck | Genutzt von |
|---------|-------|-------------|
| `accounts` | Banking-Konten | banking_system_oop.py |
| `feedback` | User-Feedback | supabase_agent.py |
| `analytics_events` | Tracking | supabase_agent.py |
| `sessions` | Session-Mgmt | supabase_agent.py |
| `ai_components` | AI Registry | database_agent.py |
| `code_embeddings` | RAG Storage | supabase_code_rag.py |
| `wave_logs` | (geplant) | wave_monitoring.py |

---

## 12. ENV-VARIABLEN

```bash
# Required
SUPABASE_URL=https://your-project.supabase.co
SUPABASE_KEY=your-anon-key
SUPABASE_ANON_KEY=your-anon-key
SUPABASE_SERVICE_ROLE_KEY=your-service-role-key

# Optional
SUPABASE_JWT_SECRET=your-jwt-secret
```

---

## NÄCHSTE SCHRITTE (1,2,3)

### 1. Supabase-Integration für Wave-Logs ✅
```sql
-- In Supabase SQL Editor ausführen:
CREATE TABLE wave_logs (
    id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
    timestamp TIMESTAMPTZ DEFAULT NOW(),
    wave_id TEXT NOT NULL,
    log_level TEXT,
    event_type TEXT,
    message TEXT,
    metadata JSONB,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- RLS aktivieren
ALTER TABLE wave_logs ENABLE ROW LEVEL SECURITY;
```

### 2. Auto-Fix für wiederholte Errors
- Pattern-Erkennung (✅ schon implementiert)
- Auto-Healing Integration
- Self-Healing Hub verbinden

### 3. Supervisor Dashboard mit Live-Logs
- Streamlit-Dashboard
- Real-time Log-Anzeige
- Pattern-Visualisierung
- Proaktive Alerts
