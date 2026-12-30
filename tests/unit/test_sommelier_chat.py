import json
import os
from pathlib import Path

from swarm import sommelier_chat
from swarm.approvals import load_approvals, upsert_pending_proposals


def _prepare_project(root: Path) -> Path:
    approvals_path = root / "data" / "swarm_approvals.json"
    upsert_pending_proposals(
        approvals_path,
        [
            {
                "id": "swarm_abc123",
                "title": "[PROTOTYPE] Enable RLS for table 'agents'",
                "pattern_description": "[RLS_AUDIT.md] RLS audit: table 'agents' needs policy review",
                "changes": [
                    {
                        "file_path": "supabase/migrations/enable_rls_agents.sql",
                        "action": "add",
                        "description": "Enable RLS",
                        "code_preview": "ALTER TABLE public.agents ENABLE ROW LEVEL SECURITY;",
                    }
                ],
            }
        ],
        run_id="run1",
    )
    logs_dir = root / "logs" / "swarm"
    logs_dir.mkdir(parents=True, exist_ok=True)
    (logs_dir / "latest.json").write_text(
        json.dumps(
            {
                "status": "completed",
                "started_at": "2026-12-18T18:57:21",
                "duration_seconds": 2.1,
                "freellm_health": {"reachable": True},
                "cycle": {"opportunities_found": 30, "improvements_made": 0},
            }
        ),
        encoding="utf-8",
    )
    migrations = root / "supabase" / "migrations"
    migrations.mkdir(parents=True, exist_ok=True)
    (migrations / "enable_rls_agent_performance.sql").write_text(
        "ALTER TABLE public.agent_performance ENABLE ROW LEVEL SECURITY;\n",
        encoding="utf-8",
    )
    docs_dir = root / "docs"
    docs_dir.mkdir(parents=True, exist_ok=True)
    (docs_dir / "PROJECT_KNOWLEDGE.md").write_text(
        "# Projektwissen\n\n"
        "- Agent Factory: `src/ai/agent_factory.py`\n"
        "- Zero Pain: `zero_pain_development.py`\n"
        "- Banking: `src/core/banking_system.py`\n"
        "- GitHub Harvester: `src/ai/knowledge/harvester.py`\n"
        "- Sommelier: `swarm/sommelier_chat.py`, `scripts/swarm_dashboard.py`\n"
        "- Dashboards: `scripts/swarm_dashboard.py` (Port 8501, aktiv)\n",
        encoding="utf-8",
    )
    return approvals_path


def test_parse_action_strips_directive_and_returns_action():
    content = (
        "Gehe in den Tab **📋 Freigaben** und prüfe die Karte.\n\n"
        '[[ACTION:{"type":"goto","tab":"freigaben"}]]'
    )
    cleaned, action = sommelier_chat.parse_action(content)
    assert cleaned == "Gehe in den Tab **📋 Freigaben** und prüfe die Karte."
    assert action == {"type": "goto", "tab": "freigaben"}


def test_parse_action_without_directive_and_with_invalid_json():
    cleaned, action = sommelier_chat.parse_action("Einfach nur eine Erklärung.")
    assert cleaned == "Einfach nur eine Erklärung."
    assert action is None

    cleaned, action = sommelier_chat.parse_action(
        "Text\n[[ACTION:{not valid json}]]"
    )
    assert action is None
    assert "ACTION" not in cleaned


def test_validate_action_whitelists_navigation_and_pending_proposals(tmp_path):
    _prepare_project(tmp_path)
    store = load_approvals(tmp_path / "data" / "swarm_approvals.json")

    assert sommelier_chat.validate_action(
        {"type": "goto", "tab": "Freigaben"}, store
    ) == {"type": "goto", "tab": "freigaben"}
    assert sommelier_chat.validate_action(
        {"type": "navigate", "target": "Übersicht"}, store
    ) == {"type": "goto", "tab": "uebersicht"}

    selected = sommelier_chat.validate_action(
        {"type": "select_proposal", "proposal_id": "swarm_abc123"}, store
    )
    assert selected["type"] == "select_proposal"
    assert selected["proposal_id"] == "swarm_abc123"
    assert "Enable RLS" in selected["title"]

    assert sommelier_chat.validate_action(
        {"type": "select_proposal", "proposal_id": "missing"}, store
    ) is None
    assert sommelier_chat.validate_action(
        {"type": "approve", "proposal_id": "swarm_abc123"}, store
    ) is None
    assert sommelier_chat.validate_action(
        {"type": "run_cycle"}, store
    ) is None


