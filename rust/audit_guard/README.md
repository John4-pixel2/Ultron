# audit-guard (Lab prototype)

Read-only lab prototype: a small Rust CLI that verifies the hash-chained
`operator_ultron` tool audit log and redacts secret-looking values with the
same rules as `operator_ultron/core/tool_audit.py`.

**Status: lab-only, not wired into production.** Do not replace the in-process
Python redaction path with this process; use it only for batch/CI/offline
verification or redaction where no Python process is loaded.

## Build / use

```sh
cd operator_ultron/rust/audit_guard
cargo build --release --offline
./target/release/audit-guard verify ../../logs/ultron/tool_audit.jsonl
printf '%s' '{"token":"x"}' | ./target/release/audit-guard redact
./target/release/audit-guard redact --lines big.jsonl
```

`verify` prints one JSON line `{ok, entries, message}`; exit `0` = verified,
`1` = mismatch/invalid, `2` = usage/read error. `redact` writes canonical JSON
sorted by key, compact separators and UTF-8 (`ensure_ascii=False`).

## Parity notes (important)

- `serde_json` must be built with `float_roundtrip`; without it decimal float
  parsing can be off by one ULP and hash verification/redaction diverges from
  Python (`0.9838237743777563` vs `...64`).
- Float output is normalized to Python's `repr`/`json.dumps` conventions
  (shortest round-trip, fixed/scientific thresholds, two-digit exponent).
- Golden parity is against `sanitize_params` and `verify_chain`; see
  `scripts/lab_eval.py` (random redaction differential, valid/tampered chain
  checks, 20k synthetic entries, latency benchmark).

## Last measured lab run (this machine, 2026-12-30)

- Differential redaction: 250/250 cases byte-identical to Python.
- Real audit log (79 entries): valid parity; 4/4 tamper cases exact message.
- Synthetic chain (20,000 entries): valid + 4/4 tamper parity.
- `verify` 20k: Rust p50 195 ms / p95 254 ms; Python CLI 463 / 538 ms;
  Python in-process 351 / 406 ms. Peak RSS: Rust ~3 MB vs Python ~21 MB.
- Small log (79 entries) `verify`: Rust CLI p50 3.5 ms vs Python in-process
  p50 0.9 ms — process startup makes Rust slower for single/small calls.
- `redact --lines` 20k: Rust p50 78 ms / p95 94 ms; Python CLI 567 / 898 ms.
- Release binary ~1.5 MB. `cargo test`: 4/4. `cargo-clippy`/`cargo-fmt`/
  `cargo-audit` were not installed in the environment; run them before any
  production decision.
