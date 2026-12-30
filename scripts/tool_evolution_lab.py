#!/usr/bin/env python3
"""Controlled lab for evaluating tool-evolution candidates before integration.

The harness is read-only toward production. It measures in-process hot paths,
runs a deterministic stdin->JSON contract against a Python CLI baseline and an
optional candidate command, applies explicit gates, and writes only a lab
report under logs/lab/.
"""

from __future__ import annotations

import argparse
import json
import math
import os
import platform
import shlex
import statistics
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional

PROJECT_ROOT = Path(__file__).resolve().parent.parent
OPERATOR_DIR = PROJECT_ROOT / "operator_ultron"
DEFAULT_OUT = PROJECT_ROOT / "logs" / "lab" / "tool_evolution_latest.json"

CONTRACT_SAMPLES = [
    "",
    "alpha\nbeta\ngamma\n",
    "single line",
    "a\n" * 25 + "end\n",
]
PYTHON_CONTRACT_SCRIPT = (
    "import json, sys\n"
    "text = sys.stdin.read().strip()\n"
    "print(json.dumps({'ok': True, 'chars': len(text), 'lines': len(text.splitlines())}, "
    "separators=(',', ':')))\n"
)

IN_PROCESS_GATE_MS = 5.0
DEFAULT_MIN_SPEEDUP = 2.0
DEFAULT_MIN_SAVINGS_MS = 10.0


def _utc_now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def baseline_contract(text: str) -> Dict[str, Any]:
    """Reference contract shared by the Python CLI and native candidates."""
    clean = str(text or "").strip()
    return {"ok": True, "chars": len(clean), "lines": len(clean.splitlines())}


def parse_contract_output(raw: str) -> Dict[str, Any]:
    data = json.loads(raw)
    if not isinstance(data, dict):
        raise ValueError("candidate output must be a JSON object")
    return {
        "ok": bool(data.get("ok")),
        "chars": int(data.get("chars")),
        "lines": int(data.get("lines")),
    }


def _stats(samples: List[float]) -> Dict[str, Optional[float]]:
    if not samples:
        return {
            "samples": 0,
            "p50_ms": None,
            "p95_ms": None,
            "mean_ms": None,
            "min_ms": None,
            "max_ms": None,
        }
    ordered = sorted(samples)
    p95_index = max(0, math.ceil(len(ordered) * 0.95) - 1)
    return {
        "samples": len(ordered),
        "p50_ms": round(statistics.median(ordered), 4),
        "p95_ms": round(ordered[p95_index], 4),
        "mean_ms": round(statistics.mean(ordered), 4),
        "min_ms": round(ordered[0], 4),
        "max_ms": round(ordered[-1], 4),
    }


def measure_callable(
    fn: Callable[[], Any],
    iterations: int = 200,
    warmup: int = 20,
) -> Dict[str, Optional[float]]:
    iterations = max(1, int(iterations))
    warmup = max(0, int(warmup))
    for _ in range(warmup):
        fn()
    samples: List[float] = []
    for _ in range(iterations):
        started = time.perf_counter()
        fn()
        samples.append((time.perf_counter() - started) * 1000.0)
    return _stats(samples)


def _run_command(cmd: List[str], input_text: str, timeout: float) -> str:
    proc = subprocess.run(
        cmd,
        input=input_text.encode("utf-8"),
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        timeout=timeout,
        check=False,
    )
    if proc.returncode != 0:
        detail = proc.stderr.decode("utf-8", errors="replace")[:200]
        raise RuntimeError(f"exit {proc.returncode}: {detail}")
    return proc.stdout.decode("utf-8", errors="replace")


def measure_cli_command(
    cmd: List[str],
    *,
    iterations: int = 15,
    warmup: int = 2,
    timeout: float = 10.0,
) -> Dict[str, Any]:
    """Check contract parity on all samples and measure latency on one sample."""
    mismatches: List[Dict[str, Any]] = []
    for index, sample in enumerate(CONTRACT_SAMPLES):
        try:
            got = parse_contract_output(_run_command(cmd, sample, timeout))
            expected = baseline_contract(sample)
            if got != expected:
                mismatches.append({"sample": index, "expected": expected, "got": got})
        except Exception as exc:  # noqa: BLE001 - report measurement failures
            mismatches.append(
                {
                    "sample": index,
                    "error": f"{type(exc).__name__}: {exc}"[:200],
                }
            )

    measure_input = CONTRACT_SAMPLES[1]
    for _ in range(max(0, int(warmup))):
        try:
            _run_command(cmd, measure_input, timeout)
        except Exception:
            break

    samples: List[float] = []
    errors: List[str] = []
    for _ in range(max(1, int(iterations))):
        started = time.perf_counter()
        try:
            _run_command(cmd, measure_input, timeout)
            samples.append((time.perf_counter() - started) * 1000.0)
        except Exception as exc:  # noqa: BLE001 - report measurement failures
            errors.append(f"{type(exc).__name__}: {exc}"[:160])

    return {
        "command": _command_label(cmd),
        "parity": {
            "ok": not mismatches,
            "samples": len(CONTRACT_SAMPLES),
            "mismatches": mismatches[:5],
        },
        "latency": _stats(samples),
        "errors": errors[:3],
    }


