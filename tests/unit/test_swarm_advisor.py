import json
from pathlib import Path

from swarm import advisor


def _rls_item():
    return {
        "id": "swarm_test123",
        "title": "[PROTOTYPE] Add Validation for: [RLS_AUDIT.md] RLS audit: table 'accounts' needs policy review",
        "pattern_description": "[RLS_AUDIT.md] RLS audit: table 'accounts' needs policy review",
        "pattern_type": "error_prone",
        "description": "Manual process lacks validation",
        "changes": [
            {
                "file_path": "src/core/validation.py",
                "action": "add",
                "description": "Add validation helper",
                "code_preview": "def validate_input():\n    pass\n",
            }
        ],
        "tests": ["invalid inputs fail gracefully"],
        "rollback_plan": "Delete src/core/validation.py",
    }


def test_extract_table_name():
    assert advisor._extract_table_name(_rls_item()) == "accounts"
    assert advisor._extract_table_name({"title": "no table here"}) is None


def test_context_includes_proposal_target_and_rls_audit(tmp_path):
    (tmp_path / "RLS_AUDIT.md").write_text(
        "# Audit\nEnable RLS on agents table.\n", encoding="utf-8"
    )
    context = advisor.build_advisor_context(tmp_path, _rls_item())
    assert "Freigabe-Vorschlag" in context
    assert "src/core/validation.py" in context
    assert "Existiert aktuell nicht." in context
    assert "RLS_AUDIT.md" in context
    assert "Enable RLS on agents table." in context
    assert "validate_input" in context
    assert "Delete src/core/validation.py" in context


def test_context_reports_existing_target_file(tmp_path):
    target_dir = tmp_path / "src" / "core"
    target_dir.mkdir(parents=True)
    (target_dir / "validation.py").write_text(
        "EXISTING_CONTENT = True\n", encoding="utf-8"
    )
    context = advisor.build_advisor_context(tmp_path, _rls_item())
    assert "Existiert bereits" in context
    assert "EXISTING_CONTENT = True" in context


def test_context_without_rls_audit_still_works(tmp_path):
    item = {
        "title": "Generic improvement",
        "description": "desc",
        "changes": [],
    }
    context = advisor.build_advisor_context(tmp_path, item)
    assert "Generic improvement" in context
    assert "RLS_AUDIT" not in context


def test_build_messages_modes():
    item = _rls_item()
    system, prompt = advisor.build_advisor_messages(item, "CONTEXT", mode="evaluate")
    assert "kritischer technischer Reviewer" in system
    assert "freigegeben oder abgelehnt" in prompt
    assert "CONTEXT" in prompt

    _, alt_prompt = advisor.build_advisor_messages(
        item, "CONTEXT", mode="alternative"
    )
    assert "Alternativen" in alt_prompt
    assert "SQL" in alt_prompt

    _, preview_prompt = advisor.build_advisor_messages(item, "CONTEXT", mode="preview")
    assert "Vorschau" in preview_prompt
    assert "Entwurf" in preview_prompt

    _, custom_prompt = advisor.build_advisor_messages(
        item, "CONTEXT", mode="custom", question="Ist das sicher?"
    )
    assert "Ist das sicher?" in custom_prompt
    assert "CONTEXT" in custom_prompt


def test_run_advisor_writes_history_record(tmp_path, monkeypatch):
    (tmp_path / "RLS_AUDIT.md").write_text("# Audit\n", encoding="utf-8")
    captured = {}

    def fake_ask(system_prompt, user_prompt, **kwargs):
        captured["user_prompt"] = user_prompt
        return {
            "success": True,
            "content": "Ablehnen, weil generisch.",
            "model": "auto",
            "usage": {"total_tokens": 42},
        }

    monkeypatch.setattr(advisor, "ask_free_llm", fake_ask)
    record = advisor.run_advisor(tmp_path, _rls_item(), mode="evaluate")

    assert record["success"] is True
    assert record["proposal_id"] == "swarm_test123"
    assert record["mode"] == "evaluate"
    assert record["content"] == "Ablehnen, weil generisch."
    assert "RLS_AUDIT.md" in captured["user_prompt"]

    history = tmp_path / "logs" / "swarm" / "advisor_history.jsonl"
    lines = history.read_text(encoding="utf-8").splitlines()
    assert len(lines) == 1
    saved = json.loads(lines[0])
    assert saved["proposal_id"] == "swarm_test123"
    assert saved["success"] is True


def test_run_advisor_returns_error_without_crashing(tmp_path, monkeypatch):
    monkeypatch.setattr(
        advisor,
        "ask_free_llm",
        lambda *args, **kwargs: {"success": False, "error": "FreeLLM offline"},
    )
    record = advisor.run_advisor(tmp_path, _rls_item(), mode="preview")
    assert record["success"] is False
    assert "FreeLLM offline" in record["error"]


def test_build_messages_english_language():
    item = _rls_item()
    system, prompt = advisor.build_advisor_messages(
        item, "CONTEXT", mode="evaluate", language="en"
    )
    assert "critical technical reviewer" in system
    assert "English" in system
    assert "approved or rejected" in prompt
    assert "CONTEXT" in prompt

    _, custom_prompt = advisor.build_advisor_messages(
        item, "CONTEXT", mode="custom", question="Is this safe?", language="en"
    )
    assert "Is this safe?" in custom_prompt
    assert "Proposal and context:" in custom_prompt
