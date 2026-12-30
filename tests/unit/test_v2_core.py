import json
from datetime import datetime, timedelta
from pathlib import Path

import pytest

from swarm.v2 import UsageLedger, build_home_overview, check_connection, discover_skills
from swarm.v2.connections import CONNECTIONS, check_all_connections, connection_counts
from swarm.v2.skills import parse_skill_file, skills_summary


def test_usage_ledger_records_and_summarizes(tmp_path):
    ledger = UsageLedger(tmp_path)
    ledger.record(
        provider="freellm",
        model="model-a",
        tokens_in=100,
        tokens_out=50,
        cost_usd=0.25,
        agent="advisor",
        timestamp="2026-12-10T10:00:00",
    )
    ledger.record(
        provider="freellm",
        model="model-b",
        tokens_in=10,
        tokens_out=5,
        cost_usd=0.0,
        agent="sommelier",
        timestamp="2026-12-11T10:00:00",
    )
    summary = ledger.summary(days=30, now=datetime(2026, 12, 29, 12, 0))
    assert summary["calls"] == 2
    assert summary["tokens_in"] == 110
    assert summary["tokens_out"] == 55
    assert summary["tokens_total"] == 165
    assert summary["cost_usd"] == pytest.approx(0.25)
    assert summary["by_model"]["freellm/model-a"]["calls"] == 1
    assert summary["by_agent"]["advisor"]["tokens"] == 150
    assert summary["budget"]["status"] == "not_set"
    assert summary["recent"][0]["model"] == "model-b"


def test_usage_ledger_record_usage_ignores_empty_and_parses_openai(tmp_path):
    ledger = UsageLedger(tmp_path)
    assert ledger.record_usage({}, provider="freellm", model="m") is None
    assert ledger.record_usage({"total_tokens": 0}, provider="freellm", model="m") is None
    entry = ledger.record_usage(
        {"prompt_tokens": 7, "completion_tokens": 3, "total_tokens": 10, "cost": 0.01},
        provider="freellm",
        model="m",
        agent="sommelier",
    )
    assert entry["tokens_in"] == 7
    assert entry["tokens_out"] == 3
    assert entry["tokens_total"] == 10
    assert entry["cost_usd"] == pytest.approx(0.01)


def test_usage_ledger_budget_states(tmp_path):
    ledger = UsageLedger(tmp_path)
    now = datetime(2026, 12, 20, 12, 0)
    ledger.record(provider="p", model="m", cost_usd=8.0, timestamp="2026-12-05T10:00:00")
    ledger.set_budget(10.0)
    summary = ledger.summary(days=30, now=now)
    assert summary["budget"]["monthly_limit_usd"] == 10.0
    assert summary["budget"]["status"] == "warn"
    assert summary["budget"]["remaining_usd"] == pytest.approx(2.0)

    ledger.record(provider="p", model="m", cost_usd=3.0, timestamp="2026-12-06T10:00:00")
    assert ledger.summary(days=30, now=now)["budget"]["status"] == "exceeded"

    with pytest.raises(ValueError):
        ledger.set_budget(0)


def test_usage_budget_is_calendar_month(tmp_path):
    ledger = UsageLedger(tmp_path)
    ledger.record(provider="p", model="m", cost_usd=5.0, timestamp="2026-11-30T23:00:00")
    ledger.set_budget(10.0)
    summary = ledger.summary(days=30, now=datetime(2026, 12, 1, 0, 5))
    assert summary["month_cost_usd"] == 0.0
    assert summary["budget"]["status"] == "ok"


def test_connections_are_honest_and_never_include_secret_values():
    env = {"FREE_LLM_API_KEY": "super-secret-value"}
    result = check_connection(CONNECTIONS[0], env=env, probe=lambda url: True)
    assert result["status"] == "live"
    assert result["credential_present"] is True
    assert "super-secret-value" not in json.dumps(result)

    offline = check_connection(CONNECTIONS[0], env=env, probe=lambda url: False)
    assert offline["status"] == "error"  # key saved, service unreachable
    assert "super-secret-value" not in json.dumps(offline)

    no_key = check_connection(CONNECTIONS[0], env={}, probe=lambda url: False)
    assert no_key["status"] == "offline"

    api_conn = next(c for c in CONNECTIONS if c.id == "supabase")
    missing = check_connection(api_conn, env={})
    assert missing["status"] == "not_set_up"
    partial = check_connection(api_conn, env={"SUPABASE_URL": "https://example.test"})
    assert partial["status"] == "not_set_up"
    saved = check_connection(
        api_conn,
        env={"SUPABASE_URL": "https://example.test", "SUPABASE_KEY": "secret"},
    )
    assert saved["status"] == "key_saved"
    assert "secret" not in json.dumps(saved).replace("SUPABASE_KEY", "")