def _command_label(cmd: List[str]) -> Dict[str, Any]:
    """Never persist candidate arguments (they could contain sensitive values)."""
    return {"executable": Path(cmd[0]).name if cmd else "", "argc": max(0, len(cmd) - 1)}


def evaluate_candidate_gate(
    python_cli: Dict[str, Any],
    candidate: Dict[str, Any],
    *,
    min_speedup: float = DEFAULT_MIN_SPEEDUP,
    min_savings_ms: float = DEFAULT_MIN_SAVINGS_MS,
) -> Dict[str, Any]:
    """Apply the explicit lab gate; never promotes anything by itself."""
    if not candidate.get("parity", {}).get("ok", False):
        return {
            "decision": "reject_parity",
            "reason": "candidate output differs from the Python contract",
            "speedup": None,
            "savings_ms": None,
        }
    base_p95 = python_cli.get("latency", {}).get("p95_ms")
    cand_p95 = candidate.get("latency", {}).get("p95_ms")
    if not isinstance(base_p95, (int, float)) or not isinstance(cand_p95, (int, float)):
        return {
            "decision": "reject_measurement",
            "reason": "missing latency samples",
            "speedup": None,
            "savings_ms": None,
        }
    if cand_p95 <= 0:
        return {
            "decision": "reject_measurement",
            "reason": "candidate p95 must be positive",
            "speedup": None,
            "savings_ms": None,
        }
    speedup = round(float(base_p95) / float(cand_p95), 3)
    savings_ms = round(float(base_p95) - float(cand_p95), 2)
    if speedup >= float(min_speedup) and savings_ms >= float(min_savings_ms):
        decision = "candidate_for_shadow"
        reason = (
            f"parity ok; p95 {speedup}x faster and {savings_ms} ms saved "
            "(shadow test only, no automatic integration)"
        )
    else:
        decision = "reject_no_measurable_gain"
        reason = (
            f"parity ok but p95 speedup {speedup}x / savings {savings_ms} ms "
            f"below gate ({min_speedup}x and {min_savings_ms} ms)"
        )
    return {
        "decision": decision,
        "reason": reason,
        "speedup": speedup,
        "savings_ms": savings_ms,
    }


def measure_process_command(
    cmd: List[str],
    *,
    iterations: int = 5,
    warmup: int = 1,
    timeout: float = 10.0,
) -> Dict[str, Any]:
    """Measure a real, non-contract CLI/process spawn (no JSON parity check)."""
    for _ in range(max(0, int(warmup))):
        try:
            _run_command(cmd, "", timeout)
        except Exception:
            break
    samples: List[float] = []
    errors: List[str] = []
    for _ in range(max(1, int(iterations))):
        started = time.perf_counter()
        try:
            proc = subprocess.run(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                timeout=timeout,
                check=False,
            )
            samples.append((time.perf_counter() - started) * 1000.0)
            if proc.returncode != 0:
                errors.append(f"exit {proc.returncode}")
        except Exception as exc:  # noqa: BLE001 - report measurement failures
            errors.append(f"{type(exc).__name__}: {exc}"[:160])
    return {
        "command": _command_label(cmd),
        "latency": _stats(samples),
        "errors": errors[:3],
    }


