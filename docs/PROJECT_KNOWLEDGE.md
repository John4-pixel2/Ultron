# 🍷 Projektwissen für den Master Sommelier

**Stand:** 2026-12-29
**Zweck:** Kuratierte, faktenbasierte Projektkarte für Mentor-Fragen an den
Master-Sommelier-Chat im Swarm Control Center. Lebende Zustände (Ports, PIDs,
neueste Logs) werden zusätzlich beim Start jeder Antwort read-only geprüft.
Quelle der Wahrheit sind die hier genannten Repo-Dateien; historische Dokumente
sind als solche gekennzeichnet.

**Projektwurzel:** `/Users/johannesschreiber/PycharmProjects/PythonProject10`  
**Git-Branch:** `ai-testing-experiment`  
**Git-Remote:** `origin` → `https://github.com/John4-pixel2/master-sommelier-hybrid.git`

---

## 1. Techstack & Technologien

| Bereich | Technologien | Beleg / Pfade |
|---|---|---|
| Sprache / Runtime | Python 3.13 (Hauptprojekt), Node.js (FreeLLM-Proxy, Frontends) | `requirements.txt`, `pyproject.toml`, `venv_ai_core/`, `freellmapi/package.json` |
| Backend / API | FastAPI, Uvicorn, Pydantic; Flask/Web-Server in Teilbereichen | `src/api/main.py`, `src/api/master_sommelier_api.py`, `src/main.py`, `src/web_server.py`, `integration/hybrid_api.py` |
| UI / Dashboards | Streamlit; React + TypeScript; Svelte + Chart.js; Next.js 14 + Tailwind; PWA | `scripts/swarm_dashboard.py`, `pages/`, `ai-dashboard/`, `ai_command_center_frontend/`, `frontend/`, `notegpt_clone/`, `ai_command_center_pwa/` |
| Daten | Supabase (PostgreSQL + RLS), SQLAlchemy, Redis (Compose), Weaviate (Vektor-DB, Compose) | `supabase/`, `src/core/supabase_client.py`, `core/supabase_client.py`, `RLS_AUDIT.md`, `docker-compose.master_sommelier.yml`, `docker-compose.production.yml`, `docker-compose.yml` |
| LLM / KI | FreeLLM-Proxy lokal (OpenAI-kompatibel, `127.0.0.1:3001`), Groq-/Qwen-Clients, UnifiedLLMClient mit Fallback/Simulation, CrewAI (optionale Env) | `freellmapi/`, `src/ai/freellmapi_client.py`, `src/ai/unified_llm_client.py`, `src/ai/agent_factory.py`, `src/ai/grok_interface_clean.py`, `src/ai/qwen_interface.py`, `src/ai/crewai_parallel_harvester_phase*.py` |
| Automatisierung | launchd (FreeLLM dauerhaft, Swarm stündlich), Playwright, aiohttp/httpx, pytest | `deploy/launchd/`, `scripts/run_swarm_cycle.py`, `scripts/start_masterschool_automation.py`, `tests/` |
| Betrieb | Docker / docker-compose, JSON-/JSONL-Logs, Lockfiles, Git | `Dockerfile*`, `docker-compose*.yml`, `logs/swarm/`, `logs/freellm/` |

**Wichtig:** Viele Komponenten existieren parallel als Prototyp, Legacy oder
Vision. Für aktive Zustände gelten Live-Checks (Ports/PIDs/launchd), nicht alte
Markdown-Reports.

### 1.1 Project OS v2 (`docs/V2.md`, 2026-12-29)

FounderOS-inspirierte, eigene v2-Basis auf Python/Streamlit (kein
FounderOS-Code, kein proprietäres Glass-Kit): `swarm/v2/` mit Home-Übersicht,
Nutzungs-Ledger + Monatsbudget (`data/v2/usage.jsonl`, `data/v2/budget.json`),
ehrlichen Verbindungszuständen (`live`/`key_saved`/`offline`/`error`/
`not_set_up`), Skill-Registry (`SKILL.md` unter `.agents/skills`,
`paperclip/skills`) und read-only Freigaben-/Projektwissen-Ansicht. UI:
`scripts/v2_app.py` auf Port 8505 (getrennt vom Swarm Control Center 8501).
Das Ledger wird aus `swarm/advisor.ask_free_llm()` gespeist (`agent="advisor"`
bzw. `"sommelier"`). v3-Baustein: `swarm/v3/integrations.py` speist die
read-only Seite „Agenten & Dialog“ (Dienste, Agenten, letzte Mentor-/Ultron-
Dialoge, QnA-Eval-Kurzfassung). Details und Ausbauliste in `docs/V2.md`.

---

## 2. Architektur

### 2.1 AQUAL / Self-Evolving Platform (`ARCHITECTURE.md`)
Fünf Schichten:
1. **Nervous System (Monitoring):** `SupervisorLoop`
   (`src/ai/enhanced_supervisor_loop.py`), `ComplexityAnalyzer`
   (`tools/complexity_analyzer.py`), `CodeDuplicationDetector`
   (`tools/code_duplication_detector.py`).
2. **Immune System (Response):** `AutoRefactorer`
   (`src/ai/auto_refactorer.py`), `SmartHealer` (`src/ai/smart_healer.py`).
3. **Workforce (Execution):** `Konstrukteur` (`src/ai/konstrukteur.py`) —
   Sandbox `.sandbox/`, Code-Generierung, Syntax-/Test-Validierung, Promote.
4. **Intelligence (AI Agents):** `AgentFactory`
   (`src/ai/agent_factory.py`), `TriageAgent` (`src/ai/triage_agent.py`),
   `DeveloperAI` (`src/ai/developer_ai.py`).
5. **Memory (Knowledge):** `KnowledgeManager`
   (`src/ai/knowledge/knowledge_manager.py`, `knowledge_base.json`).

Autonomer Loop: **Monitor → Detect → Plan → Fix → Verify → Learn**.

