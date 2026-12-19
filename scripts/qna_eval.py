#!/usr/bin/env python3
"""Deterministic prompt-only QnA eval and optional live gateway eval.

Prompt-only checks the layered context and prompt coverage without any LLM call.
Live mode asks the running Ultron gateway (/ask or /dialog) and scores the answers
against keyword groups from the golden set. The gateway token is read from
config/gateway_token (or ULTRON_GATEWAY_TOKEN) and never printed.

Outputs:
  logs/evals/qna_prompt_latest.json
  logs/evals/qna_live_latest.json
  logs/evals/qna_history.jsonl
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

SCRIPT_DIR = Path(__file__).resolve().parent
OPERATOR_DIR = SCRIPT_DIR.parent
PROJECT_ROOT = OPERATOR_DIR.parent
if str(OPERATOR_DIR) not in sys.path:
    sys.path.insert(0, str(OPERATOR_DIR))

DEFAULT_GOLDEN = OPERATOR_DIR / "tests" / "golden_qna.json"
DEFAULT_OUT_DIR = PROJECT_ROOT / "logs" / "evals"
GATEWAY_TOKEN_PATH = OPERATOR_DIR / "config" / "gateway_token"
GATEWAY_CHAT_LOG = PROJECT_ROOT / "logs" / "ultron" / "gateway_chat.jsonl"
DEFAULT_THRESHOLD = 0.8


def _utc_now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def load_golden(path: Path) -> List[Dict[str, Any]]:
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    if not isinstance(data, list):
        raise ValueError("golden_qna.json muss eine Liste von Fällen enthalten")
    return data


def _score_checks(checks: List[Dict[str, Any]]) -> float:
    if not checks:
        return 1.0
    passed = sum(1 for check in checks if check.get("ok"))
    return round(passed / len(checks), 4)


def _case_summary(case: Dict[str, Any]) -> Dict[str, Any]:
    return {
        "id": case.get("id"),
        "passed": case.get("passed"),
        "score": case.get("score"),
        "failed_checks": case.get("failed_checks", []),
        "latency_ms": case.get("latency_ms"),
    }


def evaluate_prompt_case(case: Dict[str, Any]) -> Dict[str, Any]:
    import gateway

    question = str(case.get("question") or "")
    lang = str(case.get("lang") or "de")
    mentor_name = str(case.get("mentor_name") or "")
    prompt = gateway._system_prompt(lang=lang, mentor_name=mentor_name, question=question)
    selected = gateway._select_context_topics(question)
    checks: List[Dict[str, Any]] = []

    if "expected_topics" in case:
        expected = list(case.get("expected_topics") or [])
        checks.append(
            {
                "check": "topics",
                "ok": sorted(selected) == sorted(expected),
                "detail": f"expected={expected} got={selected}",
            }
        )
    for needle in case.get("must_include") or []:
        checks.append({"check": f"include:{needle}", "ok": str(needle) in prompt})
    for needle in case.get("must_exclude") or []:
        checks.append({"check": f"exclude:{needle}", "ok": str(needle) not in prompt})

    failed = [str(check["check"]) for check in checks if not check["ok"]]
    score = _score_checks(checks)
    return {
        "id": case.get("id"),
        "question": question,
        "lang": lang,
        "expected_topics": list(case.get("expected_topics") or []),
        "selected_topics": selected,
        "checks": checks,
        "failed_checks": failed,
        "passed": not failed,
        "score": score,
    }


def evaluate_prompt(golden_path: Path, threshold: float = DEFAULT_THRESHOLD) -> Dict[str, Any]:
    started = time.perf_counter()
    cases = [evaluate_prompt_case(case) for case in load_golden(golden_path)]
    total = len(cases)
    passed = sum(1 for case in cases if case["passed"])
    overall = round(sum(float(case["score"]) for case in cases) / total, 4) if total else 0.0
    low_cases = [case["id"] for case in cases if not case["passed"]]
    return {
        "timestamp": _utc_now(),
        "mode": "prompt-only",
        "mode_key": "prompt",
        "threshold": threshold,
        "score": overall,
        "score_pct": round(overall * 100, 1),
        "passed_cases": passed,
        "total_cases": total,
        "low_coverage": bool(low_cases) or overall < threshold,
        "low_cases": low_cases,
        "duration_ms": round((time.perf_counter() - started) * 1000, 1),
        "cases": cases,
    }


def _read_gateway_token() -> str:
    env_token = os.getenv("ULTRON_GATEWAY_TOKEN", "").strip()
    if env_token:
        return env_token
    try:
        return GATEWAY_TOKEN_PATH.read_text(encoding="utf-8").strip()
    except OSError:
        return ""


def evaluate_live_case(
    case: Dict[str, Any],
    gateway_url: str,
    token: str,
    timeout: float = 60.0,
) -> Dict[str, Any]:
    question = str(case.get("question") or "")
    endpoint = str(case.get("endpoint") or "ask").lstrip("/")
    url = gateway_url.rstrip("/") + "/" + endpoint
    payload = json.dumps({"question": question}).encode("utf-8")
    request = urllib.request.Request(
        url,
        data=payload,
        method="POST",
        headers={
            "Content-Type": "application/json",
            "X-Ultron-Token": token,
            "X-Ultron-Client": "qna-eval",
        },
    )
    started = time.perf_counter()
    status: Optional[int] = None
    data: Dict[str, Any] = {}
    error: Optional[str] = None
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            status = response.status
            data = json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        status = exc.code
        error = f"HTTP {exc.code}"
    except Exception as exc:  # noqa: BLE001 - Fehler werden im Ergebnis festgehalten
        error = f"{type(exc).__name__}: {exc}"
    latency_ms = round((time.perf_counter() - started) * 1000, 1)

    answer = str(data.get("answer") or "")
    lower_answer = answer.lower()
    groups = case.get("live_groups") or []
    matched_groups: List[List[str]] = []
    failed_groups: List[List[str]] = []
    for group in groups:
        terms = [str(term).lower() for term in group]
        if any(term in lower_answer for term in terms):
            matched_groups.append([str(term) for term in group])
        else:
            failed_groups.append([str(term) for term in group])

    if error or status != 200:
        score = 0.0
        passed = False
        failed_checks = [error or f"status:{status}"] + [
            "live:" + "|".join(group) for group in failed_groups
        ]
    else:
        checks_total = len(groups)
        score = round(len(matched_groups) / checks_total, 4) if checks_total else 1.0
        passed = not failed_groups
        failed_checks = ["live:" + "|".join(group) for group in failed_groups]

    return {
        "id": case.get("id"),
        "question": question,
        "endpoint": endpoint,
        "status": status,
        "error": error,
        "latency_ms": latency_ms,
        "sommelier_consulted": bool(data.get("sommelier_consulted")),
        "matched_groups": matched_groups,
        "failed_groups": failed_groups,
        "failed_checks": failed_checks,
        "passed": passed,
        "score": score,
        "answer_excerpt": answer[:600],
    }


def evaluate_live(
    golden_path: Path,
    gateway_url: str,
    token: str,
    threshold: float = DEFAULT_THRESHOLD,
    timeout: float = 60.0,
) -> Dict[str, Any]:
    started = time.perf_counter()
    cases = [
        evaluate_live_case(case, gateway_url, token, timeout=timeout)
        for case in load_golden(golden_path)
        if case.get("live", True)
    ]
    total = len(cases)
    passed = sum(1 for case in cases if case["passed"])
    overall = round(sum(float(case["score"]) for case in cases) / total, 4) if total else 0.0
    low_cases = [case["id"] for case in cases if not case["passed"]]
    return {
        "timestamp": _utc_now(),
        "mode": "live",
        "mode_key": "live",
        "threshold": threshold,
        "score": overall,
        "score_pct": round(overall * 100, 1),
        "passed_cases": passed,
        "total_cases": total,
        "low_coverage": bool(low_cases) or overall < threshold,
        "low_cases": low_cases,
        "duration_ms": round((time.perf_counter() - started) * 1000, 1),
        "cases": cases,
    }


def cleanup_eval_logs(log_path: Path = GATEWAY_CHAT_LOG) -> int:
    """Remove only synthetic qna-eval entries from the gateway chat log."""
    try:
        lines = log_path.read_text(encoding="utf-8").splitlines(keepends=True)
    except OSError:
        return 0
    kept: List[str] = []
    removed = 0
    for line in lines:
        try:
            record = json.loads(line)
        except Exception:
            kept.append(line)
            continue
        client = str(record.get("client") or "") if isinstance(record, dict) else ""
        if client.startswith("qna-eval"):
            removed += 1
        else:
            kept.append(line)
    if removed:
        log_path.write_text("".join(kept), encoding="utf-8")
    return removed


def write_result(result: Dict[str, Any], out_dir: Path) -> Path:
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    latest_path = out_dir / f"qna_{result['mode_key']}_latest.json"
    latest_path.write_text(
        json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    history_record = {
        key: value for key, value in result.items() if key != "cases"
    }
    history_record["cases"] = [_case_summary(case) for case in result.get("cases", [])]
    history_path = out_dir / "qna_history.jsonl"
    with history_path.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(history_record, ensure_ascii=False) + "\n")
    return latest_path


def summary(result: Dict[str, Any], out_path: Optional[Path] = None) -> Dict[str, Any]:
    low_details = [
        {
            "id": case.get("id"),
            "score": case.get("score"),
            "failed_checks": case.get("failed_checks", []),
        }
        for case in result.get("cases", [])
        if not case.get("passed")
    ]
    payload = {
        "timestamp": result.get("timestamp"),
        "mode": result.get("mode"),
        "score": result.get("score"),
        "score_pct": result.get("score_pct"),
        "passed_cases": result.get("passed_cases"),
        "total_cases": result.get("total_cases"),
        "low_coverage": result.get("low_coverage"),
        "low_cases": result.get("low_cases", []),
        "low_details": low_details,
        "duration_ms": result.get("duration_ms"),
    }
    if out_path is not None:
        payload["out_file"] = str(out_path)
    return payload


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--prompt-only",
        action="store_true",
        help="Nur Prompt-/Kontext-Abdeckung prüfen (deterministisch, kein LLM)",
    )
    parser.add_argument(
        "--live",
        action="store_true",
        help="Fragen an das laufende Ultron-Gateway senden und Antworten bewerten",
    )
    parser.add_argument("--golden", default=str(DEFAULT_GOLDEN), help="Golden-QnA-JSON")
    parser.add_argument("--out-dir", default=str(DEFAULT_OUT_DIR), help="Ausgabeordner")
    parser.add_argument("--threshold", type=float, default=DEFAULT_THRESHOLD)
    parser.add_argument(
        "--gateway-url",
        default=os.getenv("ULTRON_GATEWAY_URL", "http://127.0.0.1:8010"),
    )
    parser.add_argument("--timeout", type=float, default=60.0)
    parser.add_argument(
        "--cleanup-logs",
        action="store_true",
        help="Synthetische qna-eval-Zeilen danach aus dem Gateway-Chatlog entfernen",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Kompakte Zusammenfassung als letzte Zeile ausgeben",
    )
    return parser.parse_args()


def main() -> int:
    args = _parse_args()
    golden_path = Path(args.golden)
    out_dir = Path(args.out_dir)
    if args.live:
        token = _read_gateway_token()
        if not token:
            print("Gateway-Token fehlt (config/gateway_token oder ULTRON_GATEWAY_TOKEN).", file=sys.stderr)
            return 2
        result = evaluate_live(
            golden_path,
            args.gateway_url,
            token,
            threshold=args.threshold,
            timeout=args.timeout,
        )
        if args.cleanup_logs:
            result["cleanup_removed"] = cleanup_eval_logs()
        exit_code = 0 if not result["low_coverage"] else 1
    else:
        result = evaluate_prompt(golden_path, threshold=args.threshold)
        exit_code = 0
    out_path = write_result(result, out_dir)
    info = summary(result, out_path)
    if args.json:
        print(json.dumps(info, ensure_ascii=False))
    else:
        print(
            f"QnA-Eval ({result['mode']}): {result['score_pct']}% "
            f"({result['passed_cases']}/{result['total_cases']} Fälle) · "
            f"low_coverage={result['low_coverage']} · {result['duration_ms']} ms"
        )
        if result["low_cases"]:
            print("Lücken: " + ", ".join(str(case_id) for case_id in result["low_cases"]))
        print(f"Gespeichert: {out_path}")
    return exit_code


if __name__ == "__main__":
    raise SystemExit(main())