def collect_process_probes(
    *,
    iterations: int = 5,
    warmup: int = 1,
    include_qna: bool = True,
) -> Dict[str, Any]:
    """Measure real project process bottlenecks instead of the synthetic contract."""
    probes: Dict[str, Any] = {}
    if sys.platform == "darwin":
        for name, label in (
            ("launchd_state_swarm", "com.sommelier.swarm"),
            ("launchd_state_freellm", "com.sommelier.freellm"),
        ):
            probes[name] = measure_process_command(
                ["launchctl", "print", f"gui/{os.getuid()}/{label}"],
                iterations=iterations,
                warmup=warmup,
                timeout=5.0,
            )
    if include_qna:
        python = OPERATOR_DIR / ".venv" / "bin" / "python"
        script = OPERATOR_DIR / "scripts" / "qna_eval.py"
        if python.exists() and script.exists():
            probes["qna_eval_prompt_only"] = measure_process_command(
                [str(python), str(script), "--prompt-only", "--json"],
                iterations=max(1, min(int(iterations), 3)),
                warmup=warmup,
                timeout=30.0,
            )
    return {
        "note": (
            "Real CLI/process paths measured as-is; these are candidates to "
            "justify (or rule out) a native/GUI replacement."
        ),
        "probes": probes,
    }


def collect_hotpaths(
    iterations: int = 200,
    warmup: int = 20,
) -> Dict[str, Any]:
    """Measure real in-process paths; CLI workers cannot beat sub-ms callables."""
    if str(PROJECT_ROOT) not in sys.path:
        sys.path.insert(0, str(PROJECT_ROOT))
    if str(OPERATOR_DIR) not in sys.path:
        sys.path.insert(0, str(OPERATOR_DIR))
    try:
        from core.tool_audit import sanitize_params
        from core.tool_policy import evaluate_policy
        from swarm.decision_feedback import title_similarity
    except Exception as exc:  # noqa: BLE001 - lab must report import problems
        return {"error": f"{type(exc).__name__}: {exc}"[:200]}

    probes: Dict[str, Callable[[], Any]] = {
        "tool_policy_allow": lambda: evaluate_policy("workspace_recall", {"query": "test"}),
        "tool_policy_confirm": lambda: evaluate_policy("unknown_tool", {"x": 1}),
        "tool_audit_sanitize": lambda: sanitize_params(
            {"token": "x", "query": "hello", "nested": {"password": "y"}}
        ),
        "decision_title_similarity": lambda: title_similarity(
            "Fix table RLS", "Fix table RLS policy"
        ),
    }
    results = {
        name: measure_callable(fn, iterations=iterations, warmup=warmup)
        for name, fn in probes.items()
    }
    p95_values = [
        float(entry["p95_ms"])
        for entry in results.values()
        if isinstance(entry.get("p95_ms"), (int, float))
    ]
    return {
        "in_process_gate_ms": IN_PROCESS_GATE_MS,
        "all_below_cli_gate": bool(p95_values) and all(
            value < IN_PROCESS_GATE_MS for value in p95_values
        ),
        "probes": results,
    }


def run_lab(
    *,
    candidate_cmd: Optional[List[str]] = None,
    iterations: int = 15,
    warmup: int = 2,
    hotpath_iterations: int = 200,
    hotpath_warmup: int = 20,
    timeout: float = 10.0,
    min_speedup: float = DEFAULT_MIN_SPEEDUP,
    min_savings_ms: float = DEFAULT_MIN_SAVINGS_MS,
    include_hotpaths: bool = True,
    include_process_probes: bool = False,
    process_probe_iterations: int = 5,
) -> Dict[str, Any]:
    python_cli = measure_cli_command(
        [sys.executable, "-c", PYTHON_CONTRACT_SCRIPT],
        iterations=iterations,
        warmup=warmup,
        timeout=timeout,
    )
    candidate: Optional[Dict[str, Any]] = None
    gate: Optional[Dict[str, Any]] = None
    if candidate_cmd:
        candidate = measure_cli_command(
            candidate_cmd,
            iterations=iterations,
            warmup=warmup,
            timeout=timeout,
        )
        gate = evaluate_candidate_gate(
            python_cli,
            candidate,
            min_speedup=min_speedup,
            min_savings_ms=min_savings_ms,
        )

    report: Dict[str, Any] = {
        "timestamp": _utc_now(),
        "python": platform.python_version(),
        "platform": platform.platform(),
        "thresholds": {
            "in_process_gate_ms": IN_PROCESS_GATE_MS,
            "min_speedup": min_speedup,
            "min_savings_ms": min_savings_ms,
        },
        "hotpaths": (
            collect_hotpaths(iterations=hotpath_iterations, warmup=hotpath_warmup)
            if include_hotpaths
            else {"skipped": True}
        ),
        "process_probes": (
            collect_process_probes(
                iterations=process_probe_iterations,
                warmup=1,
            )
            if include_process_probes
            else {"skipped": True}
        ),
        "cli_probe": {
            "contract": "stdin text -> {ok, chars, lines}",
            "samples": len(CONTRACT_SAMPLES),
            "python_cli": python_cli,
            "candidate": candidate,
        },
        "gate": gate,
        "decision": (
            gate["decision"]
            if gate
            else "baseline_only"
        ),
        "note": "Lab only: no production files are changed and no candidate is auto-integrated.",
    }
    return report


