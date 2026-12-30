# 🍷 Project Knowledge for the Master Sommelier (EN)

**Status:** 2026-12-29
**Purpose:** Curated, fact-based project map for mentor questions to the
Master Sommelier chat in the Swarm Control Center. Live states (ports, PIDs,
latest logs) are additionally checked read-only at the start of every answer.
The repo files named here are the source of truth; historical documents are
marked as such.

**Project root:** `/Users/johannesschreiber/PycharmProjects/PythonProject10`  
**Git branch:** `ai-testing-experiment`  
**Git remote:** `origin` → `https://github.com/John4-pixel2/master-sommelier-hybrid.git`

---

## 1. Techstack & technologies

| Area | Technologies | Evidence / paths |
|---|---|---|
| Language / runtime | Python 3.13 (main project), Node.js (FreeLLM proxy, frontends) | `requirements.txt`, `pyproject.toml`, `venv_ai_core/`, `freellmapi/package.json` |
| Backend / API | FastAPI, Uvicorn, Pydantic; Flask/web server in parts | `src/api/main.py`, `src/api/master_sommelier_api.py`, `src/main.py`, `src/web_server.py`, `integration/hybrid_api.py` |
| UI / dashboards | Streamlit; React + TypeScript; Svelte + Chart.js; Next.js 14 + Tailwind; PWA | `scripts/swarm_dashboard.py`, `pages/`, `ai-dashboard/`, `ai_command_center_frontend/`, `frontend/`, `notegpt_clone/`, `ai_command_center_pwa/` |
| Data | Supabase (PostgreSQL + RLS), SQLAlchemy, Redis (Compose), Weaviate (vector DB, Compose) | `supabase/`, `src/core/supabase_client.py`, `core/supabase_client.py`, `RLS_AUDIT.md`, `docker-compose.master_sommelier.yml`, `docker-compose.production.yml`, `docker-compose.yml` |
| LLM / AI | Local FreeLLM proxy (OpenAI-compatible, `127.0.0.1:3001`), Groq/Qwen clients, UnifiedLLMClient with fallback/simulation, CrewAI (optional env) | `freellmapi/`, `src/ai/freellmapi_client.py`, `src/ai/unified_llm_client.py`, `src/ai/agent_factory.py`, `src/ai/grok_interface_clean.py`, `src/ai/qwen_interface.py`, `src/ai/crewai_parallel_harvester_phase*.py` |
| Automation | launchd (FreeLLM always-on, hourly Swarm), Playwright, aiohttp/httpx, pytest | `deploy/launchd/`, `scripts/run_swarm_cycle.py`, `scripts/start_masterschool_automation.py`, `tests/` |
| Operations | Docker / docker-compose, JSON/JSONL logs, lockfiles, Git | `Dockerfile*`, `docker-compose*.yml`, `logs/swarm/`, `logs/freellm/` |

**Important:** Many components exist in parallel as prototypes, legacy code or
vision. Active states are determined by live checks (ports/PIDs/launchd), not
old Markdown reports.

---

## 2. Architecture

### 2.1 AQUAL / Self-Evolving Platform (`ARCHITECTURE.md`)
Five layers:
1. **Nervous System (Monitoring):** `SupervisorLoop`
   (`src/ai/enhanced_supervisor_loop.py`), `ComplexityAnalyzer`
   (`tools/complexity_analyzer.py`), `CodeDuplicationDetector`
   (`tools/code_duplication_detector.py`).
2. **Immune System (Response):** `AutoRefactorer`
   (`src/ai/auto_refactorer.py`), `SmartHealer` (`src/ai/smart_healer.py`).
3. **Workforce (Execution):** `Konstrukteur` (`src/ai/konstrukteur.py`) —
   sandbox `.sandbox/`, code generation, syntax/test validation, promotion.
4. **Intelligence (AI Agents):** `AgentFactory`
   (`src/ai/agent_factory.py`), `TriageAgent` (`src/ai/triage_agent.py`),
   `DeveloperAI` (`src/ai/developer_ai.py`).
5. **Memory (Knowledge):** `KnowledgeManager`
   (`src/ai/knowledge/knowledge_manager.py`, `knowledge_base.json`).

Autonomous loop: **Monitor → Detect → Plan → Fix → Verify → Learn**.

### 2.2 Agent Factory (`src/ai/agent_factory.py`)
- `AgentFactory` manages LLM clients and instantiates agents.
- Configured clients with priority: **Groq** via `GrokAPIClient`
  (`src/ai/grok_interface_clean.py`, model `llama-3.3-70b-versatile`) and
  **Qwen** via `QwenAPIClient` (`src/ai/qwen_interface.py`, model `qwen-max`);
  simulation fallback when keys are missing.
- Includes `ResourceManager` (rate limits), `CircuitBreaker`, `RequestQueue`,
  `ttl_cache`, `FallbackClient`; `create_agents()` creates agents.
- `src/ai/unified_llm_client.py` uses provider chain Groq → FreeLLM API →
  simulation; used by the Swarm runner among others.

