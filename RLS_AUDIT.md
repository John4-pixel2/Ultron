# Supabase RLS Audit — Agent Leakage Check
**Date:** 2026-12-13
**Project:** ffzmgcajavqkmhizgqzq.supabase.co
**Method:** PostgREST OpenAPI introspection + SQL policy file review

## Live Schema (22 tables via PostgREST)

`accounts`, `agent_activities`, `agent_performance`, `agents`, `analytics_events`,
`audit_trails`, `domain_facts`, `external_knowledge`, `feedback`, `health_check`,
`interactions`, `knowledge_base`, `knowledge_relationships`, `knowledge_versions`,
`project_context`, `projects`, `sessions`, `supervisor_logs`, `users`
(+ RPCs: `get_avg_rating`, `search_domain_facts`, `search_knowledge_unified`)

## RLS Coverage

### ✅ Policies defined in repo SQL
| Table | Policy file |
|-------|-------------|
| accounts, agent_activities, analytics_events, feedback, sessions, health_check, supervisor_logs | `apply_optimizations_final.sql` |
| code_embeddings, rag_search_history, code_insights, learning_patterns, file_processing_queue, audit_log | `rag_schema_hardened.sql` |

### ⚠️ Exposed tables WITHOUT repo policy definitions (12)
`agent_performance`, `agents`, `audit_trails`, `domain_facts`, `external_knowledge`,
`interactions`, `knowledge_base`, `knowledge_relationships`, `knowledge_versions`,
`project_context`, `projects`, `users`

### 🔴 Schema drift
AGENTS.md documents tables `cognitive_insights`, `problem_patterns`,
`solution_strategies`, `agent_learning`, `code_embeddings` — **none are exposed**
in the live project. Either they live in a different Supabase project or were
never created here.

## Agent Leakage Risk Assessment

| Risk | Tables | Severity |
|------|--------|----------|
| Agent operational data readable by any authenticated user | `agents`, `agent_performance`, `agent_activities`, `interactions`, `audit_trails` | **HIGH** if RLS disabled |
| Knowledge base cross-tenant leakage | `knowledge_base`, `domain_facts`, `external_knowledge`, `knowledge_relationships`, `knowledge_versions` | **HIGH** if RLS disabled |
| User data exposure | `users`, `sessions`, `feedback`, `accounts` | MEDIUM (policies exist for most) |
| Project context leakage | `project_context`, `projects` | MEDIUM |

## Verification Gap

- `.env` contains only `SUPABASE_KEY` = **service_role** JWT (bypasses RLS by design)
- No `NEXT_PUBLIC_SUPABASE_ANON_KEY` available → **anon-access leakage test not possible**
- Cannot confirm whether the 12 uncovered tables have RLS enabled live

## Recommended Actions

1. **Get anon key** and re-run leakage test:
   ```bash
   # For each table: GET /rest/v1/<table>?select=*&limit=1 with anon key
   # Any rows returned = RLS gap
   ```
2. **Enable RLS on all 12 uncovered tables** — use `supabase/functions/rls-automation`
   (has whitelist: `enable_rls_on_table`, `create_owner_policy`)
3. **Add owner policies** for agent tables: `user_id = auth.uid()` pattern
4. **Reconcile schema drift** — decide if cognitive/agent-learning tables belong
   in this project or a separate one
5. **Audit RPCs** — `search_knowledge_unified`, `search_domain_facts` may bypass
   table-level RLS depending on `SECURITY DEFINER` setting

## Verification Update — 2026-12-30 (`domain_facts`)

**Staging status:** `pg_class.relrowsecurity` and `pg_policies` could not be
verified in staging. The only reachable project is `ffzmgcajavqkmhizgqzq`
(labeled PRODUCTION in `scripts/secure_exec_sql_setup.sql`); the other ref
`qflzvvpkmpjsryofjkpe` (`.env.local` / `.env.development`) returns `NXDOMAIN`.
No staging DB credentials, `SUPABASE_ACCESS_TOKEN`, Supabase CLI, or SQL RPC
(`exec_sql`, `enable_rls_on_table`, …) are available in the workspace. No
migration was applied to the production project by this check.

**Client/key access check (read-only against `ffzmgcajavqkmhizgqzq`):**

- Frontend (`frontend/`) calls only `NEXT_PUBLIC_API_URL`; no direct Supabase
  client or table access. Backend (`src/core/supabase_client.py`,
  `scripts/supabase_sync.py`) uses `.env` `SUPABASE_KEY`, which is a
  `service_role` JWT.
- `.env.local` / `.env.development` contain `anon` keys for `ffz...` and the
  unreachable `qfl...` ref (supersedes the 2026-12-13 "no anon key" gap).
- Direct REST: `anon` `GET /rest/v1/domain_facts` → `200 []`; `service_role`
  → **2733 rows** (`created_by` NULL: 2733, `project_id` NULL: 2733). The empty
  anon result is consistent with RLS enabled / no anon policy, but is not
  direct proof from `pg_class`.
- **Critical RPC path:** `anon` `POST /rest/v1/rpc/search_domain_facts` with a
  real stored 384-dim embedding and `similarity_threshold=0.9` returned row
  `e01ce9b4-3b1d-4994-84a5-055e9e54b16f` including `fact_text`. Table-level ENABLE
  RLS alone does not protect `domain_facts` while `search_domain_facts`
  remains executable by `anon`; check its `SECURITY DEFINER`/owner and grants.

**Migration status:** Approval `swarm_42d7ca6d58733615` was marked `executed`
via Dashboard on 2026-12-30 and generated
`supabase/migrations/enable_rls_domain_facts.sql` (repo-local file; database
application not verified). The SQL detects `created_by` (FK to `users.id`) as
owner column and would create `domain_facts_owner_policy` for `authenticated`;
because all existing rows have `created_by = NULL`, authenticated users would
see 0 rows and `service_role` remains unaffected.

**Still required before closing:**

1. Query `relrowsecurity` from `pg_class` and policies from `pg_policies`
   (`schemaname='public' AND tablename='domain_facts'`) in the target
   staging/production database.
2. Apply the migration in staging, then verify `anon` receives no rows via
   **both** `GET /rest/v1/domain_facts` and
   `POST /rest/v1/rpc/search_domain_facts`; verify `service_role` still reads.
3. Revoke `anon` execute on `search_domain_facts` or make the RPC respect RLS
   before relying on table-level RLS.

## Tooling Available
- `supabase/functions/rls-automation/index.ts` — Edge Function with SQL whitelist
  (blocks DROP/DELETE pg_*, comment injection, GRANT ALL)
- `src/core/security_enhancement.py` — Python-side RLS policy generator + audit logging
