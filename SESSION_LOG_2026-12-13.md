# Session Log — 2026-12-13

## Completed Milestones

### 1. FreeLLM Connectivity (Morning)
- Fixed `FREE_LLM_API_KEY` in `.env` (was stale, correct key from `FREELLM_SETUP_GUIDE.md`)
- `FREE_LLM_API_URL=http://localhost:3001/v1` confirmed working
- Master Sommelier agent connects to FreeLLM (no more simulation fallback)
- Created `LLM_CONFIG.md` — single source for provider config

### 2. Entropy Reduction
- `cleanup_dead_files.py` — removed 15 backup files + 732 `__pycache__` dirs
- Freed 111.26 MB

### 3. Agent-Switching Fix (`swarm/command_parser.py`)
- `/ask John` no longer triggers Sommelier accidentally
- Exact-match agent validation, explicit patterns only
- Implicit patterns ("John, can you...") → CUSTOM, not AGENT_SWITCH
- Test: `test_agent_switching.py` (14 cases, all pass)

### 4. /swarm Natural Language (user-rewritten parser + orchestrator)
- Multi-agent: `ask John and Mary to...` → COLLABORATE with `agents[]`
- German + English patterns, polite prefixes ("can you please", "bitte")
- `inner_command` inference (fix/analyze/learn/etc. after agent name)
- `_execute_collaboration()` in orchestrator routes inner commands to swarm capabilities
- Verified end-to-end: `ask John and Mary to validate the dashboard` → status_check

### 5. QnA Simulator (`swarm/qna_simulator.py`)
- Added German question templates (`question_templates_de`)
- LLM-generated reference answers via FreeLLM (`_generate_answer_and_explanation`)
- LLM semantic validation (`_llm_validate`) with word-overlap fallback
- Thread-safe async calls (ThreadPoolExecutor + asyncio.run)
- Trust Score system verified: trust_score=98.0 after test session

### 6. Dynamic Metrics Dashboard (`src/dashboard/dynamic_metrics_dashboard.py`)
- **Bugfix**: `PROJECT_ROOT` was one level too high → trust scores never found
- Added real data sources: `sync_qna_trust_scores()`, `record_llm_response_time()`, `record_qna_session_metrics()`
- Verified: 2 users synced, alerts fire correctly

### 7. Supabase RLS Audit → `RLS_AUDIT.md`
- 22 tables live via PostgREST, only 10 have repo policy definitions
- 12 tables WITHOUT policies: agents, agent_performance, agent_activities, interactions, audit_trails, knowledge_*, domain_facts, external_knowledge, project_context, projects, users
- Schema drift confirmed: cognitive_insights, problem_patterns, solution_strategies, agent_learning, code_embeddings, ai_components → all HTTP 404
- Only service_role key in .env → anon leakage test not possible

### 8. Schema Contract Check
- `schema_registry.yaml` — single source of truth (25 expected tables, owners, RLS status)
- `scripts/check_schema_contract.py` — detects drift vs live PostgREST
- CI mode: `--ci` exits 1 on drift
- Verified: detects all 6 missing tables

### 9. CrewAI Sandbox Validation
- CrewAI 1.10.1 works in `crewai_env` venv with FreeLLM `auto` routing
- `scripts/test_crewai_sandbox.py` — 2-agent crew, correct output
- `scripts/test_crewai_parallel.py` — discovered constraint: max 1 async task per crew
- **Decision**: CrewAI = complement, NOT replacement for SelfImprovingSwarm
- Parallel workloads stay with `swarm/parallel_executor.py` or `asyncio.gather` over multiple crews

## Artifacts Created
- `LLM_CONFIG.md`, `RLS_AUDIT.md`, `schema_registry.yaml`
- `scripts/check_schema_contract.py`, `scripts/test_crewai_sandbox.py`, `scripts/test_crewai_parallel.py`
- `test_agent_switching.py`, `cleanup_dead_files.py`, `test_mastersommelier.py`

## Known Gaps (not done)
- Anon-key for real RLS leakage test
- Missing tables: create OR migrate code to knowledge_* schema
- CrewAI harvester phases 1-4 never run against live LLM
- MarkovAnalyzer (`src/ai/markov_analyzer.py`) unused — could wire into Observer
- Learning agent not fed today's milestones (manual trigger only)

---

## Git & GitHub Session (afternoon)

### Commits created (all pushed to GitHub)
Repo: `github.com/John4-pixel2/master-sommelier-hybrid`, Branch: `ai-testing-experiment`

| Commit | Content |
|--------|---------|
| `5487486` | feat(swarm): NL parser + orchestrator + QnA simulator |
| `d64eb4c` | feat(dashboard): real metrics + PROJECT_ROOT fix |
| `a641087` | feat(infra): schema contract + RLS audit + CrewAI + docs |
| `4a14fde` | chore: pre-commit drift hooks |
| `1a9472c` | docs: audit→sommelier bridge sketch |
| `56a1d07` | chore: gitignore runtime state, nested repos, media |
| `618f5ea` | feat(core): 228 previously untracked source files |
| `1f21c56` | docs+infra: docs/, *.md, Dockerfiles, .agents/skills, .windsurf |
| `7163a44` | chore: gitignore large dirs, nested repos, binaries |
| `c9856c6` | feat(scripts): 122 root scripts + small module dirs |
| `cdba141` | feat(eval): evaluation framework module |

### History rewrite (git filter-repo)
- Removed `.codemap_cache.json` (850MB ×2 versions) + `.sandbox/` + all `node_modules/` from ALL history
- Reason: GitHub 100MB file limit rejected first push
- All commit hashes changed; repo was empty on GitHub → safe

### Gitignore additions
- Nested repos: paperclip/, taiga-clone/, notegpt_clone/, multica/, github.com-notegpt-clone/, freellmapi/, auto-browser/
- Large dirs: archive/ (5.1GB), integrations/ (1.3GB), frontend/ (407MB), hotel/ (328MB), _archive/
- Runtime state: .knowledge/, .learning_data/, .sommelier_*/, agent caches, state JSONs
- Media: screenshots/, vision_screenshots/, generated_images/, unified_screenshot_system/
- Binaries: chromedriver*, *.zip, root /*.png /*.jpg /*.json

### Pre-commit hooks (new, in .pre-commit-config.yaml)
- `schema-contract`: warns on DB drift (never blocks)
- `no-env-secrets`: blocks .env files from staging
- Existing: syntax-lint, black, isort, flake8, pylint, mypy, bandit

### Auth
- GitHub user: `John4-pixel2`, repo: `master-sommelier-hybrid` (private)
- Classic PAT with `repo` + `workflow` scopes (fine-grained PAT lacked workflow scope)
- ⚠️ Tokens were pasted in chat → rotate/revoke recommended

### Remaining uncommitted
- `system-prompts-and-models-of-ai-tools` — nested repo gitlink (own .git, separate concern)
- Everything else committed or gitignored

### hotel/ → eigenes Repo (2026-12-13)
- `hotel/` (328MB, davon 328MB = venv/) in eigenes Repo ausgelagert
- Neues Repo: `github.com/John4-pixel2/hotel` (private, main-Branch)
- 25 Files committed: server.py, index.html, admin.html, agents/, services/,
  harness/, tests/, db/migrations/, requirements.txt, translations.py
- hotel/.gitignore: venv/, .env, data/, __pycache__
- Parent-Repo gitignored hotel/ weiterhin — keine Doppelversionierung
