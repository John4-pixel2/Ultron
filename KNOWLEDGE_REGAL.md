# Knowledge Regal - Projekte & Fähigkeiten

**Zuletzt aktualisiert:** 2026-12-12  
**Zweck:** Zentrale Übersicht aller Projekte und Fähigkeiten für schnellen Überblick und Weiterarbeit

---

## 🗂️ Aktive Projekte

### 1. Taskade Clone (NEU - 2026-12-12)
**Status:** Backend Foundation komplett  
**Timeline:** 3-6 Monate  
**Ziel:** AI-powered Project Management Tool (Taskade Clone)

**Technologie-Stack:**
- Backend: FastAPI
- Database: Supabase (PostgreSQL + RLS)
- AI: FreeLLM
- Frontend: React + shadcn/ui (geplant)
- Optimierungen: fastsh (Output Distillation, Command Batching)

**Erreichte Meilensteine:**
- ✅ Tech-Spec erstellt (TASKADE_CLONE_SPEC.md)
- ✅ Taiga Architektur analysiert (TAIGA_ARCHITECTURE_ANALYSIS.md)
- ✅ FastAPI Backend aufgesetzt
- ✅ Supabase Schema mit RLS
- ✅ FreeLLM Integration
- ✅ fastsh Optimierungen implementiert

**Nächste Schritte:**
- Supabase Projekt erstellen & Schema importieren
- Backend testen
- Frontend (React) aufsetzen
- Evolutionary Lab Integration

**Dokumentation:**
- `TASKADE_CLONE_SPEC.md` - Vollständige Tech-Spec
- `TAIGA_ARCHITECTURE_ANALYSIS.md` - Taiga Analyse
- `taskade-clone/` - Backend Code

---

### 2. Banking App (North Star)
**Status:** Aktiv  
**Ziel:** AI-powered Banking Application mit Swarm Integration

**Technologie-Stack:**
- Backend: Python (FastAPI, Flask)
- Database: Supabase (PostgreSQL + RLS)
- AI: OpenAI, Anthropic, FreeLLM
- Swarm: Multi-Agent Coordination
- Security: Auth Framework, RLS

**Erreichte Meilensteine:**
- ✅ Banking System OOP (`src/core/banking_system.py`)
- ✅ Banking API (`src/core/banking_api.py`)
- ✅ Banking Agents Demo
- ✅ Banking Auth Framework
- ✅ Banking Pattern Integration
- ✅ North Star Audit Report (`NORTH_STAR_AUDIT_REPORT.md`)

**Dokumentation:**
- `NORTH_STAR_AUDIT_REPORT.md` - System-Wide Audit
- `banking_agents_integration_summary.md` - Integration Summary
- `banking_agents_deployment_guide.md` - Deployment Guide
- `src/core/banking_system.py` - Banking System
- `src/core/banking_api.py` - Banking API

---

### 3. Master Sommelier + Verdent AI Integration
**Status:** Aktiv  
**Ziel:** Strategisches KI-Betriebssystem mit Swarm Orchestrator

**Technologie-Stack:**
- Backend: Python (FastAPI, Flask, Streamlit)
- Database: Supabase (PostgreSQL + pgvector)
- AI: OpenAI, Anthropic, FreeLLM
- Swarm: Multi-Agent Coordination
- Banking: Banking App Integration

**Erreichte Meilensteine:**
- ✅ Master Sommelier Engine
- ✅ Swarm Orchestrator
- ✅ Supabase Integration (RAG, Cognitive, Audit)
- ✅ Banking System
- ✅ Security-First Design (RLS, Auth)

**Dokumentation:**
- `AGENTS.md` - Vollständige Dokumentation
- `swarm/agents/` - Swarm Agenten
- `src/core/supabase_client.py` - Supabase Client

---

### 4. Masterschool Automation
**Status:** Aktiv  
**Ziel:** Automatisierung von Masterschool Kursen mit Playwright

**Technologie-Stack:**
- Automation: Playwright (Python)
- Browser: Chromium (Headless)
- Config: JSON-based
- Progress Tracking: JSON

**Kurs-Fortschritt:**
- **SE101 Tech Foundations:** 100% abgeschlossen (6/6 Units)
- **DS101 Data Science:** 100% abgeschlossen (6/6 Units) ✅ V4
- **WD101 Web Development:** 100% abgeschlossen (6/6 Units) ✅ V4
- **BA101 Business Analytics:** 0% noch nicht gestartet

**Gesamt-Statistiken:**
- Overall Progress: 75% (3/4 Kurse abgeschlossen)
- Completed Units: 18/24
- Estimated Hours: 205 total, 155 completed, 50 remaining
- Average Quiz Score: 95.3%
- Predicted Success Rate: 96-99%

