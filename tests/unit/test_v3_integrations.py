import json
from pathlib import Path

from swarm.v3 import build_agents_overview, read_eval_summary, read_recent_dialogs


def _write_jsonl(path: Path, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        "\n".join(json.dumps(row, ensure_ascii=False) for row in rows) + "\n",
        encoding="utf-8",
    )


def test_recent_dialogs_merges_sources_filters_eval_and_sorts(tmp_path):
    _write_jsonl(
        tmp_path / "logs" / "swarm" / "sommelier_chat.jsonl",
        [
            {"timestamp": "2026-12-29T10:00:00", "question": "Alt", "answer": "a", "offline": True},
            {"timestamp": "2026-12-29T12:00:00", "question": "QnA", "client": "qna-eval-live", "answer": "x"},
        ],
    )
    _write_jsonl(
        tmp_path / "logs" / "ultron" / "gateway_chat.jsonl",
        [
            {"timestamp": "2026-12-29T11:00:00", "question": "Gateway", "answer": "b",
             "sommelier_consulted": True},
        ],
    )
    dialogs = read_recent_dialogs(tmp_path, limit=10)
    assert [d["question"] for d in dialogs] == ["Gateway", "Alt"]
    assert dialogs[0]["source"] == "Ultron-Gateway"
    assert dialogs[1]["source"] == "Mentor-Chat"
    assert dialogs[1]["offline"] is True
    assert read_recent_dialogs(tmp_path, limit=1)[0]["question"] == "Gateway"


def test_read_eval_summary_drops_case_details(tmp_path):
    evals = tmp_path / "logs" / "evals"
    evals.mkdir(parents=True)
    (evals / "qna_prompt_latest.json").write_text(
        json.dumps(
            {
                "timestamp": "2026-12-29T10:31:43+00:00",
                "mode": "prompt",
                "score_pct": 100.0,
                "passed_cases": 10,
                "total_cases": 10,
                "threshold": 0.8,
                "duration_ms": 12,
                "cases": [{"question": "secret-free test", "answer": "dump"}],
                "comparison": {"delta_pct": 1.5, "regression": False, "baseline_score_pct": 98.5},
            }
        ),
        encoding="utf-8",
    )
    summary = read_eval_summary(tmp_path)
    assert summary["prompt"]["score_pct"] == 100.0
    assert summary["prompt"]["passed_cases"] == 10
    assert summary["prompt"]["comparison"]["delta_pct"] == 1.5
    assert "cases" not in summary["prompt"]
    assert summary["live"] is None


def test_build_agents_overview_uses_probes_and_hides_secrets(tmp_path):
    (tmp_path / "data").mkdir()
    (tmp_path / "data" / "agent_registry.json").write_text(
        json.dumps({"a": {"name": "Agent A", "status": "active", "capabilities": ["x"]}}),
        encoding="utf-8",
    )
    env = {"FREE_LLM_API_KEY": "super-secret-value"}
    overview = build_agents_overview(
        tmp_path,
        env=env,
        probe=lambda url: "8010" in url or "3001" in url,
    )
    services = {item["id"]: item for item in overview["services"]}
    assert set(services) == {"freellm", "master_sommelier", "ultron_gateway"}
    assert services["freellm"]["status"] == "live"
    assert services["ultron_gateway"]["status"] == "live"
    assert services["master_sommelier"]["status"] == "offline"
    blob = json.dumps(overview, ensure_ascii=False)
    assert "super-secret-value" not in blob
    assert overview["agents"]["active"] == 1
    assert overview["dialogs"] == []
    assert set(overview["evals"]) == {"prompt", "live"}


def test_build_agents_overview_without_probes_marks_not_checked(tmp_path):
    overview = build_agents_overview(tmp_path, include_probes=False, env={})
    assert {item["status"] for item in overview["services"]} <= {"not_checked", "not_set_up"}