### 2.2 Agent Factory (`src/ai/agent_factory.py`)
- `AgentFactory` verwaltet LLM-Clients und instanziiert Agenten.
- Konfigurierte Clients mit Priorität: **Groq** über
  `GrokAPIClient` (`src/ai/grok_interface_clean.py`, Modell
  `llama-3.3-70b-versatile`) und **Qwen** über `QwenAPIClient`
  (`src/ai/qwen_interface.py`, Modell `qwen-max`); bei fehlenden Keys
  Simulations-Fallback.
- Enthält `ResourceManager` (Rate-Limits), `CircuitBreaker`, `RequestQueue`,
  `ttl_cache`, `FallbackClient`; `create_agents()` erzeugt Agenten.
- `src/ai/unified_llm_client.py` nutzt Provider-Kette Groq → FreeLLM-API →
  Simulation; wird u. a. vom Swarm-Runner verwendet.

### 2.3 Zero Pain / Auto-Healing
- Einstieg: `zero_pain_development.py` prüft/heilt kritische Dateien und
  führt Kommandos mit Auto-Healing aus.
- Kern: `src/core/auto_healing_system.py` mit `AutoHealingSystem` und
  `ZeroPainDevelopment.execute_with_auto_healing(...)`; erkennt Syntax-/
  Import-/Runtime-Fehler, wendet Fix-Patterns an, validiert.
- Weitere Bausteine: `tools/northstar_mission.py` (Zero-Pain-Mission),
  `src/ai/smart_healer.py` (Resilienz-Wrapper), Tests unter
  `tests/test_zero_pain_development.py`, `tests/unit/core/test_zero_pain_warnings.py`.
- Einordnung: ältere/experimentelle Auto-Healing-Schicht; nicht mit dem
  aktuellen 24/7-Swarm-LaunchAgent verwechseln.

### 2.4 Aktiver 24/7-Self-Improving-Swarm (`docs/SWARM_24_7_RUNBOOK.md`)
- LaunchAgents: `com.sommelier.freellm` (dauerhaft, KeepAlive) und
  `com.sommelier.swarm` (StartInterval 3600 s); Templates unter
  `deploy/launchd/`.
- Runner `scripts/run_swarm_cycle.py`: Lockfile `logs/swarm/run.lock`,
  FreeLLM-Ping `/api/ping`, Freigaben aus `data/swarm_approvals.json`,
  ein `SelfImprovingSwarm.run_improvement_cycle()` (Timeout 600 s), optional
  FreeLLM-Advisory, JSON-Logs in `logs/swarm/`.
- Orchestrator `swarm/orchestrator.py` (`SelfImprovingSwarm`): 6-Agenten-Loop
  Observer → Analyst → Proposer → Validator → Executor → Librarian plus
  Learning-Agent (`swarm/agents/`).
- Read-only-Beratung: `swarm/advisor.py` (FreeLLM, Verlauf
  `logs/swarm/advisor_history.jsonl`), `swarm/sommelier_chat.py`
  (Chat-Guide, Verlauf `logs/swarm/sommelier_chat.jsonl`).
- Freigabe-Queue: `data/swarm_approvals.json` über `swarm/approvals.py`
  (Lock + atomares Schreiben); `logs/swarm/latest.json` ist abgeleitetes
  Read-Model. Kein Auto-Commit/Push, keine Freigabe durch LLM; RLS-Migrationen
  werden nicht automatisch auf die DB angewendet, sondern nur manuell nach
  Staging-Prüfung (siehe 3.1).
- Weitere Bausteine: `swarm/command_parser.py` (/swarm-Natürlichsprache),
  `swarm/qna_simulator.py`, `swarm/metrics_dashboard.py`,
  `swarm/parallel_executor.py`.

### 2.5 Weitere Architektur-Quellen
- `docs/ARCHITECTURE.md`: Zielarchitektur mit FastAPI-API-Gateway, Auth-/Data-/
  Admin-Routern, Workflow Engine, Mission Control, PostgreSQL/Redis/
  Elasticsearch, React-Web-App/CLI — teils Zielbild/Vision, nicht 1:1
  Live-Inventar.
- `SYSTEM_INTEGRATION_VISION.md`: Integrationsvision mit geschlossenen Kreisen
  (Strategic Intelligence, Operational Execution, Knowledge Evolution via
  Harvester, Zero-Pain-Healing, QA) und Evolution Goals — Blueprint/Vision.
- `MASTER_SOMMELIER_PURPOSE_ANALYSIS.md`, `ULTIMATIVER_SOMMELIER_ANALYSE.md`,
  `Soul.md`: Persona-, Rollen- und Strategiekontext des Master Sommelier.
- `KNOWLEDGE_REGAL.md`: Projekt-/Fähigkeitsübersicht (Stand 2026-12-12,
  historischer Snapshot).

---

## 3. Verbindungen & Integrationen