### 2.3 Zero Pain / Auto-Healing
- Entry: `zero_pain_development.py` checks/heals critical files and runs
  commands with auto-healing.
- Core: `src/core/auto_healing_system.py` with `AutoHealingSystem` and
  `ZeroPainDevelopment.execute_with_auto_healing(...)`; detects syntax/import/
  runtime errors, applies fix patterns, validates.
- Additional building blocks: `tools/northstar_mission.py` (Zero Pain mission),
  `src/ai/smart_healer.py` (resilience wrapper), tests under
  `tests/test_zero_pain_development.py`, `tests/unit/core/test_zero_pain_warnings.py`.
- Classification: older/experimental auto-healing layer; do not confuse it with
  the current 24/7 Swarm LaunchAgent.

### 2.4 Active 24/7 Self-Improving Swarm (`docs/SWARM_24_7_RUNBOOK.md`)
- LaunchAgents: `com.sommelier.freellm` (always-on, KeepAlive) and
  `com.sommelier.swarm` (StartInterval 3600 s); templates under
  `deploy/launchd/`.
- Runner `scripts/run_swarm_cycle.py`: lockfile `logs/swarm/run.lock`,
  FreeLLM ping `/api/ping`, approvals from `data/swarm_approvals.json`, one
  `SelfImprovingSwarm.run_improvement_cycle()` (timeout 600 s), optional
  FreeLLM advisory, JSON logs in `logs/swarm/`.
- Orchestrator `swarm/orchestrator.py` (`SelfImprovingSwarm`): 6-agent loop
  Observer → Analyst → Proposer → Validator → Executor → Librarian plus
  Learning-Agent (`swarm/agents/`).
- Read-only advisory: `swarm/advisor.py` (FreeLLM, history
  `logs/swarm/advisor_history.jsonl`), `swarm/sommelier_chat.py` (chat guide,
  history `logs/swarm/sommelier_chat.jsonl`).
- Approval queue: `data/swarm_approvals.json` via `swarm/approvals.py`
  (lock + atomic writes); `logs/swarm/latest.json` is a derived read model.
  No auto-commit/push, no approval by the LLM; RLS migrations are never applied
  to the DB automatically, only manually after staging verification (see 3.1).
- Additional modules: `swarm/command_parser.py` (/swarm natural language),
  `swarm/qna_simulator.py`, `swarm/metrics_dashboard.py`,
  `swarm/parallel_executor.py`.

### 2.5 Further architecture sources
- `docs/ARCHITECTURE.md`: target architecture with FastAPI API gateway, auth/
  data/admin routers, workflow engine, Mission Control, PostgreSQL/Redis/
  Elasticsearch, React web app/CLI — partly target vision, not a 1:1 live
  inventory.
- `SYSTEM_INTEGRATION_VISION.md`: integration vision with closed loops
  (Strategic Intelligence, Operational Execution, Knowledge Evolution via
  Harvester, Zero-Pain Healing, QA) and Evolution Goals — blueprint/vision.
- `MASTER_SOMMELIER_PURPOSE_ANALYSIS.md`, `ULTIMATIVER_SOMMELIER_ANALYSE.md`,
  `Soul.md`: persona, role and strategy context of the Master Sommelier.
- `KNOWLEDGE_REGAL.md`: project/capability overview (as of 2026-12-12,
  historical snapshot).

---

## 3. Connections & integrations

| Connection | Details | Paths / check |
|---|---|---|
| FreeLLM proxy | Local OpenAI-compatible proxy at `http://127.0.0.1:3001`, health `/api/ping`; LaunchAgent `com.sommelier.freellm` | `freellmapi/`, `docs/FREELLMAPI_SETUP.md`, `src/ai/freellmapi_client.py`, `swarm/advisor.py` (`ask_free_llm`), `deploy/launchd/com.sommelier.freellm.plist` |
| Swarm scheduler | launchd `com.sommelier.swarm`, interval 3600 s; lockfile prevents parallel runs | `deploy/launchd/com.sommelier.swarm.plist`, `scripts/run_swarm_cycle.py`, `logs/swarm/` |
| Supabase / PostgreSQL | Client, migrations and RLS audit; live DB is not queried by the chat | `src/core/supabase_client.py`, `core/supabase_client.py`, `supabase/migrations/`, `RLS_AUDIT.md`; keys only via `.env` (never output) |
| GitHub | Git remote `origin`; integrations for webhooks/PR QA, Master Sommelier tool and GitHub Models | `.git/config`, `github_integration.py`, `github_tool/master_somalier/`, `hybrid-deployment/github-models-integration/github_models_client.py`, `github_integration_examples/` |
| Telegram | Sommelier bots (older/newer variants), token via `TELEGRAM_BOT_TOKEN` in `.env` | `bots/telegram_sommelier.py`, `bots/telegram_sommelier_v2.py`, `bots/advanced_sommelier_bot.py`, `docs/TELEGRAM_BOT_MANUAL.md` |
| Verdent / Hybrid | Bridge Master Sommelier ↔ Verdent AI, optional FastAPI hybrid API | `integration/master_sommelier_verdant_bridge.py`, `integration/hybrid_api.py`, `services/verdant_gateway.py` |
| Browser / Social | Auto-browser controller with YouTube Data API client, Veo3/Reddit research; Playwright automation | `auto-browser/controller/app/social/youtube.py`, `auto-browser/controller/app/integrations/veo3_and_research.py`, `scripts/start_masterschool_automation.py` |
| Weaviate / Redis | Docker Compose services (Weaviate in `docker-compose.yml`; Redis in `docker-compose.master_sommelier.yml` and `docker-compose.production.yml`) | `docker-compose*.yml` |
| Third-party integrations | Cloned/bundled integrations (Open Notebook, Activepieces) | `integrations/open-notebook/`, `integrations/activepieces/`, `integrations/existing_systems_integration.py`, `integrations/hermes_memory_bridge.py` |

