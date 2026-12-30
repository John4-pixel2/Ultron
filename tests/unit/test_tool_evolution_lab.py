from __future__ import annotations

import importlib.util
import json
import sys
import tempfile
import unittest
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
LAB_PATH = PROJECT_ROOT / "scripts" / "tool_evolution_lab.py"


def _load_lab():
    spec = importlib.util.spec_from_file_location("tool_evolution_lab", LAB_PATH)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class ToolEvolutionLabTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.lab = _load_lab()

    def test_contract_counts_trimmed_text_and_lines(self):
        self.assertEqual(
            self.lab.baseline_contract("a\nb\n"),
            {"ok": True, "chars": 3, "lines": 2},
        )
        self.assertEqual(
            self.lab.baseline_contract("   "),
            {"ok": True, "chars": 0, "lines": 0},
        )

    def test_gate_promotes_only_clear_parity_win(self):
        base = {"latency": {"p95_ms": 100.0}}
        candidate = {
            "parity": {"ok": True},
            "latency": {"p95_ms": 20.0},
        }
        gate = self.lab.evaluate_candidate_gate(base, candidate)
        self.assertEqual(gate["decision"], "candidate_for_shadow")
        self.assertEqual(gate["speedup"], 5.0)
        self.assertEqual(gate["savings_ms"], 80.0)

        bad_parity = self.lab.evaluate_candidate_gate(
            base,
            {"parity": {"ok": False}, "latency": {"p95_ms": 1.0}},
        )
        self.assertEqual(bad_parity["decision"], "reject_parity")

        too_slow = self.lab.evaluate_candidate_gate(
            base,
            {"parity": {"ok": True}, "latency": {"p95_ms": 80.0}},
        )
        self.assertEqual(too_slow["decision"], "reject_no_measurable_gain")

    def test_run_lab_writes_report_and_never_leaks_command_args(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            candidate = root / "candidate.py"
            candidate.write_text(
                "import json, sys\n"
                "text = sys.stdin.read().strip()\n"
                "print(json.dumps({'ok': True, 'chars': len(text), 'lines': len(text.splitlines())}, "
                "separators=(',', ':')))\n",
                encoding="utf-8",
            )
            report = self.lab.run_lab(
                candidate_cmd=[sys.executable, str(candidate), "--fake-secret-token"],
                iterations=1,
                warmup=0,
                include_hotpaths=False,
            )
            self.assertEqual(report["decision"], "reject_no_measurable_gain")
            self.assertTrue(report["cli_probe"]["candidate"]["parity"]["ok"])
            self.assertEqual(
                report["cli_probe"]["candidate"]["command"],
                {"executable": Path(sys.executable).name, "argc": 2},
            )
            self.assertNotIn("--fake-secret-token", json.dumps(report))
            out = self.lab.write_report(report, root / "latest.json")
            saved = json.loads(out.read_text(encoding="utf-8"))
            self.assertEqual(saved["decision"], report["decision"])
            self.assertTrue(saved["cli_probe"]["python_cli"]["latency"]["samples"] >= 1)

    def test_run_lab_can_include_real_process_probes(self):
        from unittest import mock

        fake = {
            "probes": {
                "launchd_state_swarm": {
                    "command": {"executable": "launchctl", "argc": 2},
                    "latency": {"p50_ms": 50.0, "p95_ms": 80.0},
                    "errors": [],
                }
            }
        }
        with tempfile.TemporaryDirectory() as tmp:
            with mock.patch.object(
                self.lab, "collect_process_probes", return_value=fake
            ) as mocked:
                report = self.lab.run_lab(
                    candidate_cmd=[sys.executable, "-c", "pass"],
                    iterations=1,
                    warmup=0,
                    include_hotpaths=False,
                    include_process_probes=True,
                    process_probe_iterations=2,
                )
            mocked.assert_called_once_with(iterations=2, warmup=1)
        self.assertEqual(report["process_probes"], fake)
        self.assertEqual(
            report["process_probes"]["probes"]["launchd_state_swarm"]["command"],
            {"executable": "launchctl", "argc": 2},
        )

    def test_run_lab_rejects_wrong_candidate_output(self):
        with tempfile.TemporaryDirectory() as tmp:
            candidate = Path(tmp) / "wrong.py"
            candidate.write_text("print('not json')\n", encoding="utf-8")
            report = self.lab.run_lab(
                candidate_cmd=[sys.executable, str(candidate)],
                iterations=1,
                warmup=0,
                include_hotpaths=False,
            )
            self.assertEqual(report["decision"], "reject_parity")
            self.assertFalse(report["cli_probe"]["candidate"]["parity"]["ok"])
            self.assertTrue(report["cli_probe"]["candidate"]["parity"]["mismatches"])


if __name__ == "__main__":
    unittest.main()