def test_build_prompts_include_page_map_state_and_history(tmp_path):
    _prepare_project(tmp_path)
    system_prompt, user_prompt = sommelier_chat.build_sommelier_prompts(
        tmp_path,
        "Wo gebe ich einen Vorschlag frei?",
        history=[
            {"role": "user", "content": "Hallo"},
            {"role": "assistant", "content": "Hallo! Wie kann ich helfen?"},
        ],
    )

    for term in [
        "Freigeben & ausführen",
        "Dry-Run starten",
        "📋 Freigaben",
        "🧠 Advisor",
        "🍷 Sommelier",
        "📜 Verlauf & Logs",
        "Ablehnen",
    ]:
        assert term in system_prompt

    assert "pending=1" in user_prompt
    assert "swarm_abc123" in user_prompt
    assert "enable_rls_agent_performance.sql" in user_prompt
    assert "Wo gebe ich einen Vorschlag frei?" in user_prompt
    assert "Hallo! Wie kann ich helfen?" in user_prompt


def test_build_prompts_include_project_knowledge_and_live_environment(tmp_path):
    _prepare_project(tmp_path)
    logs_dir = tmp_path / "logs" / "swarm"
    logs_dir.mkdir(parents=True, exist_ok=True)
    (logs_dir / "dashboard.pid").write_text(str(os.getpid()), encoding="utf-8")
    (tmp_path / ".knowledge").mkdir(parents=True, exist_ok=True)
    (tmp_path / ".knowledge" / "dashboard_health.json").write_text(
        json.dumps({"last_update": "2026-03-29T15:59:58"}), encoding="utf-8"
    )
    harvester_dir = tmp_path / ".harvester_data" / "github_research"
    harvester_dir.mkdir(parents=True, exist_ok=True)
    (harvester_dir / "sample.json").write_text("{}", encoding="utf-8")

    system_prompt, user_prompt = sommelier_chat.build_sommelier_prompts(
        tmp_path,
        "Wo lebt der Master Sommelier und welche Dashboards laufen?",
        port_probe=lambda port: port in {8501, 3001},
    )

    assert "Projektwissen" in system_prompt
    assert "docs/PROJECT_KNOWLEDGE.md" in system_prompt
    for term in ["Agent Factory", "Zero Pain", "Banking", "GitHub Harvester"]:
        assert term in system_prompt
    assert "swarm/sommelier_chat.py" in system_prompt
    assert "scripts/swarm_dashboard.py" in system_prompt

    assert "Live-Umgebungsstatus" in user_prompt
    assert "Port 8501" in user_prompt and "offen/erreichbar" in user_prompt
    assert "Port 8502" in user_prompt and "geschlossen/nicht erreichbar" in user_prompt
    assert "Port 3001" in user_prompt and "FreeLLM-Proxy" in user_prompt
    assert "Prozess lebt" in user_prompt
    assert "historischer Snapshot" in user_prompt
    assert "sample.json" in user_prompt


def test_build_prompts_handle_missing_project_knowledge_file(tmp_path):
    system_prompt, user_prompt = sommelier_chat.build_sommelier_prompts(
        tmp_path,
        "Was ist Agent Factory?",
        port_probe=lambda _port: False,
    )
    assert "docs/PROJECT_KNOWLEDGE.md" in system_prompt
    assert "fehlt" in system_prompt
    assert "Was ist Agent Factory?" in user_prompt


def test_system_prompt_carries_warm_sommelier_persona_and_guardrails():
    prompt = sommelier_chat.SYSTEM_PROMPT
    assert "herzliche" in prompt and "einladend" in prompt
    assert "Wie ein Sommelier" in prompt
    assert "Du-Form" in prompt
    assert "ehrlich" in prompt
    assert "Du darfst NICHTS freigeben, ablehnen, ausführen oder ändern" in prompt
    assert "Mentor-Fragen" in prompt
    assert "Projektwissen" in prompt and "Live-Umgebungsstatus" in prompt
    assert "Agent Factory" in prompt and "Zero Pain" in prompt
    assert "Erfinde keine Tabs, Buttons, Dateien, Pfade, Ports oder Projektnamen" in prompt
    assert "niemals Secrets/API-Keys" in prompt
    assert "Historische Snapshots" in prompt


def test_base_quick_questions_include_mentor_topics():
    ids = [item["id"] for item in sommelier_chat.BASE_QUICK_QUESTIONS]
    assert {"tech_architecture", "projects_integrations", "dashboards_sommelier"} <= set(ids)
    prompts = " ".join(item["prompt"] for item in sommelier_chat.BASE_QUICK_QUESTIONS)
    assert "Agent Factory" in prompts and "Zero Pain" in prompts
    assert "Banking" in prompts and "GitHub/Knowledge Harvester" in prompts
    assert "Dashboards" in prompts and "Master Sommelier" in prompts


