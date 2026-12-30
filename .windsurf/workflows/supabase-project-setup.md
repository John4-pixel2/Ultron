---
description: Supabase Project Setup Workflow - Etablierung neuer Projekte mit unserem Supabase Framework
---

# Supabase Project Setup Workflow

## 🎯 Ziel
Standardisierter Workflow für die Etablierung neuer Projekte mit unserem Supabase Framework.

## 📋 Voraussetzungen
- Supabase Projekt URL
- Supabase API Key (anon oder service_role)
- Python Environment mit Supabase Client installiert

## 🔧 Schritte

### 1. Environment Konfiguration
```bash
# .env Datei aktualisieren
SUPABASE_URL=https://<project-ref>.supabase.co
SUPABASE_KEY=<your-anon-or-service-role-key>
```

### 2. Verbindungstest
```python
from src.core.supabase_client import get_db_client

client = get_db_client()
if client.is_available():
    print("✅ Supabase Verbindung erfolgreich")
else:
    print("❌ Supabase Verbindung fehlgeschlagen")
```

### 3. Database Schema Setup
Je nach Projekt-Typ:
- **Liora RAG**: `src/rag/liora_supabase_rag.py` → `setup_database()`
- **Code RAG**: `src/rag/supabase_code_rag.py` → `setup_database()`
- **General Purpose**: Custom Schema in Supabase SQL Editor

### 4. Health Monitor Aktivieren
```python
from src.core.supabase_health_monitor import SupabaseHealthMonitor

monitor = SupabaseHealthMonitor()
await monitor.start()
```

### 5. Agent Integration
```python
from src.ai.supabase_agent import SupabaseAgent

agent = SupabaseAgent()
if agent.is_available():
    # Agent kann jetzt Datenbank-Operationen durchführen
    pass
```

### 6. Dashboard Integration
Supabase Health Monitor in Dashboard integrieren für:
- Status Anzeige
- Keep-Alive Stats
- Health History Charts

## 🧪 Validierung
- Connection Test erfolgreich
- Schema Tables erstellt
- Health Monitor läuft
- Agent kann Daten lesen/schreiben
- Dashboard zeigt Status an

## 📚 Referenzen
- `src/core/supabase_client.py` - Core Client
- `src/ai/supabase_agent.py` - Agent Interface
- `src/core/supabase_health_monitor.py` - Health Monitoring
- `src/rag/liora_supabase_rag.py` - Liora Knowledge Base
- `src/rag/supabase_code_rag.py` - Code Semantic Search