| Verbindung | Details | Pfade / Prüfung |
|---|---|---|
| FreeLLM-Proxy | Lokaler OpenAI-kompatibler Proxy auf `http://127.0.0.1:3001`, Health `/api/ping`; LaunchAgent `com.sommelier.freellm` | `freellmapi/`, `docs/FREELLMAPI_SETUP.md`, `src/ai/freellmapi_client.py`, `swarm/advisor.py` (`ask_free_llm`), `deploy/launchd/com.sommelier.freellm.plist` |
| Swarm-Scheduler | launchd `com.sommelier.swarm`, Intervall 3600 s; Lockfile verhindert Parallelläufe | `deploy/launchd/com.sommelier.swarm.plist`, `scripts/run_swarm_cycle.py`, `logs/swarm/` |
| Supabase / PostgreSQL | Client, Migrationen und RLS-Audit; Live-DB wird vom Chat nicht abgefragt | `src/core/supabase_client.py`, `core/supabase_client.py`, `supabase/migrations/`, `RLS_AUDIT.md`; Keys nur über `.env` (nie ausgeben) |
| GitHub | Git-Remote `origin`; Integrationen für Webhooks/PR-QA, Master-Somalier-Tool und GitHub-Models | `.git/config`, `github_integration.py`, `github_tool/master_somalier/`, `hybrid-deployment/github-models-integration/github_models_client.py`, `github_integration_examples/` |
| Telegram | Sommelier-Bots (ältere/neuere Varianten), Token über `TELEGRAM_BOT_TOKEN` in `.env` | `bots/telegram_sommelier.py`, `bots/telegram_sommelier_v2.py`, `bots/advanced_sommelier_bot.py`, `docs/TELEGRAM_BOT_MANUAL.md` |
| Verdent / Hybrid | Bridge Master Sommelier ↔ Verdent AI, optionale FastAPI-Hybrid-API | `integration/master_sommelier_verdant_bridge.py`, `integration/hybrid_api.py`, `services/verdant_gateway.py` |
| Browser / Social | Auto-Browser-Controller mit YouTube-Data-API-Client, Veo3/Reddit-Research; Playwright-Automatisierung | `auto-browser/controller/app/social/youtube.py`, `auto-browser/controller/app/integrations/veo3_and_research.py`, `scripts/start_masterschool_automation.py` |
| Weaviate / Redis | Docker-Compose-Dienste (Weaviate in `docker-compose.yml`; Redis in `docker-compose.master_sommelier.yml` und `docker-compose.production.yml`) | `docker-compose*.yml` |
| Dritt-Integrationen | Geklonte/gebündelte Integrationen (Open Notebook, Activepieces) | `integrations/open-notebook/`, `integrations/activepieces/`, `integrations/existing_systems_integration.py`, `integrations/hermes_memory_bridge.py` |

**Betriebsregel:** Keine API-Keys oder Token-Werte aus `.env` im Chat ausgeben;
nur Variablennamen und Konfigurationspfade nennen.

### 3.1 Supabase RLS, Schema-Drift & Freigaben (Stand 2026-12-30)

- **Schema-Drift (live nicht vorhanden):** `cognitive_insights`,
  `problem_patterns`, `solution_strategies`, `agent_learning` (Definitionen in
  `swarm/agents/supabase_cognitive_integration.py`, `deploy_schema_via_api.py`)
  und `code_embeddings` (Definition + RLS in `rag_schema_hardened.sql`, Code in
  `src/rag/supabase_code_rag.py`) sind im Live-Projekt
  `ffzmgcajavqkmhizgqzq` nicht exponiert. Nicht vorschnell anlegen: pro Tabelle
  zuerst aktive Code-Nutzung prüfen; nur bei echter Nutzung Schema-Migration +
  RLS/Policy nach Staging-Test vorschlagen, sonst als Legacy dokumentieren.
- **RLS-Freigaben:** Der Swarm erzeugt Migrationen nur als Vorschlag/Datei
  unter `supabase/migrations/enable_rls_<table>.sql`; er wendet sie **nie**
  automatisch an und genehmigt nichts. Freigabe/Ausführung bleiben manuell im
  Dashboard (HUD-Confirm-Gate). Vor Freigabe: `pg_class.relrowsecurity` und
  `pg_policies` in Staging prüfen, echte Client-Nutzung (`anon`/`authenticated`
  vs. `service_role`) klären, dann in Staging testen; ein Vorschlag = eine
  klare, geprüfte Änderung.
- **`domain_facts` (2026-12-30):** Fünf RLS-Vorschläge sind `executed` (= lokale
  Migrationsdateien, DB-Anwendung nicht verifiziert). `anon`-Direktzugriff auf
  `domain_facts` liefert `[]`, `service_role` sieht 2733 Zeilen; **aber** der
  RPC `search_domain_facts` liefert mit `anon`-Key Zeilen inklusive
  `fact_text`. Tabellen-RLS allein reicht nicht: RPC-Rechte/`SECURITY DEFINER`
  prüfen und `anon`-Execute entziehen bzw. einschränken. Details:
  `RLS_AUDIT.md` („Verification Update — 2026-12-30“) und
  `docs/SWARM_24_7_RUNBOOK.md`.
- **Staging-Zugang:** Nur `ffz...` ist erreichbar (in
  `scripts/secure_exec_sql_setup.sql` als PRODUCTION bezeichnet); `qfl...` ist
  per DNS nicht erreichbar. Keine Staging-Credentials/DB-Zugang im Workspace –
  daher keine DB-Änderung ohne bestätigtes Staging-Projekt.

---

## 4. Projekte

### 4.1 Banking (North Star)
- Ziel: AI-powered Banking-App mit Swarm-, Auth- und RLS-Integration.
- Kern: `src/core/banking_system.py` (`BankingSystem`), `src/core/banking_api.py`,
  `banking_ai_mvp_final.py`, `banking_app_with_swarm.py`,
  `banking_auth_demo.py`, `banking_pattern_integration.py`.
- Agenten/Security: `banking_agents_integration_summary.md` (Security-,
  Customer-Service-, Operations-Agent), `banking_agents_deployment_guide.md`,
  `banking_*_agent_prompt.txt`.
- UI/Docker: `pages/ai_agents.py` (Hall of Agents / Banking-Dashboard),
  `Dockerfile.banking` (Entrypoint referenziert nicht vorhandenen Pfad — als
  Legacy/zu prüfen behandeln).
- Einordnung: aktives Kernprojekt; Teile Prototyp/Demo. Live-Zustand nicht
  automatisch verifiziert.

### 4.2 GitHub Harvester / Knowledge Harvester („Harvester Lab“)
- Es gibt kein einzelnes Modul mit exakt dem Namen „GitHub Harvester Lab“;
  gemeint sind die Harvester-Komponenten:
  - `src/ai/knowledge/harvester.py`: `HarvesterAgent` lädt URLs (inkl.
    GitHub-Raw-URLs), destilliert Insights mit KI-Client und speichert via
    `KnowledgeManager` (`src/ai/knowledge/knowledge_manager.py`).
  - `src/ai/crewai_parallel_harvester_phase1.py` bis `..._phase4.py`:
    vierphasiger CrewAI-Parallel-Harvester (Foundation, Intelligence,
    Optimization, Production-Integration inkl. Dashboard).
  - Doku: `CREWAI_PARALLEL_HARVESTER_COMPLETE.md`,
    `CREWAI_HARVESTER_ARCHITECTURE_EXPLANATION.md`,
    `docs/manuals/knowledge_harvester_manual.md`,
    `docs/user_guides/knowledge_harvester_guide.md`,
    `LEGAL_HARVESTING_GUIDE.md`.
  - UI: `pages/harvester_dashboard.py` (Harvester Intelligence Dashboard),
    `src/dashboard/harvester_dashboard.py` (Knowledge-Harvester-Sektion),
    `harvest_ui_component.py`.
  - Research-Lab-Umfeld: `research_lab/` (`autonomous_research_lab.py`,
    `browser_use_lab.py`, `edge_deployment_lab.py`, `visual_testing_lab.py`,
    `web_automation_lab.py`, `masterschool_agent.py`, `dashboard.py`),
    `ai_research_laboratory.py`.