def test_build_quick_prompts_is_context_aware_for_pending_and_last_run():
    pending = [
        {"id": "p1", "title": "[PROTOTYPE] Enable RLS for table 'agents'"},
        {"id": "p2", "title": "[PROTOTYPE] Enable RLS for table 'audit_trails'"},
    ]
    prompts = sommelier_chat.build_quick_prompts(
        pending, {"status": "completed"}
    )
    ids = [item["id"] for item in prompts]
    assert ids[:2] == ["pending_overview", "last_run"]
    assert "2 offene Freigabe(n): Was zuerst?" in prompts[0]["label"]
    assert "Dry-Run" in " ".join(item["label"] for item in prompts)
    assert all(item.get("prompt") for item in prompts)
    assert len(ids) == len(set(ids))

    no_pending = sommelier_chat.build_quick_prompts([], {"status": "failed"})
    no_pending_ids = [item["id"] for item in no_pending]
    assert "pending_overview" not in no_pending_ids
    assert "failed_run" in no_pending_ids
    assert "last_run" not in no_pending_ids

    base_only = sommelier_chat.build_quick_prompts([], {})
    assert [item["id"] for item in base_only] == [
        item["id"] for item in sommelier_chat.BASE_QUICK_QUESTIONS
    ]


def test_run_sommelier_chat_returns_answer_and_action_and_logs(tmp_path, monkeypatch):
    _prepare_project(tmp_path)
    captured = {}

    def fake_ask(system_prompt, user_prompt, **kwargs):
        captured["system"] = system_prompt
        captured["user"] = user_prompt
        captured["timeout"] = kwargs.get("timeout")
        return {
            "success": True,
            "content": (
                "Öffne den Vorschlag im Advisor.\n"
                '[[ACTION:{"type":"select_proposal","proposal_id":"swarm_abc123"}]]'
            ),
            "model": "auto",
            "usage": {"total_tokens": 321},
        }

    monkeypatch.setattr(sommelier_chat, "ask_free_llm", fake_ask)
    record = sommelier_chat.run_sommelier_chat(
        tmp_path, "Zeig mir den Vorschlag agents im Advisor"
    )

    assert captured["timeout"] == 45
    assert record["success"] is True
    assert "ACTION" not in record["answer"]
    assert record["answer"] == "Öffne den Vorschlag im Advisor."
    assert record["action"]["type"] == "select_proposal"
    assert record["action"]["proposal_id"] == "swarm_abc123"
    assert record["model"] == "auto"
    assert "Seitenkarte" in captured["system"]
    assert "Projektwissen" in captured["system"]
    assert "swarm_abc123" in captured["user"]
    assert "Live-Umgebungsstatus" in captured["user"]

    log_file = tmp_path / "logs" / "swarm" / "sommelier_chat.jsonl"
    lines = log_file.read_text(encoding="utf-8").splitlines()
    assert len(lines) == 1
    saved = json.loads(lines[0])
    assert saved["action"]["proposal_id"] == "swarm_abc123"
    assert saved["success"] is True


def test_run_sommelier_chat_drops_disallowed_action_and_handles_offline(
    tmp_path, monkeypatch
):
    _prepare_project(tmp_path)

    monkeypatch.setattr(
        sommelier_chat,
        "ask_free_llm",
        lambda *args, **kwargs: {
            "success": True,
            "content": (
                "Ich kann nichts freigeben.\n"
                '[[ACTION:{"type":"approve","proposal_id":"swarm_abc123"}]]'
            ),
            "model": "auto",
            "usage": {},
        },
    )
    record = sommelier_chat.run_sommelier_chat(tmp_path, "Bitte freigeben")
    assert record["success"] is True
    assert record["action"] is None
    assert "ACTION" not in record["answer"]

    monkeypatch.setattr(
        sommelier_chat,
        "ask_free_llm",
        lambda *args, **kwargs: {"success": False, "error": "FreeLLM offline"},
    )
    record = sommelier_chat.run_sommelier_chat(tmp_path, "Was ist der Advisor?")
    assert record["success"] is True
    assert record["offline"] is True
    assert "Offline-Modus" in record["answer"]
    assert record["error"] == "FreeLLM offline"
    assert record["action"] is None
    assert record["model"] == "local-fallback"


