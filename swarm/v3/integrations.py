"""Read-only-Bruecke fuer v3: Ultron/Mentor-Dialoge, Dienste und QnA-Evals."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Sequence

from swarm.v2.connections import CONNECTIONS, check_connection
from swarm.v2.home import agent_overview

PROJECT_ROOT = Path(__file__).resolve().parents[2]
SERVICE_IDS: Sequence[str] = ("freellm", "master_sommelier", "ultron_gateway")
EVAL_FILES = {
    "prompt": ("qna_prompt_latest.json", "Prompt-only"),
    "live": ("qna_live_latest.json", "Live"),
}
EVAL_SUMMARY_FIELDS = (
    "timestamp",
    "mode",
    "score_pct",
    "passed_cases",
    "total_cases",
    "threshold",
    "duration_ms",
)


def _read_json(path: Path) -> Optional[Dict[str, Any]]:
    try:
        data = json.loads(Path(path).read_text(encoding="utf-8"))
    except Exception:
        return None
    return data if isinstance(data, dict) else None


def _tail_lines(path: Path, limit: int) -> List[str]:
    try:
        return Path(path).read_text(encoding="utf-8", errors="replace").splitlines()[-max(1, limit):]
    except OSError:
        return []


def read_recent_dialogs(
    project_root: Optional[Path] = None, limit: int = 20
) -> List[Dict[str, Any]]:
    """Letzte Eintraege aus Sommelier-/Gateway-Chatlogs, ohne QnA-Eval-Lasten."""
    root = Path(project_root or PROJECT_ROOT)
    sources = (
        (root / "logs" / "swarm" / "sommelier_chat.jsonl", "Mentor-Chat"),
        (root / "logs" / "ultron" / "gateway_chat.jsonl", "Ultron-Gateway"),
    )
    entries: List[Dict[str, Any]] = []
    for path, source in sources:
        for line in _tail_lines(path, max(50, limit * 3)):
            line = line.strip()
            if not line:
                continue
            try:
                rec = json.loads(line)
            except json.JSONDecodeError:
                continue
            if not isinstance(rec, dict):
                continue
            if str(rec.get("client") or "").startswith("qna-eval"):
                continue
            answer = str(rec.get("answer") or "")
            entries.append(
                {
                    "timestamp": str(rec.get("timestamp") or ""),
                    "source": source,
                    "question": str(rec.get("question") or "")[:200],
                    "answer_preview": answer[:160],
                    "offline": bool(rec.get("offline")),
                    "success": rec.get("success"),
                    "model": str(rec.get("model") or ""),
                    "error": str(rec.get("error") or "")[:160],
                }
            )
    entries.sort(key=lambda item: item["timestamp"], reverse=True)
    return entries[: max(0, limit)]


def read_eval_summary(project_root: Optional[Path] = None) -> Dict[str, Any]:
    """Kurzfassung der letzten QnA-Eval-Laeufe (ohne Fall-Dumps)."""
    root = Path(project_root or PROJECT_ROOT)
    eval_dir = root / "logs" / "evals"
    result: Dict[str, Any] = {}
    for key, (filename, label) in EVAL_FILES.items():
        data = _read_json(eval_dir / filename)
        if not data:
            result[key] = None
            continue
        summary = {field: data.get(field) for field in EVAL_SUMMARY_FIELDS if field in data}
        summary["label"] = label
        comparison = data.get("comparison")
        if isinstance(comparison, dict):
            summary["comparison"] = {
                k: comparison.get(k)
                for k in ("delta_pct", "regression", "baseline_score_pct")
                if k in comparison
            }
        trend = data.get("trend")
        if isinstance(trend, dict):
            summary["trend"] = {
                k: trend.get(k)
                for k in ("status", "delta_pct", "direction")
                if k in trend
            }
        result[key] = summary
    return result


def build_agents_overview(
    project_root: Optional[Path] = None,
    *,
    include_probes: bool = True,
    env: Optional[Dict[str, str]] = None,
    probe: Optional[Callable[[str], bool]] = None,
    limit: int = 20,
) -> Dict[str, Any]:
    root = Path(project_root or PROJECT_ROOT)
    specs = [spec for spec in CONNECTIONS if spec.id in SERVICE_IDS]
    services = []
    for spec in specs:
        if include_probes:
            item = check_connection(spec, env=env, probe=probe)
        else:
            item = check_connection(spec, env=env, probe=lambda _url: False)
            if item["status"] == "offline":
                item["status"] = "not_checked"
        services.append(item)
    return {
        "services": services,
        "agents": agent_overview(root),
        "dialogs": read_recent_dialogs(root, limit=limit),
        "evals": read_eval_summary(root),
    }