**Operational rule:** Never output API keys or token values from `.env` in the
chat; only name variable names and configuration paths.

### 3.1 Supabase RLS, schema drift & approvals (status 2026-12-30)

- **Schema drift (not present live):** `cognitive_insights`, `problem_patterns`,
  `solution_strategies`, `agent_learning` (definitions in
  `swarm/agents/supabase_cognitive_integration.py`, `deploy_schema_via_api.py`)
  and `code_embeddings` (definition + RLS in `rag_schema_hardened.sql`, code in
  `src/rag/supabase_code_rag.py`) are not exposed in the live project
  `ffzmgcajavqkmhizgqzq`. Do not create them prematurely: check active code
  usage per table first; only for real usage propose a schema migration +
  RLS/policy after staging verification, otherwise document as legacy.
- **RLS approvals:** The swarm only creates migration suggestions/files under
  `supabase/migrations/enable_rls_<table>.sql`; it **never** applies them
  automatically and approves nothing. Approval/execution remain manual in the
  dashboard (HUD confirm gate). Before approval: check
  `pg_class.relrowsecurity` and `pg_policies` in staging, clarify real client
  usage (`anon`/`authenticated` vs `service_role`), then test in staging; one
  proposal = one clear, verified change.
- **`domain_facts` (2026-12-30):** Five RLS proposals are `executed` (= local
  migration files, DB application not verified). Direct `anon` access to
  `domain_facts` returns `[]`, `service_role` sees 2733 rows; **however** the
  `search_domain_facts` RPC returns rows including `fact_text` with the `anon`
  key. Table-level RLS alone is not enough: review RPC grants/`SECURITY
  DEFINER` and revoke/restrict `anon` execute. Details: `RLS_AUDIT.md`
  ("Verification Update — 2026-12-30") and `docs/SWARM_24_7_RUNBOOK.md`.
- **Staging access:** Only `ffz...` is reachable (labeled PRODUCTION in
  `scripts/secure_exec_sql_setup.sql`); `qfl...` does not resolve via DNS. No
  staging credentials/DB access in the workspace — therefore no DB change
  without a confirmed staging project.

---

## 4. Projects

### 4.1 Banking (North Star)
- Goal: AI-powered banking app with Swarm, auth and RLS integration.
- Core: `src/core/banking_system.py` (`BankingSystem`), `src/core/banking_api.py`,
  `banking_ai_mvp_final.py`, `banking_app_with_swarm.py`,
  `banking_auth_demo.py`, `banking_pattern_integration.py`.
- Agents/security: `banking_agents_integration_summary.md` (security,
  customer service, operations agents), `banking_agents_deployment_guide.md`,
  `banking_*_agent_prompt.txt`.
- UI/Docker: `pages/ai_agents.py` (Hall of Agents / Banking dashboard),
  `Dockerfile.banking` (entrypoint references a missing path — treat as
  legacy/to verify).
- Classification: active core project; parts prototype/demo. Live state not
  automatically verified.

### 4.2 GitHub Harvester / Knowledge Harvester ("Harvester Lab")
- There is no single module named exactly "GitHub Harvester Lab"; the
  Harvester components are:
  - `src/ai/knowledge/harvester.py`: `HarvesterAgent` loads URLs (including
    GitHub raw URLs), distills insights with an AI client and stores via
    `KnowledgeManager` (`src/ai/knowledge/knowledge_manager.py`).
  - `src/ai/crewai_parallel_harvester_phase1.py` to `..._phase4.py`:
    four-phase CrewAI parallel harvester (foundation, intelligence,
    optimization, production integration incl. dashboard).
  - Docs: `CREWAI_PARALLEL_HARVESTER_COMPLETE.md`,
    `CREWAI_HARVESTER_ARCHITECTURE_EXPLANATION.md`,
    `docs/manuals/knowledge_harvester_manual.md`,
    `docs/user_guides/knowledge_harvester_guide.md`,
    `LEGAL_HARVESTING_GUIDE.md`.
  - UI: `pages/harvester_dashboard.py` (Harvester Intelligence Dashboard),
    `src/dashboard/harvester_dashboard.py` (Knowledge Harvester section),
    `harvest_ui_component.py`.
  - Research Lab environment: `research_lab/` (`autonomous_research_lab.py`,
    `browser_use_lab.py`, `edge_deployment_lab.py`, `visual_testing_lab.py`,
    `web_automation_lab.py`, `masterschool_agent.py`, `dashboard.py`),
    `ai_research_laboratory.py`.