def test_connections_probe_exception_counts_as_unreachable():
    def broken(url):
        raise RuntimeError("boom")

    results = check_all_connections(env={}, probe=broken)
    assert connection_counts(results)["offline"] == sum(1 for c in CONNECTIONS if c.probe_url)
    assert connection_counts(results)["not_set_up"] == sum(1 for c in CONNECTIONS if not c.probe_url)


def test_parse_skill_file_and_discover(tmp_path):
    skill_dir = tmp_path / ".agents" / "skills" / "demo"
    skill_dir.mkdir(parents=True)
    skill_file = skill_dir / "SKILL.md"
    skill_file.write_text(
        "---\n"
        "name: demo-skill\n"
        'description: "Does demo things"\n'
        "metadata:\n"
        "  author: tester\n"
        '  version: "1.2.3"\n'
        "---\n\n# Demo\n",
        encoding="utf-8",
    )
    (tmp_path / "paperclip" / "skills" / "other").mkdir(parents=True)
    (tmp_path / "paperclip" / "skills" / "other" / "SKILL.md").write_text(
        "---\nname: other\n---\n# Other\n", encoding="utf-8"
    )

    parsed = parse_skill_file(skill_file, project_root=tmp_path)
    assert parsed["name"] == "demo-skill"
    assert parsed["description"] == "Does demo things"
    assert parsed["version"] == "1.2.3"
    assert parsed["author"] == "tester"
    assert parsed["path"] == ".agents/skills/demo/SKILL.md"

    skills = discover_skills(tmp_path)
    assert [item["name"] for item in skills] == ["demo-skill", "other"]
    summary = skills_summary(skills)
    assert summary["count"] == 2
    assert summary["with_version"] == 1


def test_home_overview_aggregates_local_state(tmp_path):
    (tmp_path / "data").mkdir()
    (tmp_path / "logs" / "swarm").mkdir(parents=True)
    (tmp_path / "data" / "swarm_approvals.json").write_text(
        json.dumps(
            {
                "items": {
                    "a": {"id": "a", "title": "Fix A", "status": "pending", "created_at": "2026-12-29T10:00:00"},
                    "b": {"id": "b", "title": "Done B", "status": "approved"},
                }
            }
        ),
        encoding="utf-8",
    )
    (tmp_path / "logs" / "swarm" / "latest.json").write_text(
        json.dumps(
            {
                "status": "completed",
                "started_at": "2026-12-29T09:00:00",
                "cycle": {"opportunities_found": 4, "improvements_made": 1, "errors": []},
            }
        ),
        encoding="utf-8",
    )
    (tmp_path / "data" / "agent_registry.json").write_text(
        json.dumps({"x": {"name": "Agent X", "status": "active", "capabilities": ["audit"]}}),
        encoding="utf-8",
    )
    ledger = UsageLedger(tmp_path)
    ledger.record(provider="freellm", model="m", tokens_in=4, tokens_out=2, cost_usd=0.5,
                  timestamp=datetime.now().isoformat())

    overview = build_home_overview(
        tmp_path,
        env={},
        probe=lambda url: url.endswith("/health") and "8000" in url,
    )
    assert overview["approvals"]["pending_count"] == 1
    assert overview["approvals"]["waiting"][0]["title"] == "Fix A"
    assert overview["last_run"]["status"] == "completed"
    assert overview["last_run"]["opportunities_found"] == 4
    assert overview["agents"]["active"] == 1
    assert overview["usage"]["calls"] == 1
    assert overview["usage"]["budget"]["status"] == "not_set"
    assert overview["connections"]["counts"]["live"] == 1
    assert overview["connections"]["counts"]["offline"] >= 1
    assert "skills" in overview and overview["skills"]["summary"]["count"] == 0
    checklist_ids = {item["id"] for item in overview["checklist"]}
    assert {"approvals", "last_run", "budget", "connections", "skills"} <= checklist_ids