- Daten/Spuren: `.harvester_data/github_research/` (11 JSON-Dateien, letzte
  vom 2026-06-12), `.mission_data/harvest_*.json`, `memory/harvest_test.json`.
- Einordnung: Datenerhebung/Prototyp vorhanden; Harvester-Dashboard läuft laut
  Live-Check nicht. `Dockerfile.harvester` ist vorhanden, referenziertes
  Entry-Skript aber nicht im Repo — Legacy/zu prüfen.

### 4.3 YouTube Extractor / NoteGPT
- `hybrid-deployment/examples/youtube-transcript-clone/youtube_transcript_app.py`:
  `YouTubeTranscriptClone` (Feature-Flags für Transcript, AI-Notes,
  Zusammenfassung, Export, Multi-Language; `extract_transcript` liefert aktuell
  Demo-/Beispieldaten).
- `notegpt_clone/`: Next.js-14/React/Tailwind-Frontend-Clone (per
  WebScraperAgent generiert; `README.md` beschreibt 3 Komponenten, 5 API-
  Endpunkte, Design-Farben; gebauter `.next`-Ordner vorhanden).
- `github.com-notegpt-clone/`: weiterer NoteGPT-Clone-Stand.
- `src/ui/notegpt_chat.py`: NoteGPT-artige Chat-UI.
- YouTube-Anbindung: `auto-browser/controller/app/social/youtube.py`
  (YouTube-Data-API-v3-Client), `auto-browser/controller/app/routes/extensions.py`,
  `auto-browser/controller/tests/test_social_clients.py`;
  `swarm/agents/knowledge_connector.py` (`_fetch_youtube_transcript`, Stub auf
  `youtube-transcript-api`); `.sandbox/experiments/ocr_document_manager.py`
  (`extract_text_from_youtube`).
- Einordnung: Prototyp/Demo/Frontend-Clone; Transcript-Extraktion ist im
  Kernstück noch nicht produktiv angebunden; kein laufender Prozess bekannt.

### 4.4 Weitere Projekte
- **Taskade Clone:** `taskade-clone/` (FastAPI-Backend-Foundation, Supabase/RLS,
  FreeLLM-Anbindung laut `KNOWLEDGE_REGAL.md`).
- **Masterschool Automation:** `scripts/masterschool/` (aktive API-Pipeline
  mit Playwright-Auth), `masterschool_vision_debug.py` (lokale
  Vision-/Zustandsdiagnose + adaptives Polling), `scripts/start_masterschool_automation.py`,
  `src/automation/`, `masterschool_config.json`,
  `enhanced_masterschool_progress.json`, `pages/enhanced_masterschool_dashboard.py`,
  `comprehensive_course_extractor.py`, `real_masterschool_extractor.py`,
  `learning_journey_extractor.py`; Legacy `stable_masterschool_workflow.py` und
  `screenshot_analyzer.py` nutzen lokale Diagnose, keine hartcodierten Tokens.
  Agenten-Anbindung: `src/ai/vision_audit.py` (Screenshots nur lokal, kein
  Supabase-/Vektor-Schreiben), UI/UX-Agent + `UIUXDecisionEngine.propose_from_audit`,
  QA/Frontend/Backend-Smoke. Read-only Dashboard-Tab `Masterschool` in
  `scripts/swarm_dashboard.py` mit Datenhelfern in `scripts/masterschool/overview.py`.
- **Master Sommelier Engine (größere/ältere Variante):**
  `src/ai/master_sommelier_orchestrator.py`,
  `src/ai/sommelier_intelligence.py`,
  `src/core/sommelier_orchestrator.py`,
  `src/api/master_sommelier_api.py`,
  `pages/master_somalier_dashboard.py`,
  `pages/master_sommelier_streamlit.py`.
- **Weitere Starter/Module:** `ai_research_laboratory.py`,
  `banking_agents_demo*.py`, `Swarm-Dashboards` unter `pages/`,
  Frontend-Apps unter `ai-dashboard/`, `ai_command_center_frontend/`,
  `ai_command_center_pwa/`, `frontend/`.

---

## 5. Dashboards & Zustände

### 5.1 Aktives Dashboard
- **Swarm Control Center** — `scripts/swarm_dashboard.py`, erreichbar unter
  `http://127.0.0.1:8501` (nur lokal). Start als `nohup`-Streamlit-Prozess,
  PID in `logs/swarm/dashboard.pid`, Log `logs/swarm/dashboard.log`; kein
  eigener LaunchAgent.
- Tabs: `📊 Übersicht`, `📋 Freigaben`, `🧠 Advisor`, `🍷 Sommelier`,
  `📜 Verlauf & Logs`; Sidebar mit Status-Pills, Intervall, Reload.
- Zweck: read-only Überblick/Beratung + menschliche Freigabe-Entscheidungen.