def write_report(report: Dict[str, Any], out_path: Path) -> Path:
    out_path = Path(out_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    tmp = out_path.with_name(out_path.name + ".tmp")
    tmp.write_text(
        json.dumps(report, ensure_ascii=False, indent=2, default=str),
        encoding="utf-8",
    )
    os.replace(tmp, out_path)
    return out_path


def _print_summary(report: Dict[str, Any], out_path: Optional[Path]) -> None:
    print(f"Tool-Evolution-Lab ({report['timestamp']})")
    hotpaths = report.get("hotpaths") or {}
    if isinstance(hotpaths.get("probes"), dict):
        for name, entry in hotpaths["probes"].items():
            print(f"  hotpath {name}: p50={entry.get('p50_ms')} ms, p95={entry.get('p95_ms')} ms")
        print(f"  in_process_gate: below {IN_PROCESS_GATE_MS} ms = {hotpaths.get('all_below_cli_gate')}")
    elif hotpaths:
        print(f"  hotpaths: {hotpaths}")
    process_probes = (report.get("process_probes") or {}).get("probes") or {}
    for name, entry in process_probes.items():
        latency = entry.get("latency") or {}
        print(
            f"  process {name}: p50={latency.get('p50_ms')} ms, "
            f"p95={latency.get('p95_ms')} ms, errors={len(entry.get('errors') or [])}"
        )
    cli = report.get("cli_probe") or {}
    base = (cli.get("python_cli") or {}).get("latency") or {}
    cand = (cli.get("candidate") or {}).get("latency") or {}
    line = f"  python_cli p95={base.get('p95_ms')} ms"
    if cli.get("candidate"):
        line += f", candidate p95={cand.get('p95_ms')} ms"
        gate = report.get("gate") or {}
        line += (
            f", speedup={gate.get('speedup')}x, savings={gate.get('savings_ms')} ms, "
            f"gate={gate.get('decision')}"
        )
    print(line)
    if out_path is not None:
        print(f"  Report: {out_path}")


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="Run the tool-evolution lab (read-only).")
    parser.add_argument(
        "--candidate-cmd",
        default="",
        help="Candidate command reading stdin text and writing JSON {ok, chars, lines}.",
    )
    parser.add_argument("--iterations", type=int, default=15)
    parser.add_argument("--warmup", type=int, default=2)
    parser.add_argument("--hotpath-iterations", type=int, default=200)
    parser.add_argument("--hotpath-warmup", type=int, default=20)
    parser.add_argument("--timeout", type=float, default=10.0)
    parser.add_argument("--min-speedup", type=float, default=DEFAULT_MIN_SPEEDUP)
    parser.add_argument("--min-savings-ms", type=float, default=DEFAULT_MIN_SAVINGS_MS)
    parser.add_argument("--out", type=Path, default=DEFAULT_OUT)
    parser.add_argument(
        "--process-probes",
        action="store_true",
        help="Also measure real project process spawns (launchctl, qna_eval).",
    )
    parser.add_argument(
        "--process-iterations",
        type=int,
        default=5,
        help="Iterations for process probes (default: 5; qna_eval is capped at 3).",
    )
    parser.add_argument("--no-write", action="store_true")
    parser.add_argument("--json", action="store_true", help="Print the report as JSON.")
    args = parser.parse_args(argv)

    candidate_cmd = shlex.split(args.candidate_cmd) if args.candidate_cmd else None
    report = run_lab(
        candidate_cmd=candidate_cmd,
        iterations=args.iterations,
        warmup=args.warmup,
        hotpath_iterations=args.hotpath_iterations,
        hotpath_warmup=args.hotpath_warmup,
        timeout=args.timeout,
        min_speedup=args.min_speedup,
        min_savings_ms=args.min_savings_ms,
        include_process_probes=args.process_probes,
        process_probe_iterations=args.process_iterations,
    )
    out_path = None
    if not args.no_write:
        out_path = write_report(report, args.out)
    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2, default=str))
    else:
        _print_summary(report, out_path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