**Erreichte Meilensteine:**
- ✅ Automation Engine V3 (`masterschool_automation_engine_v3.py`)
- ✅ Course Scraper V1-V3 (`src/automation/masterschool_course_scraper*.py`)
- ✅ Session Manager (`src/automation/masterschool_session_manager.py`)
- ✅ Progress Tracking (`enhanced_masterschool_progress.json`)
- ✅ Login Automation (`masterschool_real_login.py`)
- ✅ Lesson Completion (`masterschool_lesson_completion_final.py`)

**Nächste Schritte:**
- BA101 Business Analytics starten (6 Units)
- Automation Engine V4 weiter optimieren
- Parallel Execution für BA101 Units

**Dokumentation:**
- `masterschool_config.json` - Konfiguration
- `enhanced_masterschool_progress.json` - Detaillierter Fortschritt
- `masterschool_automation_engine_v3.py` - Automation Engine
- `src/automation/masterschool_course_scraper*.py` - Course Scraper

---

### 5. Gedankenhotel (Hotel Application)
**Status:** Aktiv  
**Ziel:** Gedankenhotel mit AgentOrchestrator Integration

**Technologie-Stack:**
- Backend: FastAPI
- Database: ChromaDB (RAG System)
- AI: FreeLLM
- Frontend: HTML (index.html, admin.html)

**API Endpoints:**
- `/api/codes` - Zugangscodes
- `/api/requests` - Anfragen (ChromaDB)
- `/api/consent` - Consent & Age Verification
- `/webhook/north-signal` - Webhook Integration

**Dokumentation:**
- `hotel/server.py` - FastAPI Server
- `hotel/agents/orchestrator.py` - AgentOrchestrator

---

### 6. FreeLLM API
**Status:** Aktiv  
**Ziel:** Lokale LLM API für AI Features

**Technologie-Stack:**
- Backend: Node.js/TypeScript
- Database: SQLite
- Models: Verschiedene LLM Provider

**Dokumentation:**
- `freellmapi/` - FreeLLM Server
- `FREELLM_SETUP_GUIDE.md` - Setup Guide

---

### 7. Paperclip (Master Sommelier CLI)
**Status:** Aktiv  
**Ziel:** CLI Tool für Master Sommelier

**Technologie-Stack:**
- CLI: TypeScript/Node.js
- Backend: Rust (Electron-like)
- Integration: MCP Server

**Dokumentation:**
- `paperclip/` - Paperclip CLI

---

## 🧠 Fähigkeiten & Agenten

### AI Agenten
1. **Master Sommelier Agent** (`src/core/agents/master_sommelier_agent.py`)
   - Zentrale Intelligenz
   - Projektkontext-Verständnis
   - Swarm Coordination

2. **Swarm Agenten** (`swarm/agents/`)
   - Validator Agent - Qualitätssicherung
   - Evolutionary Lab - Agent Evolution
   - Predictive Action Executor
   - LLM Research Agent

3. **Harvester Agent** (`src/ai/knowledge/harvester.py`)
   - Externes Wissen sammeln
   - URL Fetching & Distillation
   - Knowledge Base Integration

4. **Cognitive Integration** (`swarm/agents/supabase_cognitive_integration.py`)
   - Cognitive Insights persistieren
   - Problem Patterns Learning
   - Solution Strategies

### Testing & Validation
1. **Evolutionary Lab** (`swarm/agents/evolutionary_lab.py`)
   - Agent Training
   - Fitness Scoring
   - Mutation Testing
   - Graduation Pipeline

2. **AI Research Laboratory** (`ai_research_laboratory.py`)
   - Performance Benchmarking
   - A/B Testing
   - Integration Testing
   - Real-world Simulation

### Knowledge Systems
1. **Knowledge Manager** (`src/ai/knowledge/knowledge_manager.py`)
   - Knowledge Base Storage
   - Pattern Learning
   - Fix Tracking

2. **Code RAG** (`src/rag/supabase_code_rag.py`)
   - Code-Speicherung mit Embeddings
   - Semantische Code-Suche
   - OpenAI Embeddings

3. **Supabase Agent** (`src/ai/supabase_agent.py`)
   - High-Level Interface
   - Feedback System
   - Analytics Events

---

## 🛠️ Optimierungen & Tools

### fastsh-Insprierte Optimierungen (NEU)
1. **Output Distillation** (`taskade-clone/src/services/output_distiller.py`)
   - 94% Kontext-Reduktion (150 KB → < 8.8 KB)
   - Structural Maps (L...)
   - Local Cache (1 Stunde TTL)
   - Query Tools (--query, --section, --find, --lines)