### 5.2 Weitere Dashboards im Repo (Doku/Start-Skripte; nicht automatisch aktiv)
| Dashboard | Pfad / Start | Dokumentierter Port | Hinweis |
|---|---|---|---|
| Master Sommelier Dashboard (Legacy-UI) | `pages/master_somalier_dashboard.py` | 8501 (laut `start_dashboard.sh`/`dashboard_navigation_guide.md`) | Port kollidiert mit aktivem Swarm Control Center; ggf. anderen Port setzen |
| Banking / Hall of Agents | `pages/ai_agents.py` | 8502 | Älterer Banking-/Agenten-Überblick |
| Harvester Dashboard | `pages/harvester_dashboard.py` | 8503 | Harvester-Dateiintelligenz; nicht aktiv |
| AI Research Lab | `research_lab/dashboard.py` | 8504 | Experiment-/Lab-Übersicht |
| Supervisor Brain / Wave Monitor | `pages/supervisor_dashboard.py` | – | Live-Logs/Pattern-Analyse; Roadmap `docs/dashboard_ux_roadmap.md` (teils geplant/Coming Soon) |
| Unified Agent / Agent Hub | `pages/unified_agent_dashboard.py`, `pages/agent_hub_consolidated.py` | – | Weitere Streamlit-Oberflächen |
| Hybrid Dashboard | `pages/hybrid_dashboard.py` | – | Master Sommelier + Verdent Hybrid |
| Weitere Streamlit-Apps | `dashboard/main.py`, `dashboard/strategic_plans_dashboard.py`, `pages/ai_production_dashboard.py`, `pages/navigation_hub.py`, `pages/orchestrator_chat.py` | 8501/8502/8504 laut alten Skripten | Ports sind historisch und können sich widersprechen |
| React-Dashboard | `ai-dashboard/` (React 18, Recharts) | – | Frontend-Build vorhanden |
| Command Center Frontend | `ai_command_center_frontend/` (Svelte + Chart.js), `ai_command_center_pwa/` | 5174 laut `DASHBOARD_WORKING_FINAL.md` | Historischer Stand |
| Sommelier Frontend | `frontend/` (Next.js 14, React, Tailwind, Zustand, React Query) | – | Frontend-App |
| NoteGPT Clone | `notegpt_clone/` (Next.js 14) | – | Frontend-Clone |

**Zustands-Quellen:**
- **Wahrheit für „läuft gerade“:** Live-Check von Ports/PIDs/launchd (der
  Sommelier prüft beim Antworten `127.0.0.1:8501`, `:8502`, `:8503`, `:8504`,
  `:3001` read-only und liest `logs/swarm/dashboard.pid` sowie
  `logs/swarm/latest.json`).
- `.knowledge/dashboard_health.json` ist ein historischer Snapshot
  (Last Update 2026-03-29) und darf nicht als aktueller Zustand verkauft werden.
- `dashboard_navigation_guide.md`, `DASHBOARD_LAUNCH_GUIDE.md`,
  `start_dashboard.sh`, `start_all_dashboards.sh` sind historische Start-
  Anleitungen mit teils widersprüchlichen Ports.
- `docs/dashboard_ux_roadmap.md` markiert Features wie Auto-Healing-Status und
  Echte Live-Daten teils als geplant/Phase 2.

---

## 6. Wo der Master Sommelier lebt

### 6.1 Aktiver Sommelier-Chat im Swarm Control Center
- **Chat-Logik, Prompt, Seitenkarte, Projektwissen-Anbindung,
  Schnellfragen, Action-Whitelist, Logging:** `swarm/sommelier_chat.py`
  - `SYSTEM_PROMPT`, `PAGE_MAP`, `BASE_QUICK_QUESTIONS`,
    `build_quick_prompts(...)`, `build_state_summary(...)`,
    `build_sommelier_prompts(...)`, `run_sommelier_chat(...)`,
    `validate_action(...)`.
- **UI/Tab `🍷 Sommelier`:** `scripts/swarm_dashboard.py` (Tab-Rendering,
  Begrüßungsfenster, Schnellnavigation, Schnellfragen, Action-Buttons).
- **Projektwissen:** `docs/PROJECT_KNOWLEDGE.md` (DE) und
  `docs/PROJECT_KNOWLEDGE_EN.md` (EN); geladen über
  `swarm/project_knowledge.py` (`load_project_knowledge`,
  `build_environment_summary`), jeweils passend zur Dashboard-Sprache
  (`ui_language`). Der Sommelier-Chat führt getrennte Historien pro Sprache
  (`sommelier_messages_de`/`sommelier_messages_en`), damit beim Umschalten
  keine Antworten in der alten Sprache stehen bleiben.
- **FreeLLM-Aufruf:** `swarm/advisor.py` (`ask_free_llm`); der Sommelier-Chat
  nutzt einen Client-Timeout von 45 s, damit die FreeLLM-Fallback-Kette bei
  langsamen Providern antworten kann, bevor der Offline-Fallback greift.
- **Read-only-Grundsatz:** erlaubte Seitenaktionen nur `goto` (Tabs
  `uebersicht`, `freigaben`, `advisor`, `verlauf`) und `select_proposal`
  (nur pending); alles andere wird serverseitig verworfen. Keine Freigabe,
  Ablehnung, Ausführung oder Schreibaktion durch das LLM.
- **Verlauf/Audit:** `logs/swarm/sommelier_chat.jsonl` (gitignored).
- **Tests:** `tests/unit/test_sommelier_chat.py`.
- **Betriebsdoku:** `docs/SWARM_24_7_RUNBOOK.md`.

### 6.2 Weitere/ältere Sommelier-Komponenten (nicht der aktive Control-Center-Chat)
- Orchestrator/API: `src/ai/master_sommelier_orchestrator.py`,
  `src/api/master_sommelier_api.py`, `src/core/sommelier_orchestrator.py`.
- Intelligenz/Beratung: `src/ai/sommelier_intelligence.py`,
  `src/ai/sommelier_recommendations.py`,
  `src/ai/master_sommelier_orchestrator.py`.
- UI (Legacy): `pages/master_somalier_dashboard.py`,
  `pages/master_sommelier_streamlit.py`,
  `pages/modern_master_sommelier_streamlit.py`.
- Persona/Vision: `Soul.md`, `MASTER_SOMMELIER_PURPOSE_ANALYSIS.md`,
  `ULTIMATIVER_SOMMELIER_ANALYSE.md`, `SOMMELIER_CHAT_GUIDE.md`,
  `MASTER_SOMMELIER_ENGINE.md`.

