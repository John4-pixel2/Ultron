import json
from pathlib import Path
from types import SimpleNamespace

import pytest

from swarm.approvals import (
    decide_approval,
    get_approved_ids,
    mark_executed,
    proposal_key,
    summarize_proposal,
    upsert_pending_proposals,
)
from swarm.orchestrator import SelfImprovingSwarm


class _Observer:
    def __init__(self, pattern):
        self.patterns_detected = [pattern]

    async def scan_for_opportunities(self, hours):
        return self.patterns_detected


class _Analyst:
    def __init__(self, analysis):
        self.analysis = analysis

    async def analyze_all(self, patterns):
        return [self.analysis]


class _Proposer:
    def __init__(self, proposal):
        self.proposal = proposal

    async def generate_all(self, analyses):
        return [self.proposal]


class _Validator:
    def __init__(self):
        self.calls = 0

    async def validate_proposal(self, proposal):
        self.calls += 1
        return SimpleNamespace(passed=True, recommendation="deploy")


class _Executor:
    def __init__(self):
        self.calls = 0

    async def execute_proposal(self, proposal, validation):
        self.calls += 1
        return SimpleNamespace(
            success=True,
            backup_id="backup_1234567890",
            changes_applied=1,
            error=None,
            rollback_performed=False,
        )


class _Librarian:
    async def document_improvement(self, execution, proposal):
        return None


class _Framework:
    def record_decision(self, decision):
        return None


def _fake_swarm(tmp_path: Path, proposal) -> SelfImprovingSwarm:
    pattern = SimpleNamespace(
        pattern_type=SimpleNamespace(value="error_prone"),
        description="Test opportunity",
        estimated_time_saved_minutes=10.0,
        confidence=0.9,
    )
    analysis = SimpleNamespace(
        pattern=pattern,
        recommendation=SimpleNamespace(
            action=SimpleNamespace(value="prototype"),
            expected_roi=10.0,
        ),
    )
    swarm = SelfImprovingSwarm(workspace_path=tmp_path)
    swarm.observer = _Observer(pattern)
    swarm.analyst = _Analyst(analysis)
    swarm.proposer = _Proposer(proposal)
    swarm.validator = _Validator()
    swarm.executor = _Executor()
    swarm.librarian = _Librarian()
    swarm.framework = _Framework()
    return swarm


def _proposal():
    change = SimpleNamespace(
        file_path="src/core/validation.py",
        action="add",
        code_snippet="print('hi')",
        description="Add validation",
    )
    pattern = SimpleNamespace(
        pattern_type=SimpleNamespace(value="error_prone"),
        description="Test opportunity",
    )
    analysis = SimpleNamespace(pattern=pattern)
    return SimpleNamespace(
        title="[PROTOTYPE] Add Validation for Test",
        description="Long description",
        changes=[change],
        tests=["test"],
        rollback_plan="delete file",
        human_approval_required=True,
        analysis_reference=analysis,
        estimated_effort_hours=0.5,
        expected_roi=5.0,
    )


def test_summarize_proposal_has_stable_id_and_changes():
    proposal = _proposal()
    first = summarize_proposal(proposal)
    second = summarize_proposal(proposal)
    assert first["id"] == second["id"] == proposal_key(proposal.title)
    assert first["changes"][0]["file_path"] == "src/core/validation.py"
    assert first["pattern_description"] == "Test opportunity"


def test_approval_store_preserves_decisions_and_tracks_execution(tmp_path):
    path = tmp_path / "swarm_approvals.json"
    proposal = summarize_proposal(_proposal())
    upsert_pending_proposals(path, [proposal], run_id="run1")

    decide_approval(path, proposal["id"], "approved", feedback="go")
    upsert_pending_proposals(path, [proposal], run_id="run2")
    store = json.loads(path.read_text(encoding="utf-8"))
    assert store["items"][proposal["id"]]["status"] == "approved"
    assert store["items"][proposal["id"]]["feedback"] == "go"
    assert get_approved_ids(path) == [proposal["id"]]

    mark_executed(path, proposal["id"], True, {"success": True})
    store = json.loads(path.read_text(encoding="utf-8"))
    assert store["items"][proposal["id"]]["status"] == "executed"
    assert get_approved_ids(path) == []


def test_approval_rejects_invalid_decision(tmp_path):
    path = tmp_path / "swarm_approvals.json"
    proposal = summarize_proposal(_proposal())
    upsert_pending_proposals(path, [proposal])
    with pytest.raises(ValueError):
        decide_approval(path, proposal["id"], "maybe")


@pytest.mark.asyncio
async def test_cycle_collects_pending_approval_and_executes_only_when_approved(tmp_path):
    proposal = _proposal()
    swarm = _fake_swarm(tmp_path, proposal)

    result = await swarm.run_improvement_cycle(max_improvements=0)
    assert result.improvements_made == 0
    assert len(result.pending_approvals) == 1
    assert result.pending_approvals[0]["id"] == proposal_key(proposal.title)
    assert swarm.executor.calls == 0

    approved = {proposal_key(proposal.title)}
    result = await swarm.run_improvement_cycle(
        max_improvements=1, approved_proposal_ids=approved
    )
    assert result.improvements_made == 1
    assert result.pending_approvals == []
    assert len(result.executed_approvals) == 1
    assert result.executed_approvals[0]["success"] is True
    assert swarm.executor.calls == 1