- Data/traces: `.harvester_data/github_research/` (11 JSON files, latest from
  2026-06-12), `.mission_data/harvest_*.json`, `memory/harvest_test.json`.
- Classification: data collection/prototype exists; Harvester dashboard is not
  running according to live check. `Dockerfile.harvester` exists, but the
  referenced entry script is not in the repo — legacy/to verify.

### 4.3 YouTube Extractor / NoteGPT
- `hybrid-deployment/examples/youtube-transcript-clone/youtube_transcript_app.py`:
  `YouTubeTranscriptClone` (feature flags for transcript, AI notes, summary,
  export, multi-language; `extract_transcript` currently returns demo data).
- `notegpt_clone/`: Next.js 14/React/Tailwind frontend clone (generated by
  WebScraperAgent; `README.md` describes 3 components, 5 API endpoints, design
  colors; built `.next` folder present).
- `github.com-notegpt-clone/`: another NoteGPT clone state.
- `src/ui/notegpt_chat.py`: NoteGPT-like chat UI.
- YouTube connection: `auto-browser/controller/app/social/youtube.py`
  (YouTube Data API v3 client),
  `auto-browser/controller/app/routes/extensions.py`,
  `auto-browser/controller/tests/test_social_clients.py`;
  `swarm/agents/knowledge_connector.py` (`_fetch_youtube_transcript`, stub on
  `youtube-transcript-api`); `.sandbox/experiments/ocr_document_manager.py`
  (`extract_text_from_youtube`).
- Classification: prototype/demo/frontend clone; transcript extraction is not
  yet productively connected in the core piece; no running process known.

### 4.4 Further projects
- **Taskade Clone:** `taskade-clone/` (FastAPI backend foundation, Supabase/RLS,
  FreeLLM integration per `KNOWLEDGE_REGAL.md`).
- **Masterschool Automation:** `scripts/masterschool/` (active API pipeline
  with Playwright auth), `masterschool_vision_debug.py` (local vision/state
  diagnostics + adaptive polling), `scripts/start_masterschool_automation.py`,
  `src/automation/`, `masterschool_config.json`,
  `enhanced_masterschool_progress.json`, `pages/enhanced_masterschool_dashboard.py`,
  `comprehensive_course_extractor.py`, `real_masterschool_extractor.py`,
  `learning_journey_extractor.py`; legacy `stable_masterschool_workflow.py` and
  `screenshot_analyzer.py` use local diagnostics, no hardcoded tokens.
  Agent integration: `src/ai/vision_audit.py` (screenshots local only, no
  Supabase/vector writes), UI/UX agent + `UIUXDecisionEngine.propose_from_audit`,
  QA/frontend/backend smoke. Read-only dashboard tab `Masterschool` in
  `scripts/swarm_dashboard.py` with data helpers in `scripts/masterschool/overview.py`.
- **Master Sommelier Engine (larger/older variant):**
  `src/ai/master_sommelier_orchestrator.py`,
  `src/ai/sommelier_intelligence.py`,
  `src/core/sommelier_orchestrator.py`,
  `src/api/master_sommelier_api.py`,
  `pages/master_somalier_dashboard.py`,
  `pages/master_sommelier_streamlit.py`.
- **Further starters/modules:** `ai_research_laboratory.py`,
  `banking_agents_demo*.py`, Swarm dashboards under `pages/`,
  frontend apps under `ai-dashboard/`, `ai_command_center_frontend/`,
  `ai_command_center_pwa/`, `frontend/`.

---

## 5. Dashboards & states

### 5.1 Active dashboard
- **Swarm Control Center** — `scripts/swarm_dashboard.py`, reachable at
  `http://127.0.0.1:8501` (local only). Started as a `nohup` Streamlit
  process, PID in `logs/swarm/dashboard.pid`, log `logs/swarm/dashboard.log`;
  no dedicated LaunchAgent.
- Tabs: `📊 Overview`, `📋 Approvals`, `🧠 Advisor`, `🍷 Sommelier`,
  `📜 History & Logs`, plus read-only `Masterschool`; sidebar with status
  pills, interval, reload.
- Purpose: read-only overview/advisory + human approval decisions.
- DE/EN language switch in the header; static UI, current chat history,
  quick questions, offline fallback, environment status and Masterschool
  overview are localized.