---

## 7. Grenzen & Pflege

- Dieses Wissen ist kuratiert aus dem Repo (Stand 2026-12-18). Live-Checks
  decken nur lokale Ports/PIDs/Logs ab; Datenbankinhalte, externe Dienste
  (Supabase, Telegram, GitHub, FreeLLM-Provider) und andere Rechner werden
  nicht aktiv geprüft.
- Bei Widersprüchen gilt: Live-Check > aktueller Code > dieses Dokument >
  historische Markdown-Snapshots/Visionsdokumente.
- Der Sommelier soll keine Dateien, Pfade, Ports oder Projektnamen erfinden.
  Fehlt eine Information, sagt er das ehrlich und verweist auf die passende
  Datei/Prüfung.
- Projektwissen aktualisieren: `docs/PROJECT_KNOWLEDGE.md` und
  `docs/PROJECT_KNOWLEDGE_EN.md` bearbeiten; der Chat liest die Datei bei jeder
  neuen Frage frisch ein (kein Dashboard-Neustart nötig).
- Offline-Fallback ohne FreeLLM (`swarm/sommelier_chat.py::build_local_answer`):
  kompakte Kurzantwort plus max. 6 relevante Fakten aus den passenden
  Abschnitten, ausdrückliche Einordnung (aktiv vs. Prototyp/Vision), Zeitstempel
  und Live-Status inkl. LaunchAgent-Zustand (`launchctl`, read-only). Kein
  Roh-Dump der Wissensdatei.

---

## 8. Projekt-Bibliothek & Laufzeitpfade (Ultron)

Kuratierter Katalog für Ultron: `operator_ultron/core/project_library.json`
(Stand 2026-12-28), Action `operator_ultron/actions/project_library.py`
(automatisch geladen, Policy: `core/tool_policy.py` erlaubt `search`/`list`/
`locate`/`open`).

### 8.1 Katalog-Einträge
| ID | Art / Status | URL / Pfad | Skripte / venv |
|---|---|---|---|
| `mentor-portal` | Web, aktiv | `http://127.0.0.1:8010/`; `/chat`, `/mentor`, `/health`; Tailnet `https://macbook-air-von-johannes.tailac9062.ts.net/` und `/chat` | `operator_ultron/gateway.py`, `mentor_portal.py`; `operator_ultron/.venv`; Start `cd operator_ultron && nohup .venv/bin/python gateway.py > /tmp/ultron_gateway.log 2>&1 &` |
| `swarm-dashboard` | Web, aktiv | `http://127.0.0.1:8501`; Tailnet `https://macbook-air-von-johannes.tailac9062.ts.net:8444/` | `scripts/swarm_dashboard.py`; `venv_ai_core`; Start via `venv_ai_core/bin/streamlit run … --server.port 8501` (siehe `docs/ULTRON_OPERATOR.md`) |
| `master-sommelier-api` | Web, aktiv | `http://127.0.0.1:8000`; `/health` | `src/api/master_sommelier_api.py`, `src/api/main.py`; `venv_ai_core` |
| `freellm-proxy` | Service, aktiv | `http://127.0.0.1:3001`; Health `/api/ping` | `freellmapi/` |
| `ultron-hud` | Desktop, aktiv | – (HUD-Fenster) | `operator_ultron/main.py`, `ui.py`, `restart.sh`; `operator_ultron/.venv`; Log `/tmp/ultron.log` |
| `weinregal` | Daten, Datensatz | keine eigene Web-Seite/DB | `.sommelier_weinregal/features.json`, `orchestrator_integration.json`, `sommelier_evolution.json`, `scripts/project_inventory.py`, `KNOWLEDGE_REGAL.md` |
| `legacy-banking` | Web, Legacy | `http://127.0.0.1:8502` | `pages/ai_agents.py`; `venv_ai_core` |
| `legacy-harvester` | Web, Legacy | `http://127.0.0.1:8503` | `pages/harvester_dashboard.py`; `venv_ai_core` |
| `legacy-research-lab` | Web, Legacy | `http://127.0.0.1:8504` | `research_lab/dashboard.py`; `venv_ai_core` |
| `project-knowledge` | Doku, aktiv | – | `docs/PROJECT_KNOWLEDGE.md`, `docs/PROJECT_KNOWLEDGE_EN.md`, `swarm/project_knowledge.py`, `swarm/sommelier_chat.py`, `operator_ultron/core/project_briefing.md`, `core/context/`, `core/prompt.txt` |
| `qna-eval` | Skript, aktiv | – | `operator_ultron/scripts/qna_eval.py`, `operator_ultron/tests/`; `operator_ultron/.venv`; `cd operator_ultron && .venv/bin/python scripts/qna_eval.py --prompt-only` |
| `swarm-cycle` | Skript, aktiv | – | `scripts/run_swarm_cycle.py`, `swarm/orchestrator.py`, `data/swarm_approvals.json`, `deploy/launchd/com.sommelier.swarm.plist`; `venv_ai_core` |
| `github-repos` | Link, aktiv | `https://github.com/John4-pixel2/master-sommelier-hybrid`, `https://github.com/John4-pixel2/Ultron` | – |

### 8.2 Aktionen (`project_library`)
- `search` (Default): deterministische Keyword-Suche über ID/Name/Keywords/
  Beschreibung/Skripte; liefert Treffer inkl. URLs, Skripten, venv, Startbefehl.
- `list`: kompakte Gesamtliste aller Einträge.
- `open`: öffnet die katalogisierte `http(s)`-URL per nativem Browser
  (`actions/browser_control.py::_open_native`, eigenes Profil); `id` oder
  `query`, optional `target` (`local`, `chat`, `mentor`, `health`, `tailscale`,
  `tailscale_chat`, `project`, `ultron`). Einträge ohne URL (z. B. `weinregal`,
  `ultron-hud`) liefern einen klaren Fehler statt einer erfundenen Adresse.
