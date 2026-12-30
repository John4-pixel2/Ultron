from pathlib import Path

import pytest

from swarm.agents.analyst import AnalystAgent
from swarm.agents.observer import ObserverAgent, extract_rls_tables
from swarm.agents.proposer import ProposerAgent
from swarm.agents.validator import ValidatorAgent
from swarm.types import (
    AutomationPattern,
    CodeChange,
    ImprovementProposal,
    PatternType,
)

RLS_AUDIT_SAMPLE = """# Supabase RLS Audit

## Live Schema (22 tables via PostgREST)

`accounts`, `agents`, `analytics_events`, `users`
(+ RPCs: `get_avg_rating`, `search_knowledge_unified`)

### ✅ Policies defined in repo SQL
| Table | Policy file |
|-------|-------------|
| accounts, agent_activities | `apply_optimizations_final.sql` |

### ⚠️ Exposed tables WITHOUT repo policy definitions (3)
`agents`, `audit_trails`,
`knowledge_base`

### 🔴 Schema drift
AGENTS.md documents tables `cognitive_insights`, `problem_patterns`.

## Recommended Actions
2. Enable RLS on all 12 uncovered tables — use `supabase/functions/rls-automation`
3. Add owner policies: `user_id = auth.uid()` pattern
"""

EXPOSED_TABLES = {"agents", "audit_trails", "knowledge_base"}


def test_extract_rls_tables_only_reads_exposed_section():
    assert set(extract_rls_tables(RLS_AUDIT_SAMPLE)) == EXPOSED_TABLES


def test_extract_rls_tables_fallback_only_explicit_findings():
    fallback = (
        "Some text with `accounts` and `search_knowledge_unified`.\n"
        "RLS audit: table 'agents' needs policy review\n"
    )
    assert extract_rls_tables(fallback) == ["agents"]


@pytest.mark.asyncio
async def test_observer_emits_only_exposed_rls_tables(tmp_path):
    (tmp_path / "RLS_AUDIT.md").write_text(RLS_AUDIT_SAMPLE, encoding="utf-8")
    observer = ObserverAgent(
        metrics_endpoint="http://127.0.0.1:9/metrics",
        log_path=tmp_path / "logs",
        workspace_path=tmp_path,
    )
    patterns = await observer.scan_for_opportunities(24)
    rls_patterns = [p for p in patterns if "RLS audit:" in p.description]
    tables = {p.metadata.get("rls_table") for p in rls_patterns}

    assert tables == EXPOSED_TABLES
    assert all(p.metadata.get("rls_audit") for p in rls_patterns)
    assert "accounts" not in tables
    assert "search_knowledge_unified" not in tables
    assert "cognitive_insights" not in tables


def _rls_pattern(table: str = "agents") -> AutomationPattern:
    return AutomationPattern(
        pattern_type=PatternType.ERROR_PRONE,
        description=f"[RLS_AUDIT.md] RLS audit: table '{table}' needs policy review",
        estimated_time_saved_minutes=45.0,
        confidence=0.85,
        evidence=["Source: RLS_AUDIT.md"],
        metadata={"source": "RLS_AUDIT.md", "rls_audit": True, "rls_table": table},
    )


@pytest.mark.asyncio
async def test_proposer_generates_concrete_rls_migration_not_validation(tmp_path):
    (tmp_path / "RLS_AUDIT.md").write_text(RLS_AUDIT_SAMPLE, encoding="utf-8")
    analyst = AnalystAgent(workspace_path=tmp_path)
    proposer = ProposerAgent(workspace_path=tmp_path)

    analysis = await analyst.analyze_opportunity(_rls_pattern("agents"))
    proposal = await proposer.generate_proposal(analysis)

    assert proposal is not None
    assert "Enable RLS for table 'agents'" in proposal.title
    assert proposal.human_approval_required is True
    assert len(proposal.changes) == 1

    change = proposal.changes[0]
    assert change.file_path == "supabase/migrations/enable_rls_agents.sql"
    assert change.action == "add"
    assert "ALTER TABLE public.agents ENABLE ROW LEVEL SECURITY;" in change.code_snippet
    assert "owner_col" in change.code_snippet
    assert "agents_owner_policy" in change.code_snippet
    assert "auth.uid()::text" in change.code_snippet
    assert "pg_policies" in change.code_snippet
    assert "src/core/validation.py" not in change.file_path

    assert "Why not a Python validation module" in proposal.description
    assert any("pg_class.relrowsecurity" in test for test in proposal.tests)
    assert "DISABLE ROW LEVEL SECURITY" in proposal.rollback_plan

    validator = ValidatorAgent(workspace_path=tmp_path)
    check = await validator._validate_syntax(proposal)
    assert check.passed is True, check.details


@pytest.mark.asyncio
async def test_non_rls_error_prone_still_uses_generic_templates(tmp_path):
    pattern = AutomationPattern(
        pattern_type=PatternType.ERROR_PRONE,
        description="Step 'import_csv' fails 25% of the time",
        estimated_time_saved_minutes=10.0,
        confidence=0.8,
        evidence=[],
        metadata={"step": "import_csv", "attempts": 10, "error_rate": 0.25},
    )
    analyst = AnalystAgent(workspace_path=tmp_path)
    proposer = ProposerAgent(workspace_path=tmp_path)
    analysis = await analyst.analyze_opportunity(pattern)
    proposal = await proposer.generate_proposal(analysis)

    assert proposal is not None
    assert proposal.changes
    assert proposal.changes[0].file_path != "supabase/migrations/"


def _sql_proposal(snippet: str) -> ImprovementProposal:
    return ImprovementProposal(
        title="[PROTOTYPE] Enable RLS for table 'agents'",
        description="draft",
        changes=[
            CodeChange(
                file_path="supabase/migrations/enable_rls_agents.sql",
                action="add",
                code_snippet=snippet,
                description="Enable RLS",
            )
        ],
        tests=["verify rls"],
        rollback_plan="ALTER TABLE public.agents DISABLE ROW LEVEL SECURITY;",
        human_approval_required=True,
        estimated_effort_hours=1,
        expected_roi=10,
    )


@pytest.mark.asyncio
async def test_validator_checks_sql_migrations(tmp_path):
    validator = ValidatorAgent(workspace_path=tmp_path)

    good = _sql_proposal(
        "ALTER TABLE public.agents ENABLE ROW LEVEL SECURITY;\nSELECT 1;\n"
    )
    check = await validator._validate_syntax(good)
    assert check.passed is True

    dangerous = _sql_proposal("DROP TABLE agents;\n")
    check = await validator._validate_syntax(dangerous)
    assert check.passed is False
    assert "Dangerous SQL" in check.details

    empty = _sql_proposal("   \n")
    check = await validator._validate_syntax(empty)
    assert check.passed is False
    assert "Empty SQL migration" in check.details
