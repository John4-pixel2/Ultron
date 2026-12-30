# **Supabase Connection Troubleshooting**

## **Problem: ERR_CONNECTION_REFUSED**

### **Was passiert:**
- `localhost` Verbindungen werden abgelehnt
- Supabase Dashboard Links funktionieren nicht
- ERR_CONNECTION_REFUSED Fehler

---

## **Lösung: Externe URLs verwenden**

### **Korrekte URLs:**

#### **1. Supabase Dashboard (extern):**
```
https://app.supabase.com/dashboard
```

#### **2. Dein Projekt direkt:**
```
https://app.supabase.com/dashboard/project/ffzmgcajavqkmhizgqzq
```

#### **3. SQL Editor:**
```
https://app.supabase.com/dashboard/project/ffzmgcajavqkmhizgqzq/sql
```

#### **4. Tables:**
```
https://app.supabase.com/dashboard/project/ffzmgcajavqkmhizgqzq/tables
```

---

## **Warum localhost nicht funktioniert:**

### **Das Problem:**
- **localhost** = deine lokale Maschine
- **Supabase Dashboard** = externe Web-Anwendung
- **ERR_CONNECTION_REFUSED** = kein lokaler Server läuft

### **Die Lösung:**
- **app.supabase.com** = echte Supabase Server
- **HTTPS** = sichere Verbindung
- **Kein localhost** = keine lokale Verbindung

---

## **Schritt-für-Schritt Anleitung:**

### **1. Browser öffnen**
```
https://app.supabase.com/dashboard
```

### **2. Login**
- GitHub/Google/Email Login

### **3. Projekt auswählen**
- Project Selector (oben links)
- `ffzmgcajavqkmhizgqzq` auswählen

### **4. SQL Editor**
- Links im Menü: "SQL Editor"
- Oder direkt: https://app.supabase.com/dashboard/project/ffzmgcajavqkmhizgqzq/sql

---

## **SQL Schema Deployment:**