### 5.2 Further dashboards in the repo (docs/start scripts; not automatically active)
| Dashboard | Path / start | Documented port | Note |
|---|---|---|---|
| Master Sommelier Dashboard (legacy UI) | `pages/master_somalier_dashboard.py` | 8501 (per `start_dashboard.sh`/`dashboard_navigation_guide.md`) | Port collides with active Swarm Control Center; use another port if needed |
| Banking / Hall of Agents | `pages/ai_agents.py` | 8502 | Older banking/agent overview |
| Harvester Dashboard | `pages/harvester_dashboard.py` | 8503 | Harvester file intelligence; not active |
| AI Research Lab | `research_lab/dashboard.py` | 8504 | Experiment/lab overview |
| Supervisor Brain / Wave Monitor | `pages/supervisor_dashboard.py` | – | Live logs/pattern analysis; roadmap `docs/dashboard_ux_roadmap.md` (partly planned/Coming Soon) |
| Unified Agent / Agent Hub | `pages/unified_agent_dashboard.py`, `pages/agent_hub_consolidated.py` | – | Further Streamlit surfaces |
| Hybrid Dashboard | `pages/hybrid_dashboard.py` | – | Master Sommelier + Verdent hybrid |
| Further Streamlit apps | `dashboard/main.py`, `dashboard/strategic_plans_dashboard.py`, `pages/ai_production_dashboard.py`, `pages/navigation_hub.py`, `pages/orchestrator_chat.py` | 8501/8502/8504 per old scripts | Ports are historical and may conflict |
| React dashboard | `ai-dashboard/` (React 18, Recharts) | – | Frontend build present |
| Command Center Frontend | `ai_command_center_frontend/` (Svelte + Chart.js), `ai_command_center_pwa/` | 5174 per `DASHBOARD_WORKING_FINAL.md` | Historical state |
| Sommelier Frontend | `frontend/` (Next.js 14, React, Tailwind, Zustand, React Query) | – | Frontend app |
| NoteGPT Clone | `notegpt_clone/` (Next.js 14) | – | Frontend clone |

**State sources:**
- **Truth for "currently running":** live check of ports/PIDs/launchd (the
  Sommelier checks `127.0.0.1:8501`, `:8502`, `:8503`, `:8504`, `:3001`
  read-only while answering and reads `logs/swarm/dashboard.pid` and
  `logs/swarm/latest.json`).
- `.knowledge/dashboard_health.json` is a historical snapshot (last update
  2026-03-29) and must not be presented as current state.
- `dashboard_navigation_guide.md`, `DASHBOARD_LAUNCH_GUIDE.md`,
  `start_dashboard.sh`, `start_all_dashboards.sh` are historical start guides
  with partly conflicting ports.
- `docs/dashboard_ux_roadmap.md` marks features such as auto-healing status and
  real live data as partly planned/phase 2.

---

## 6. Where the Master Sommelier lives

### 6.1 Active Sommelier chat in the Swarm Control Center
- **Chat logic, prompt, page map, project knowledge integration, quick
  questions, action whitelist, logging:** `swarm/sommelier_chat.py`
  - `SYSTEM_PROMPT`, `PAGE_MAP`, `BASE_QUICK_QUESTIONS`,
    `build_quick_prompts(...)`, `build_state_summary(...)`,
    `build_sommelier_prompts(...)`, `run_sommelier_chat(...)`,
    `validate_action(...)`.
- **UI/tab `🍷 Sommelier`:** `scripts/swarm_dashboard.py` (tab rendering,
  welcome panel, quick navigation, quick questions, action buttons).
- **Project knowledge:** `docs/PROJECT_KNOWLEDGE.md` (DE) and
  `docs/PROJECT_KNOWLEDGE_EN.md` (EN), loaded via `swarm/project_knowledge.py`
  (`load_project_knowledge`, `build_environment_summary`).
- **FreeLLM call:** `swarm/advisor.py` (`ask_free_llm`); the Sommelier chat uses
  a 45 s client timeout so the FreeLLM fallback chain can answer on slow
  providers before the offline fallback kicks in.
- **Read-only principle:** allowed page actions are only `goto` (tabs
  `uebersicht`, `freigaben`, `advisor`, `verlauf`) and `select_proposal`
  (pending only); everything else is discarded server-side. No approval,
  rejection, execution or write action by the LLM.
- **History/audit:** `logs/swarm/sommelier_chat.jsonl` (gitignored).
- **Tests:** `tests/unit/test_sommelier_chat.py`.
- **Operations docs:** `docs/SWARM_24_7_RUNBOOK.md`.

### 6.2 Further/older Sommelier components (not the active Control-Center chat)
- Orchestrator/API: `src/ai/master_sommelier_orchestrator.py`,
  `src/api/master_sommelier_api.py`, `src/core/sommelier_orchestrator.py`.
- Intelligence/advisory: `src/ai/sommelier_intelligence.py`,
  `src/ai/sommelier_recommendations.py`,
  `src/ai/master_sommelier_orchestrator.py`.
- UI (legacy): `pages/master_somalier_dashboard.py`,
  `pages/master_sommelier_streamlit.py`,
  `pages/modern_master_sommelier_streamlit.py`.
