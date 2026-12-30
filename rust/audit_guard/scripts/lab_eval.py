#!/usr/bin/env python3
"""Lab-only parity + benchmark evaluation for the Rust audit-guard prototype.

- Differential redaction test against Python sanitize_params (synthetic data).
- Chain verification parity against Python verify_chain (valid + tampered).
- CLI latency benchmark on a synthetic audit log and JSONL redaction batch.
Writes nothing except an optional JSON report; uses TemporaryDirectory for
synthetic logs. No real secrets or production logs are touched.
"""
from __future__ import annotations

import argparse
import json
import math
import random
import statistics
import subprocess
import sys
import tempfile
import time
from pathlib import Path

CRATE_DIR = Path(__file__).resolve().parents[1]
OPERATOR_DIR = CRATE_DIR.parents[1]
if str(OPERATOR_DIR) not in sys.path:
    sys.path.insert(0, str(OPERATOR_DIR))

from core.tool_audit import ToolAuditLog, sanitize_params, verify_chain  # noqa: E402

PYTHON = sys.executable


def _stats(samples):
    ordered = sorted(samples)
    return {
        "samples": len(ordered),
        "p50_ms": round(statistics.median(ordered), 3),
        "p95_ms": round(ordered[max(0, math.ceil(len(ordered) * 0.95) - 1)], 3),
        "min_ms": round(ordered[0], 3),
        "max_ms": round(ordered[-1], 3),
    }


def _run(cmd, input_bytes=None, timeout=60):
    started = time.perf_counter()
    proc = subprocess.run(
        cmd,
        input=input_bytes,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        timeout=timeout,
        check=False,
    )
    elapsed = (time.perf_counter() - started) * 1000.0
    return proc, elapsed


def _bench(fn, iterations, warmup=1):
    for _ in range(warmup):
        fn()
    samples = []
    for _ in range(iterations):
        started = time.perf_counter()
        fn()
        samples.append((time.perf_counter() - started) * 1000.0)
    return _stats(samples)


def differential_redact(binary: str, cases: list) -> dict:
    failures = []
    for idx, value in enumerate(cases):
        raw = json.dumps(value, ensure_ascii=False).encode("utf-8")
        proc, _ = _run([binary, "redact"], input_bytes=raw)
        expected = json.dumps(
            sanitize_params(value),
            sort_keys=True,
            separators=(",", ":"),
            ensure_ascii=False,
        )
        got = proc.stdout.decode("utf-8", errors="replace").strip()
        if proc.returncode != 0 or got != expected:
            failures.append(
                {
                    "case": idx,
                    "returncode": proc.returncode,
                    "expected_head": expected[:200],
                    "got_head": got[:200],
                }
            )
            if len(failures) >= 3:
                break
    return {"cases": len(cases), "failures": failures, "parity_ok": not failures}