- `locate`: scannt die Projektwurzel (Default `project_root` aus dem Katalog,
  optional `path`) bis Tiefe 4 nach `pyvenv.cfg` (venvs inkl. Python-Interpreter)
  und löst die Skriptpfade/venvs der Katalog-Einträge zu absoluten Pfaden und
  Existenzstatus auf; optional mit `query` filterbar.

### 8.3 Verifizierte Laufzeitpfade (2026-12-28)
- Projektwurzel: `/Users/johannesschreiber/PycharmProjects/PythonProject10`
- venvs: `operator_ultron/.venv` (Python 3.13), `venv_ai_core` (Python 3.13),
  `hotel/venv` (Python 3.14). Root `.venv` ist ein Symlink auf `venv` ohne
  `pyvenv.cfg` (leer) und wird von `locate` nicht als venv gezählt.
- Weinregal: nur JSON-Daten unter `.sommelier_weinregal/`; laut
  `project_status_check.md` keine DB/Produktivintegration – ehrlich als
  Datensatz einordnen, nicht als fertige Seite.

**Betriebsregel:** Die Bibliothek ist die einzige Quelle für katalogisierte
Projekt-URLs; neue Einträge nur mit verifizierter URL/Existenzpfad aufnehmen.
Live-Zustand („läuft gerade“) weiterhin über Ports/PIDs/launchd prüfen.

### 8.4 Einordnung Audit & Agenten-Swarm (Fakten 2026-12-28)
- **Self-Improving-Swarm** (`swarm/orchestrator.py`, `scripts/run_swarm_cycle.py`):
  stündlicher, begrenzter Lauf (max. 1 Improvement, Timeout 600 s), Vorschläge
  landen in der Freigabe-Queue (`data/swarm_approvals.json`, `mentor_code`
  ausgenommen). `swarm/agents/proposer.py` erzeugt eng begrenzte Muster-Patches
  (u. a. RLS-Migration-Drafts, Validierung, Ressourcen/UX-Templates).
- **Executor/Validator**: `swarm/agents/executor.py` sichert Dateien und rollt
  zurück, hängt bei `modify` aber Snippets an statt gezielt zu patchen;
  Smoke-Tests sind simuliert (`executor.py:148-151`). `swarm/agents/validator.py`
  führt keine echten Tests aus (`tests passed (simulated)`, Zeilen 127–134).
  Kein Klonen/venv/Install/Bootstrapping/Healthcheck, kein Git-Commit/Push.
- **Audit** (`src/core/system_audit_orchestrator.py`,
  `src/core/missing_systems_audit.py`, `src/core/automated_audit_collector.py`):
  JSON-Registry (`.system_audit_registry.json`), Existenz-/Lückenprüfung und
  Systemmetrik-Reports — Bestandsaufnahme/Monitoring, kein Projektgenerator.
- `docs/SYSTEM_CAPABILITY_REPORT.md` (2026-04-01, „Production Ready“) ist ein
  historischer/teils visionärer Report und kein Beleg für echte Ausführung.
- **Fazit**: Für Projekt-Setup/Realisierung mit echten Ergebnissen ist der
  M1-Pfad maßgeblich (`actions/repo_bootstrap.py` + Agent-Loop in `main.py` +
  `core/agent_memory.py` mit AgentRun/Playbook/echten Tool-Observations).
  Swarm/Audit können als Analyse-/Vorschlags-Zulieferer dienen; echte
  Testvalidierung fehlt dort noch.
- **Abgleich mit Master Sommelier (2026-12-28)**: Katalog/Ports/venvs/Weinregal
  als konsistent bestätigt; keine eigenständige Projekt-Realisierung durch den
  Swarm (nur Vorschläge/Analyse).

### 8.5 Ultron Bildanalyse & Upload-Routing (2026-12-29)
- `operator_ultron/core/vision.py` analysiert hochgeladene Bilder lokal auf
  macOS: Apple Vision (PyObjC; OCR `de-DE`/`en-US` inkl. Bounding-Boxes,
  Szenen-Klassifikation, Gesichter), Fallback Tesseract (nur installierte
  Sprachdaten) und Pillow (Metadaten, dominante Farben mit deutschen Namen,
  Farbstil/Theme, Akzentfarben, Layout aus OCR-Boxes: ein-/mehrspaltig,
  Ausrichtung, Textbereiche). Ergebnis: Bildname, Maße/Format/Größe,
  Klassifikation, Gesichterzahl, Farben, Farbstil/Akzente, Layout, OCR-Text;
  Cache pro Pfad+mtime+Größe+Action. Kein bezahlter Key nötig; Gemini nur
  optional (`gemini_api_key`), sonst klare Meldung.
- Ablauf: `[FILE_UPLOADED]`-Events aus dem HUD werden in `main.py`
  deterministisch quittiert (`_format_file_upload_ack`) und nicht mehr als
  Projektfrage an `sommelier_ask` missroutet. Bildfragen erkennen die Datei
  über `_image_path_or_none`/`_mentions_image_question`, injizieren die lokale
  Analyse als Faktenblock in den System-Prompt und bieten `file_processor`
  (`action=describe|ocr|style|colors`, `style`/`colors` ohne OCR-Volltext)
  über Intent-Hints, Followup-Tools und Prompt/Briefing an; Farb-/Design-/
  Stil-/Layout-Fragen werden über `_IMAGE_QUESTION_HINTS` erkannt. Der Prompt
  verlangt, nur gemessene Layout-/Stil-Fakten zu nennen (keine erfundenen
  Spalten/UI-Elemente). Für die Runde werden `file_processor` und
  `screen_process` aus den Tool-Declarations entfernt; ein `screen_process`-
  oder `file_processor`-Call wird mit den bereits injizierten Bildfakten
  beantwortet (kein Screen-Capture).
  iCloud-Platzhalter (`SF_DATALESS`) bzw. nicht lesbare Dateien
  (`[Errno 81] Need authenticator`) beantwortet `_format_vision_failure_reply`
  deterministisch ohne LLM: Dateiname, Grund, Hinweis auf iCloud-Download im
  Finder bzw. Speichern außerhalb iCloud (Downloads/Pictures) oder Export/Kopie
  in einen normalen Ordner statt „bitte erneut hochladen“. TTS hat gestufte
  Timeouts: `main.py` berechnet das
  Limit aus der Textlänge (15–60 s), `core/tts.py` begrenzt EdgeTTS pro Chunk
  auf 8 s und den lokalen pyttsx3-Fallback auf 10–30 s. Details:
  `docs/ULTRON_OPERATOR.md`, Abschnitt „Bildanalyse im HUD“.