2. **Command Batching** (`taskade-clone/src/services/command_batcher.py`)
   - 48% API Kosten-Reduktion
   - Dependency Analysis
   - Parallel Execution
   - Savings Estimation

3. **Performance Monitoring** (geplant)
   - Local Dashboard (127.0.0.1)
   - Zero Telemetry
   - Time/Money Saved Tracking
   - Context Trimmed Metrics

### MCP Server
- 3 Tools: run, run_batch, session
- Zero Schema Bloat
- Eager Loading (`_meta: {"anthropic/alwaysLoad": true}`)

---

## 📊 Datenbanken & Storage

### Supabase (Hauptprojekt)
**URL:** `https://ffzmgcajavqkmhizgqzq.supabase.co`

**Tabellen:**
- `accounts` - Banking-Konten
- `feedback` - User-Feedback
- `analytics_events` - Tracking
- `sessions` - Session-Management
- `ai_components` - AI Registry
- `code_embeddings` - RAG Storage
- `cognitive_insights` - Kognitive Insights
- `problem_patterns` - Pattern Learning
- `solution_strategies` - Solution Storage
- `agent_learning` - Agent Learning

**Features:**
- Row Level Security (RLS)
- pgvector für Embeddings
- Circuit Breaker Pattern
- Connection Pooling

### ChromaDB (Gedankenhotel)
- RAG System für Anfragen
- Vektor-Suche
- Knowledge Storage

### SQLite (FreeLLM)
- Lokale Model-Datenbank
- Configuration Storage

---

## 🔧 Development Tools

### Testing
- Playwright - Browser Automation
- pytest - Unit Tests
- Jest - Frontend Tests

### CI/CD
- GitHub Actions (geplant für Taskade Clone)
- Docker (geplant)

### Monitoring
- Performance Monitoring (fastsh-inspired)
- Error Tracking (geplant)
- Analytics (Supabase)

---

## 📚 Dokumentation

### Hauptdokumentation
- `AGENTS.md` - Master Sommelier & Verdent AI Integration
- `TASKADE_CLONE_SPEC.md` - Taskade Clone Tech-Spec
- `TAIGA_ARCHITECTURE_ANALYSIS.md` - Taiga Analyse
- `KNOWLEDGE_REGAL.md` - Dieses Dokument

### Setup Guides
- `FREELLM_SETUP_GUIDE.md` - FreeLLM Setup
- `SUPABASE_USAGE_COMPLETE.md` - Supabase Dokumentation
- `taskade-clone/README.md` - Taskade Clone Setup

### Architektur
- `CREWAI_PARALLEL_HARVESTER_COMPLETE.md` - Harvester Architektur
- `CREWAI_HARVESTER_ARCHITECTURE_EXPLANATION.md` - Harvester Erklärung

---

## 🎯 Prioritäten & Roadmap

### HIGH PRIORITY (Sofort)
1. **Taskade Clone** - Supabase Setup & Backend Testing
2. **Master Sommelier** - Swarm Optimization
3. **Gedankenhotel** - Feature Erweiterungen

### MEDIUM PRIORITY (Diese Woche)
1. **Taskade Clone** - Frontend (React) Setup
2. **Evolutionary Lab** - Agent Training Integration
3. **AI Research Laboratory** - Performance Testing

### LOW PRIORITY (Nächste Woche)
1. **Paperclip** - MCP Server Erweiterungen
2. **Harvester** - FreeLLM Integration Fix
3. **Documentation** - Vervollständigung

---

## 🔗 Nützliche Links

### Repositories
- Taiga: https://github.com/taigaio/taiga
- fastsh: https://github.com/QwinkleTee/fastsh
- REA: https://github.com/morluto/rea
- Open Vetta: https://github.com/openvetta/open-vetta

### Dokumentation
- Taskade: https://www.taskade.com
- Supabase: https://supabase.com/docs
- FastAPI: https://fastapi.tiangolo.com
- FreeLLM: Lokal (http://localhost:3001)

---

## 📝 Notizen für Weiterarbeit

### Taskade Clone
- Supabase Projekt erstellen
- Schema importieren (`taskade-clone/supabase_schema.sql`)
- `.env` konfigurieren
- Backend testen (`python main.py`)
- Frontend (React + shadcn/ui) aufsetzen

### Master Sommelier
- Swarm Coordination optimieren
- Agent Switching fixen
- Error-Recovery implementieren

### Evolutionary Lab
- Taskade Agenten trainen
- Fitness Scoring implementieren
- Graduation Pipeline aufsetzen

### AI Research Laboratory
- Performance Benchmarking
- A/B Testing für verschiedene Implementierungen
- Integration Testing

---

**Letztes Update:** 2026-12-12  
**Nächstes Review:** 2026-12-19