### **SQL kopieren:**
```sql
-- Agent States für persistente Zustände
CREATE TABLE IF NOT EXISTS agent_states (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    agent_id VARCHAR(100) NOT NULL,
    state_json JSONB NOT NULL,
    quality_score DECIMAL(3,2) DEFAULT 0.0,
    session_id VARCHAR(100),
    timestamp TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Indexes für Performance
CREATE INDEX IF NOT EXISTS idx_agent_states_agent_id ON agent_states(agent_id);
CREATE INDEX IF NOT EXISTS idx_agent_states_timestamp ON agent_states(timestamp);
CREATE INDEX IF NOT EXISTS idx_agent_states_session_id ON agent_states(session_id);

-- Knowledge Embeddings für strukturierte Wissensspeicherung
CREATE TABLE IF NOT EXISTS knowledge_embeddings (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    content TEXT NOT NULL,
    embedding VECTOR(1536),
    metadata JSONB,
    quality_score DECIMAL(3,2) DEFAULT 0.0,
    timestamp TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Indexes für Performance
CREATE INDEX IF NOT EXISTS idx_knowledge_embeddings_timestamp ON knowledge_embeddings(timestamp);
CREATE INDEX IF NOT EXISTS idx_knowledge_embeddings_quality_score ON knowledge_embeddings(quality_score);

-- System Logs für strukturierte Protokollierung
CREATE TABLE IF NOT EXISTS system_logs (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    level VARCHAR(20) NOT NULL,
    category VARCHAR(50) NOT NULL,
    message TEXT NOT NULL,
    details JSONB,
    agent_id VARCHAR(100),
    timestamp TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Indexes für Performance
CREATE INDEX IF NOT EXISTS idx_system_logs_timestamp ON system_logs(timestamp);
CREATE INDEX IF NOT EXISTS idx_system_logs_level ON system_logs(level);
CREATE INDEX IF NOT EXISTS idx_system_logs_category ON system_logs(category);
CREATE INDEX IF NOT EXISTS idx_system_logs_agent_id ON system_logs(agent_id);

-- Analytics Events für System-Metriken
CREATE TABLE IF NOT EXISTS analytics_events (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    event_type VARCHAR(100) NOT NULL,
    metadata JSONB,
    session_id VARCHAR(100),
    timestamp TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Indexes für Performance
CREATE INDEX IF NOT EXISTS idx_analytics_events_timestamp ON analytics_events(timestamp);
CREATE INDEX IF NOT EXISTS idx_analytics_events_event_type ON analytics_events(event_type);
CREATE INDEX IF NOT EXISTS idx_analytics_events_session_id ON analytics_events(session_id);

-- Agent Activities für Aktivitäten-Tracking
CREATE TABLE IF NOT EXISTS agent_activities (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    agent_type VARCHAR(100) NOT NULL,
    activity VARCHAR(200) NOT NULL,
    metadata JSONB,
    session_id VARCHAR(100),
    timestamp TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Indexes für Performance
CREATE INDEX IF NOT EXISTS idx_agent_activities_timestamp ON agent_activities(timestamp);
CREATE INDEX IF NOT EXISTS idx_agent_activities_agent_type ON agent_activities(agent_type);
CREATE INDEX IF NOT EXISTS idx_agent_activities_session_id ON agent_activities(session_id);

-- Cognitive Insights für Kognitive Integration
CREATE TABLE IF NOT EXISTS cognitive_insights (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    agent_id VARCHAR(100),
    problem_type VARCHAR(50),
    problem_statement TEXT,
    alternative_solution TEXT,
    confidence DECIMAL(3,2),
    reasoning_steps JSONB,
    applied BOOLEAN DEFAULT FALSE,
    success_rate DECIMAL(3,2),
    timestamp TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Indexes für Performance
CREATE INDEX IF NOT EXISTS idx_cognitive_insights_timestamp ON cognitive_insights(timestamp);
CREATE INDEX IF NOT EXISTS idx_cognitive_insights_agent_id ON cognitive_insights(agent_id);
CREATE INDEX IF NOT EXISTS idx_cognitive_insights_problem_type ON cognitive_insights(problem_type);

-- Problem Patterns für Pattern Recognition
CREATE TABLE IF NOT EXISTS problem_patterns (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    pattern_name VARCHAR(100) NOT NULL,
    keywords TEXT[],
    error_patterns TEXT[],
    frequency INTEGER DEFAULT 0,
    success_rate DECIMAL(3,2) DEFAULT 0.0,
    timestamp TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Indexes für Performance
CREATE INDEX IF NOT EXISTS idx_problem_patterns_timestamp ON problem_patterns(timestamp);
CREATE INDEX IF NOT EXISTS idx_problem_patterns_frequency ON problem_patterns(frequency);

-- Solution Strategies für Lösungs-Management
CREATE TABLE IF NOT EXISTS solution_strategies (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    strategy_name VARCHAR(100) NOT NULL,
    problem_types TEXT[],
    implementation_template TEXT,
    success_rate DECIMAL(3,2) DEFAULT 0.0,
    usage_count INTEGER DEFAULT 0,
    timestamp TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Indexes für Performance
CREATE INDEX IF NOT EXISTS idx_solution_strategies_timestamp ON solution_strategies(timestamp);
CREATE INDEX IF NOT EXISTS idx_solution_strategies_success_rate ON solution_strategies(success_rate);
```

### **Ausführen:**
1. **SQL Editor** öffnen
2. **SQL einfügen**
3. **Run** klicken

---

## **Nach dem Deployment:**

### **Systeme starten:**
```bash
# Production API
uvicorn src.api.production_api:create_production_app --reload --port 8000

# Dashboard
streamlit run pages/structured_ai_dashboard.py --port 8501
```

### **Zugriff:**
- **API**: http://localhost:8000/docs
- **Dashboard**: http://localhost:8501

---

## **Troubleshooting:**

### **Falls immer noch Probleme:**
1. **VPN/Firewall prüfen** - blockiert vielleicht Supabase
2. **Anderer Browser versuchen** - Chrome, Firefox, Safari
3. **Inkognito-Modus** - Cache/Cookie Probleme vermeiden
4. **Network Reset** - Router/Netzwerk neu starten

### **Alternative URLs:**
```
https://supabase.com/dashboard
https://console.supabase.com
```

---

## **Zusammenfassung:**

**Das Problem:**
- **localhost** funktioniert nicht für externe Dienste
- **ERR_CONNECTION_REFUSED** = kein lokaler Server

**Die Lösung:**
- **app.supabase.com** = echte externe URLs
- **HTTPS** = sichere Verbindung
- **Kein localhost** = externe Web-Anwendung

**Jetzt sollte es funktionieren!**