- Persona/vision: `Soul.md`, `MASTER_SOMMELIER_PURPOSE_ANALYSIS.md`,
  `ULTIMATIVER_SOMMELIER_ANALYSE.md`, `SOMMELIER_CHAT_GUIDE.md`,
  `MASTER_SOMMELIER_ENGINE.md`.

---

## 7. Limits & maintenance

- This knowledge is curated from the repo (status 2026-12-29). Live checks only
  cover local ports/PIDs/logs; database contents, external services (Supabase,
  Telegram, GitHub, FreeLLM providers) and other machines are not actively
  checked.
- On contradictions: live check > current code > this document > historical
  Markdown snapshots/vision documents.
- The Sommelier must not invent files, paths, ports or project names. If
  information is missing, say so honestly and point to the suitable file/check.
- Update project knowledge: edit `docs/PROJECT_KNOWLEDGE.md` and
  `docs/PROJECT_KNOWLEDGE_EN.md`; the chat reads the file fresh for every new
  question (no dashboard restart needed).
- Offline fallback without FreeLLM (`swarm/sommelier_chat.py::build_local_answer`):
  compact short answer plus max. 6 relevant facts from the matching sections,
  explicit classification (active vs. prototype/vision), timestamp and live
  status incl. LaunchAgent state (`launchctl`, read-only). No raw dump of the
  knowledge file.

---

## 8. Project library & runtime paths (Ultron)

Curated catalog for Ultron: `operator_ultron/core/project_library.json`
(status 2026-12-28), action `operator_ultron/actions/project_library.py`
(auto-loaded, policy: `core/tool_policy.py` allows `search`/`list`/`locate`/
`open`).

### 8.1 Catalog entries
| ID | Type / status | URL / path | Scripts / venv |
|---|---|---|---|
| `mentor-portal` | Web, active | `http://127.0.0.1:8010/`; `/chat`, `/mentor`, `/health`; tailnet `https://macbook-air-von-johannes.tailac9062.ts.net/` and `/chat` | `operator_ultron/gateway.py`, `mentor_portal.py`; `operator_ultron/.venv`; start `cd operator_ultron && nohup .venv/bin/python gateway.py > /tmp/ultron_gateway.log 2>&1 &` |
| `swarm-dashboard` | Web, active | `http://127.0.0.1:8501`; tailnet `https://macbook-air-von-johannes.tailac9062.ts.net:8444/` | `scripts/swarm_dashboard.py`; `venv_ai_core`; start via `venv_ai_core/bin/streamlit run … --server.port 8501` (see `docs/ULTRON_OPERATOR.md`) |
| `master-sommelier-api` | Web, active | `http://127.0.0.1:8000`; `/health` | `src/api/master_sommelier_api.py`, `src/api/main.py`; `venv_ai_core` |
| `freellm-proxy` | Service, active | `http://127.0.0.1:3001`; health `/api/ping` | `freellmapi/` |
| `ultron-hud` | Desktop, active | – (HUD window) | `operator_ultron/main.py`, `ui.py`, `restart.sh`; `operator_ultron/.venv`; log `/tmp/ultron.log` |
| `weinregal` | Data, dataset | no separate web page/DB | `.sommelier_weinregal/features.json`, `orchestrator_integration.json`, `sommelier_evolution.json`, `scripts/project_inventory.py`, `KNOWLEDGE_REGAL.md` |
| `legacy-banking` | Web, legacy | `http://127.0.0.1:8502` | `pages/ai_agents.py`; `venv_ai_core` |
| `legacy-harvester` | Web, legacy | `http://127.0.0.1:8503` | `pages/harvester_dashboard.py`; `venv_ai_core` |
| `legacy-research-lab` | Web, legacy | `http://127.0.0.1:8504` | `research_lab/dashboard.py`; `venv_ai_core` |
| `project-knowledge` | Docs, active | – | `docs/PROJECT_KNOWLEDGE.md`, `docs/PROJECT_KNOWLEDGE_EN.md`, `swarm/project_knowledge.py`, `swarm/sommelier_chat.py`, `operator_ultron/core/project_briefing.md`, `core/context/`, `core/prompt.txt` |
| `qna-eval` | Script, active | – | `operator_ultron/scripts/qna_eval.py`, `operator_ultron/tests/`; `operator_ultron/.venv`; `cd operator_ultron && .venv/bin/python scripts/qna_eval.py --prompt-only` |
| `swarm-cycle` | Script, active | – | `scripts/run_swarm_cycle.py`, `swarm/orchestrator.py`, `data/swarm_approvals.json`, `deploy/launchd/com.sommelier.swarm.plist`; `venv_ai_core` |
| `github-repos` | Link, active | `https://github.com/John4-pixel2/master-sommelier-hybrid`, `https://github.com/John4-pixel2/Ultron` | – |

### 8.2 Actions (`project_library`)
- `search` (default): deterministic keyword search over ID/name/keywords/
  description/scripts; returns hits incl. URLs, scripts, venv, start command.