def differential_verify(binary: str, path: Path) -> dict:
    py_ok, py_msg = verify_chain(path)
    proc, _ = _run([binary, "verify", str(path)])
    data = json.loads(proc.stdout.decode("utf-8"))
    base_ok = (
        proc.returncode == 0
        and data.get("ok") == py_ok
        and data.get("message") == py_msg
    )
    lines = path.read_text(encoding="utf-8").splitlines()
    tampered_results = []
    for label, mutate in (
        ("params", lambda rec: rec["params"].__setitem__("tampered", True)),
        ("seq", lambda rec: rec.__setitem__("seq", rec["seq"] + 1)),
        ("prev_hash", lambda rec: rec.__setitem__("prev_hash", "deadbeef")),
        ("hash", lambda rec: rec.__setitem__("hash", "0" * 64)),
    ):
        rec = json.loads(lines[-1])
        mutate(rec)
        bad_lines = lines[:-1] + [
            json.dumps(rec, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
        ]
        with tempfile.NamedTemporaryFile("w", suffix=".jsonl", delete=False, encoding="utf-8") as fh:
            fh.write("\n".join(bad_lines) + "\n")
            bad_path = Path(fh.name)
        try:
            py_bad_ok, py_bad_msg = verify_chain(bad_path)
            proc_bad, _ = _run([binary, "verify", str(bad_path)])
            rust_bad = json.loads(proc_bad.stdout.decode("utf-8"))
            # Error category parity: same ok flag and same prefix before details.
            rust_prefix = str(rust_bad.get("message", "")).split(":", 1)[0]
            py_prefix = py_bad_msg.split(":", 1)[0]
            tampered_results.append(
                {
                    "mutation": label,
                    "python_ok": py_bad_ok,
                    "rust_ok": rust_bad.get("ok"),
                    "message_match": rust_bad.get("message") == py_bad_msg,
                    "prefix_match": rust_prefix == py_prefix,
                    "python_message": py_bad_msg,
                    "rust_message": rust_bad.get("message"),
                    "rust_exit": proc_bad.returncode,
                }
            )
        finally:
            bad_path.unlink(missing_ok=True)
    return {
        "valid_parity_ok": base_ok,
        "python": {"ok": py_ok, "message": py_msg},
        "rust": data,
        "tamper": tampered_results,
        "all_ok": base_ok
        and all((not r["rust_ok"]) and r["prefix_match"] for r in tampered_results),
    }


def fresh_rng_cases(count: int = 250):
    rnd = random.Random(20261230)
    keys = ["a", "ä", "Authorization", "token_x", "api-key", "cookie", "safe", "x" * 40]
    frags = [
        "token=abc",
        "Authorization: Bearer xyz",
        "password: hunter2",
        "normal text",
        "äöü 😀",
        "x" * 320,
        "a\nb\tc",
        "api-key = 123",
        "secret: \"quoted\"",
        "\\slash\"quote",
    ]

    def value(depth=0):
        if depth > 7:
            return "deep"
        kind = rnd.randrange(7)
        if kind == 0:
            return rnd.choice(frags)
        if kind == 1:
            return rnd.choice([0, 1, -1, 2**53, 2**63 - 1, 2**64 - 1])
        if kind == 2:
            return rnd.choice(
                [0.0, -0.0, 1.0, 0.1, 1e16, 1e-5, 1e20, 3.141592653589793]
                + [float(rnd.random()), round(rnd.uniform(-1e6, 1e6), 4)]
            )
        if kind == 3:
            return rnd.choice([True, False, None])
        if kind == 4:
            return [value(depth + 1) for _ in range(rnd.randrange(0, 8))]
        if kind == 5:
            return {rnd.choice(keys): value(depth + 1) for _ in range(rnd.randrange(0, 8))}
        return rnd.randrange(-1000, 1000)

    return [value() for _ in range(count)]


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--binary",
        default=str(CRATE_DIR / "target" / "release" / "audit-guard"),
    )
    parser.add_argument("--entries", type=int, default=20000)
    parser.add_argument("--iterations", type=int, default=5)
    parser.add_argument("--out", default="")
    args = parser.parse_args()

    binary = args.binary
    if not Path(binary).exists():
        print(f"binary not found: {binary}", file=sys.stderr)
        return 2

    report = {"binary": binary}
    report["redact_differential"] = differential_redact(binary, fresh_rng_cases())

    with tempfile.TemporaryDirectory() as tmp:
        tmp_path = Path(tmp)
        real_log = OPERATOR_DIR.parent / "logs" / "ultron" / "tool_audit.jsonl"
        if real_log.exists():
            report["verify_real_log"] = differential_verify(binary, real_log)

        # Synthetic chain built by the Python reference implementation.
        synth = tmp_path / "synth_audit.jsonl"
        log = ToolAuditLog(synth)
        rnd = random.Random(7)
        for i in range(args.entries):
            log.record(
                tool="synthetic_tool",
                parameters={
                    "i": i,
                    "payload": "x" * (40 + (i % 120)),
                    "nested": {"path": f"/tmp/file_{i}.txt", "ok": i % 2 == 0},
                    "duration": round(rnd.random() * 100, 3),
                },
                result="r" * (10 + (i % 50)),
            )
        report["verify_synthetic"] = differential_verify(binary, synth)

        # Large JSONL redaction batch (synthetic secrets/patterns).
        batch = tmp_path / "redact_batch.jsonl"
        with batch.open("w", encoding="utf-8") as fh:
            for i in range(args.entries):
                fh.write(
                    json.dumps(
                        {
                            "i": i,
                            "api_key": f"synthetic-secret-{i}",
                            "message": f"Authorization: Bearer tok{i} and password=hunter{i}",
                            "text": "y" * 120,
                        }
                    )
                    + "\n"
                )
        batch_bytes = batch.read_bytes()

        py_cli = (
            "import json,sys\n"
            "from core.tool_audit import sanitize_params\n"
            "for line in sys.stdin:\n"
            " line=line.strip()\n"
            " if not line: continue\n"
            " v=sanitize_params(json.loads(line))\n"
            " print(json.dumps(v,sort_keys=True,separators=(',',':'),ensure_ascii=False))\n"
        )

        def run_rust_verify():
            proc, _ = _run([binary, "verify", str(synth)])
            assert proc.returncode == 0, proc.stderr[:200]

        def run_py_verify_cli():
            proc, _ = _run(
                [
                    PYTHON,
                    "-c",
                    "import sys; sys.path.insert(0, sys.argv[1]);"
                    "from core.tool_audit import verify_chain;"
                    "ok,msg=verify_chain(sys.argv[2]); print(msg); sys.exit(0 if ok else 1)",
                    str(OPERATOR_DIR),
                    str(synth),
                ]
            )
            assert proc.returncode == 0, proc.stderr[:200]

        def run_py_verify_inproc():
            ok, _ = verify_chain(synth)
            assert ok

        def run_rust_redact():
            proc, _ = _run([binary, "redact", "--lines", str(batch)])
            assert proc.returncode == 0, proc.stderr[:200]

        def run_py_redact_cli():
            proc, _ = _run(
                [PYTHON, "-c", py_cli],
                input_bytes=batch_bytes,
            )
            # The inline script needs operator_ultron on sys.path.
            assert proc.returncode == 0, proc.stderr[:200]

        def run_py_redact_py_path_cli():
            code = (
                "import json,sys; sys.path.insert(0, sys.argv[1]);"
                "from core.tool_audit import sanitize_params\n"
                "for line in sys.stdin:\n"
                " line=line.strip()\n"
                " if not line: continue\n"
                " v=sanitize_params(json.loads(line))\n"
                " print(json.dumps(v,sort_keys=True,separators=(',',':'),ensure_ascii=False))\n"
            )
            proc, _ = _run(
                [PYTHON, "-c", code, str(OPERATOR_DIR)],
                input_bytes=batch_bytes,
            )
            assert proc.returncode == 0, proc.stderr[:200]

        report["bench"] = {
            "entries": args.entries,
            "verify": {
                "rust_cli": _bench(run_rust_verify, args.iterations),
                "python_cli": _bench(run_py_verify_cli, args.iterations),
                "python_inproc": _bench(run_py_verify_inproc, args.iterations),
            },
            "redact_batch": {
                "rust_cli": _bench(run_rust_redact, args.iterations),
                "python_cli": _bench(run_py_redact_py_path_cli, args.iterations),
            },
        }

    text = json.dumps(report, indent=2, ensure_ascii=False)
    if args.out:
        Path(args.out).write_text(text + "\n", encoding="utf-8")
    print(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