- Dateien: `operator_ultron/core/vision.py`,
  `operator_ultron/actions/file_processor.py`, `operator_ultron/main.py`,
  `operator_ultron/core/prompt.txt`, `operator_ultron/core/project_briefing.md`,
  `operator_ultron/tests/test_vision.py` (26 Tests).
- Robustheit: `file_processor`-Aufrufe mit bloßem Dateinamen werden auf
  `ui.current_file` aufgelöst; bereits injizierte Bildfakten werden ohne
  erneuten Tool-Call genutzt; TTS hat Timeouts (20 s Pre-Action, 15–60 s
  Antwort); nicht lesbare Dateien (z. B. `[Errno 81] Need authenticator`) und
  iCloud-Platzhalter (`SF_DATALESS`: Inhalt nicht lokal, z. B. CloudDocs
  `Quota exceeded`) melden eine klare Ursache statt eines falschen
  Engine-Hinweises.
- Grenzen: Screenshots/Texte/Dokumente werden gut erkannt, generische
  Foto-Captions bleiben grob; ohne lokale Engine nur Metadaten/Farben plus
  Hinweis. Ollama-Vision (`qwen3.5:2b`) scheitert im MLX-Runner,
  FreeLLMAPI-Vision lieferte HTTP 429.
- Verifikation (2026-12-29): Gesamtsuite 171 Tests grün (`test_timers` ist
  sporadisch timing-flaky, separates/erneutes Ausführen grün),
  `tests.test_vision` 26/26, `qna_eval.py --prompt-only` 100 % (10/10),
  `git diff --check`/`py_compile` sauber; Realtest `url_test_171132.png`
  lieferte OCR/Klassifikation/Farben; der macOS-geschützte Screenshot
  `screenshot_2024-11-28_23-18-49.png` wird korrekt als nicht lesbar gemeldet.

### 8.6 Ultron: Decision Council, Developer Agency & echte Swarm-Worker (2026-12-30)
- **`decision_council`** (`operator_ultron/actions/decision_council.py`):
  echtes paralleles Experten-Review für Design-, Architektur- und
  Trade-off-Fragen. Standardrollen `architecture`, `ux`, `security`,
  `delivery` (optional `qa`, max. 5); jede Rolle ruft ein echtes LLM
  (FreeLLM, Fallback Gemini/Unified) mit Auszug aus Projektwissen/Briefing
  auf. Ergebnis: strukturierte Pro/Contra/Risiken/offene Fragen plus
  Moderator-Synthese; ohne erreichbares LLM ehrliche Fehlermeldung statt
  erfundener Empfehlung. Read-only (keine Schreibzugriffe auf Disk/Supabase/
  Vektor-Memory), Policy `ALLOW` in `core/tool_policy.py`, Routing in
  `core/prompt.txt` + `core/project_briefing.md`; Tests
  `operator_ultron/tests/test_decision_council.py`.
- **`agency_delegate`** (`operator_ultron/actions/agency_delegate.py`): echte
  Delegation an Entwickler-Agentur-Rollen (`architect`, `backend_dev`,
  `frontend_dev`, `tester`, `security`, `devops`, `healer`, `analyst`,
  `optimizer`, `terminal_operator`, `ide_integrator`). `mode=analyze`
  (Default) ist read-only (bis 5 Rollen bzw. `team` =
  architect/backend_dev/frontend_dev/tester/security, optional `repo_path`/
  `files`) und Policy `ALLOW`. `mode=execute` arbeitet mit einer Rolle,
  benötigt existierendes `repo_path`, ist HUD-confirm-gated
  (Policy `CONFIRM` in `core/tool_policy.py`), schreibt max. 5 Dateien
  (Default 3), blockt
  Secrets/Logs/`.git`/venvs/Path-Traversal, prüft Python-Syntax und führt
  einen expliziten `verify_command` ohne Shell aus; bis zu 2
  Reparaturversuche (Default 1) aus echten Fehlern. Jeder Call zentral
  hash-verkettet auditiert; Tests `operator_ultron/tests/test_agency_delegate.py`.
- **Echte Swarm-Worker** (`src/ai/swarm/swarm_worker.py`,
  `src/ai/swarm/swarm_coordinator.py`,
  `src/ai/commands/enhanced_swarm_command.py`): Der Root-`/swarm`-Pfad
  (`POST /api/swarm/execute` → `execute_swarm_command`) führt die Rollen
  `learning`, `technical`, `validation`, `integration` parallel aus. Jeder
  Worker liest echte, nicht sensible Repo-Dateien (Secrets/Logs/venvs
  blockiert, max. 6 Dateien), kann optional einen expliziten
  `verify_command` als argv ohne Shell ausführen und nutzt ein echtes LLM
  (`UnifiedLLMClient`, Simulation abgelehnt, Fallback Ollama). Ergebnisse
  liefern echte Evidenz, Confidence/Quality und JSON-Struktur; bei LLM-Fehler
  `success=False` mit Fehler statt simuliertem Erfolg. Die Worker sind
  read-only Analyse-/Empfehlungs-Worker und schreiben keine Dateien;
  `recommended_changes` sind Vorschläge. Der Coordinator
  aggregiert nur echte Worker-Ergebnisse (echte `overall_success`/Qualität,
  keine „Solution implemented“-Texte); die Ultron-Action `sommelier_swarm`
  bleibt HUD-bestätigungspflichtig. Zu unterscheiden vom stündlichen
  Self-Improving-Swarm in 8.4 (dort bleiben Executor-/Validator-Smoke-Tests
  simuliert). Tests `tests/unit/test_swarm_real_workers.py`.