- `list`: compact list of all entries.
- `open`: opens the cataloged `http(s)` URL via native browser
  (`actions/browser_control.py::_open_native`, dedicated profile); `id` or
  `query`, optional `target` (`local`, `chat`, `mentor`, `health`, `tailscale`,
  `tailscale_chat`, `project`, `ultron`). Entries without a URL (e.g.
  `weinregal`, `ultron-hud`) return a clear error instead of an invented
  address.
- `locate`: scans the project root (default `project_root` from the catalog,
  optional `path`) up to depth 4 for `pyvenv.cfg` (venvs incl. Python
  interpreter) and resolves catalog script paths/venvs to absolute paths and
  existence status; optionally filterable with `query`.

### 8.3 Verified runtime paths (2026-12-28)
- Project root: `/Users/johannesschreiber/PycharmProjects/PythonProject10`
- venvs: `operator_ultron/.venv` (Python 3.13), `venv_ai_core` (Python 3.13),
  `hotel/venv` (Python 3.14). Root `.venv` is a symlink to `venv` without
  `pyvenv.cfg` (empty) and is not counted as a venv by `locate`.
- Weinregal: only JSON data under `.sommelier_weinregal/`; per
  `project_status_check.md` no DB/productive integration — classify honestly as
  a dataset, not as a finished page.

**Operational rule:** The library is the only source for cataloged project
URLs; add new entries only with a verified URL/existence path. Live state
("currently running") continues to be checked via ports/PIDs/launchd.

### 8.4 Audit & agent swarm classification (facts 2026-12-28)
- **Self-Improving Swarm** (`swarm/orchestrator.py`, `scripts/run_swarm_cycle.py`):
  hourly, bounded run (max. 1 improvement, timeout 600 s), proposals go to the
  approval queue (`data/swarm_approvals.json`, except `mentor_code`).
  `swarm/agents/proposer.py` generates tightly scoped pattern patches
  (RLS migration drafts, validation, resource/UX templates).
- **Executor/validator:** `swarm/agents/executor.py` backs up files and rolls
  back, but appends snippets instead of targeted patching for `modify`;
  smoke tests are simulated (`executor.py:148-151`). `swarm/agents/validator.py`
  does not run real tests (`tests passed (simulated)`, lines 127–134). No
  cloning/venv/install/bootstrapping/healthcheck, no Git commit/push.
- **Audit** (`src/core/system_audit_orchestrator.py`,
  `src/core/missing_systems_audit.py`, `src/core/automated_audit_collector.py`):
  JSON registry (`.system_audit_registry.json`), existence/gap checks and
  system metric reports — inventory/monitoring, not a project generator.
- `docs/SYSTEM_CAPABILITY_REPORT.md` (2026-04-01, "Production Ready") is a
  historical/partly visionary report and no proof of real execution.
- **Conclusion:** for project setup/implementation with real results, the M1
  path is authoritative (`actions/repo_bootstrap.py` + agent loop in `main.py`
  + `core/agent_memory.py` with AgentRun/Playbook/real tool observations).
  Swarm/audit can serve as analysis/proposal suppliers; real test validation is
  still missing there.
- **Alignment with Master Sommelier (2026-12-28):** catalog/ports/venvs/Weinregal
  confirmed consistent; no independent project implementation by the Swarm
  (proposals/analysis only).

### 8.5 Ultron image analysis & upload routing (2026-12-29)
- `operator_ultron/core/vision.py` analyzes uploaded images locally on macOS:
  Apple Vision (PyObjC; OCR `de-DE`/`en-US` incl. bounding boxes, scene
  classification, faces), fallback Tesseract (only installed language data)
  and Pillow (metadata, dominant colors with German names, color style/theme,
  accent colors, layout from OCR boxes: single/multi-column, alignment, text
  bands). Result: image name, dimensions/format/size, classification, face
  count, colors, color style/accents, layout, OCR text; cache per path+mtime+
  size+action. No paid key required; Gemini optional (`gemini_api_key`),
  otherwise clear message.
- Flow: `[FILE_UPLOADED]` events from the HUD are acknowledged
  deterministically in `main.py` (`_format_file_upload_ack`) and no longer
  misrouted as project questions to `sommelier_ask`. Image questions detect
  the file via `_image_path_or_none`/`_mentions_image_question`, inject the
  local analysis as a fact block into the system prompt and offer
  `file_processor` (`action=describe|ocr|style|colors`, `style`/`colors`
  without full OCR text) via intent hints, follow-up tools and prompt/briefing;
  color/design/style/layout questions are detected via
  `_IMAGE_QUESTION_HINTS`. The prompt requires naming only measured layout/
  style facts (no invented columns/UI elements). For the turn, `file_processor`
  and `screen_process` are removed from tool declarations; a `screen_process`
  or `file_processor` call is answered with the already injected image facts
  (no screen capture).
  iCloud placeholders (`SF_DATALESS`) or unreadable files
  (`[Errno 81] Need authenticator`) are answered deterministically by
  `_format_vision_failure_reply` without an LLM: filename, reason, hint to
  download from iCloud in Finder or save outside iCloud (Downloads/Pictures) or
  export/copy to a normal folder instead of "please upload again". TTS has
  tiered timeouts: `main.py` computes the limit from text length (15–60 s),
  `core/tts.py` limits EdgeTTS per chunk to 8 s and the local pyttsx3 fallback
  to 10–30 s. Details: `docs/ULTRON_OPERATOR.md`, section "Bildanalyse im HUD".