def test_english_prompts_and_offline_fallback(tmp_path, monkeypatch):
    _prepare_project(tmp_path)
    captured = {}

    def fake_ask(system_prompt, user_prompt, **kwargs):
        captured["system"] = system_prompt
        captured["user"] = user_prompt
        return {
            "success": True,
            "content": "Open the overview.",
            "model": "auto",
            "usage": {"total_tokens": 12},
        }

    monkeypatch.setattr(sommelier_chat, "ask_free_llm", fake_ask)
    record = sommelier_chat.run_sommelier_chat(
        tmp_path, "What is pending?", language="en"
    )
    assert record["success"] is True
    assert "English" in captured["system"]
    assert "Seitenkarte" not in captured["system"]
    assert "page map" in captured["system"].lower()

    monkeypatch.setattr(
        sommelier_chat,
        "ask_free_llm",
        lambda *args, **kwargs: {"success": False, "error": "FreeLLM offline"},
    )
    offline = sommelier_chat.run_sommelier_chat(
        tmp_path, "What is pending?", language="en"
    )
    assert offline["offline"] is True
    assert "Offline mode" in offline["answer"]
    assert "Offline-Modus" not in offline["answer"]

    prompts = sommelier_chat.build_quick_prompts([], {}, language="en")
    assert prompts
    labels = [p["label"] for p in prompts]
    assert any("approve" in label.lower() for label in labels)


def test_build_local_answer_is_compact_and_not_a_knowledge_dump(tmp_path):
    _prepare_project(tmp_path)
    knowledge = (tmp_path / "docs" / "PROJECT_KNOWLEDGE.md").read_text(encoding="utf-8")
    environment = "Zeitpunkt der Live-Prüfung: 2026-12-28T20:00:00\n- Port 8501: geschlossen"
    result = sommelier_chat.build_local_answer(
        tmp_path, "Was ist das Projekt?", knowledge, environment, language="de"
    )

    answer = result["answer"]
    assert result["offline"] is True
    assert "Kurzantwort" in answer
    assert "Kurzfassung" in answer or "Zweck" in answer
    assert "Projektwissen (Quelle:" not in answer
    assert "Bereich | Technologien" not in answer
    assert len(answer) < 4000
    assert "Zeitpunkt der Live-Prüfung" in answer


def test_compact_knowledge_points_matches_dashboards_and_location():
    from pathlib import Path

    root = Path(__file__).resolve().parents[2]
    knowledge = (root / "docs" / "PROJECT_KNOWLEDGE.md").read_text(encoding="utf-8")

    dash = sommelier_chat._compact_knowledge_points(
        knowledge, sommelier_chat._match_topics("Welche Dashboards laufen?")
    )
    assert dash and any("Swarm Control Center" in p for p in dash)

    loc = sommelier_chat._compact_knowledge_points(
        knowledge, sommelier_chat._match_topics("Wo lebt der Master Sommelier?")
    )
    assert loc and any("sommelier_chat.py" in p for p in loc)


def test_english_offline_answer_uses_english_knowledge_and_environment(
    tmp_path, monkeypatch
):
    _prepare_project(tmp_path)
    (tmp_path / "docs" / "PROJECT_KNOWLEDGE_EN.md").write_text(
        "# Project knowledge (EN)\n\n"
        "## 1. Techstack & technologies\n\n"
        "| Area | Technologies | Evidence |\n|---|---|---|\n"
        "| Language / runtime | Python 3.13 | `pyproject.toml` |\n"
        "| Backend / API | FastAPI | `src/api/main.py` |\n",
        encoding="utf-8",
    )
    monkeypatch.setattr(
        sommelier_chat,
        "ask_free_llm",
        lambda *args, **kwargs: {"success": False, "error": "FreeLLM offline"},
    )
    record = sommelier_chat.run_sommelier_chat(
        tmp_path, "Explain the techstack and architecture", language="en"
    )
    answer = record["answer"]
    assert record["offline"] is True
    assert "Offline mode" in answer
    assert "Offline-Modus" not in answer
    assert "Relevant points from project knowledge" in answer
    assert "Language / runtime: Python 3.13" in answer
    assert "Sprache / Runtime" not in answer
    assert "Timestamp of live check" in answer
    assert "Zeitpunkt der Live-Prüfung" not in answer
    assert "open/reachable" in answer or "closed/unreachable" in answer


def test_knowledge_loader_and_topics_are_language_aware(tmp_path):
    _prepare_project(tmp_path)
    (tmp_path / "docs" / "PROJECT_KNOWLEDGE_EN.md").write_text(
        "# Project knowledge (EN)\n\n## 1. Techstack & technologies\n- FastAPI\n",
        encoding="utf-8",
    )
    en_knowledge = sommelier_chat.load_project_knowledge(tmp_path, language="en")
    de_knowledge = sommelier_chat.load_project_knowledge(tmp_path, language="de")
    assert "Project knowledge (source:" in en_knowledge
    assert "PROJECT_KNOWLEDGE_EN.md" in en_knowledge
    assert "Projektwissen (Quelle:" in de_knowledge
    assert "PROJECT_KNOWLEDGE.md" in de_knowledge

    topics = sommelier_chat._match_topics(
        "Explain the techstack and architecture of the project", language="en"
    )
    assert "techstack" in topics and "architecture" in topics