- Files: `operator_ultron/core/vision.py`,
  `operator_ultron/actions/file_processor.py`, `operator_ultron/main.py`,
  `operator_ultron/core/prompt.txt`, `operator_ultron/core/project_briefing.md`,
  `operator_ultron/tests/test_vision.py` (26 tests).
- Robustness: `file_processor` calls with a bare filename are resolved to
  `ui.current_file`; already injected image facts are used without another
  tool call; TTS has timeouts (20 s pre-action, 15–60 s answer); unreadable
  files (e.g. `[Errno 81] Need authenticator`) and iCloud placeholders
  (`SF_DATALESS`: content not local, e.g. CloudDocs `Quota exceeded`) report a
  clear cause instead of a wrong engine hint.
- Limits: screenshots/texts/documents are recognized well, generic photo
  captions remain coarse; without a local engine only metadata/colors plus
  hint. Ollama Vision (`qwen3.5:2b`) fails in the MLX runner, FreeLLMAPI
  Vision returned HTTP 429.
- Verification (2026-12-29): full suite 171 tests green (`test_timers` is
  occasionally timing-flaky, separate/repeat run green), `tests.test_vision`
  26/26, `qna_eval.py --prompt-only` 100 % (10/10), `git diff --check`/
  `py_compile` clean; real test `url_test_171132.png` delivered OCR/
  classification/colors; the macOS-protected screenshot
  `screenshot_2024-11-28_23-18-49.png` is correctly reported as unreadable.

### 8.6 Ultron: Decision Council, Developer Agency & real swarm workers (2026-12-30)
- **`decision_council`** (`operator_ultron/actions/decision_council.py`): real
  parallel expert review for design, architecture and trade-off questions.
  Default roles `architecture`, `ux`, `security`, `delivery` (optional `qa`,
  max. 5); each role calls a real LLM (FreeLLM, Gemini/unified fallback) with
  an excerpt of the project knowledge/briefing. Output: structured pros/cons/
  risks/open questions plus a moderator synthesis; with no LLM route it
  reports an honest error instead of an invented recommendation. Read-only
  (no writes to disk/Supabase/vector memory), policy `ALLOW` in
  `core/tool_policy.py`, routing in `core/prompt.txt` +
  `core/project_briefing.md`; tests `operator_ultron/tests/test_decision_council.py`.
- **`agency_delegate`** (`operator_ultron/actions/agency_delegate.py`): real
  delegation to developer agency roles (`architect`, `backend_dev`,
  `frontend_dev`, `tester`, `security`, `devops`, `healer`, `analyst`,
  `optimizer`, `terminal_operator`, `ide_integrator`). `mode=analyze`
  (default) is read-only (up to 5 roles or `team` =
  architect/backend_dev/frontend_dev/tester/security, optional `repo_path`/
  `files`) and policy `ALLOW`. `mode=execute` handles one role, requires an
  existing `repo_path`, is HUD-confirm-gated (policy `CONFIRM` in
  `core/tool_policy.py`), writes at most 5 files (default 3), blocks
  secrets/logs/`.git`/venvs/path
  traversal, runs Python syntax checks and an explicit `verify_command`
  without a shell; up to 2 repair attempts (default 1) from real error
  output. Every call is centrally hash-chain audited; tests
  `operator_ultron/tests/test_agency_delegate.py`.
- **Real swarm workers** (`src/ai/swarm/swarm_worker.py`,
  `src/ai/swarm/swarm_coordinator.py`,
  `src/ai/commands/enhanced_swarm_command.py`): the root `/swarm` path
  (`POST /api/swarm/execute` → `execute_swarm_command`) runs the roles
  `learning`, `technical`, `validation`, `integration` in parallel. Each
  worker reads real non-sensitive repo files (secrets/logs/venvs blocked,
  max. 6 files), can optionally run an explicit `verify_command` as argv
  without a shell, and uses a real LLM (`UnifiedLLMClient`, simulation
  rejected, Ollama fallback). Results provide real evidence,
  confidence/quality and JSON structure; on LLM failure `success=False` with
  an error instead of simulated success. The workers are read-only analysis/
  recommendation workers and do not write files; `recommended_changes` are
  proposals. The coordinator aggregates only real worker results (real
  `overall_success`/quality, no "Solution implemented" texts); the Ultron
  action `sommelier_swarm` remains HUD-confirm-gated. Not to be confused with
  the hourly Self-Improving Swarm in 8.4 (its executor/validator smoke tests
  remain simulated). Tests `tests/unit/test_swarm_real_workers.py`.
