from __future__ import annotations

import importlib.util
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

OPERATOR_DIR = Path(__file__).resolve().parent.parent
QNA_EVAL_PATH = OPERATOR_DIR / "scripts" / "qna_eval.py"
if str(OPERATOR_DIR) not in sys.path:
    sys.path.insert(0, str(OPERATOR_DIR))


def _load_qna_eval():
    spec = importlib.util.spec_from_file_location("qna_eval_learning", QNA_EVAL_PATH)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class _FakeResponse:
    status = 200

    def __init__(self, payload):
        self._payload = json.dumps(payload).encode("utf-8")

    def read(self):
        return self._payload

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False


class EvalComparisonTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.qna_eval = _load_qna_eval()

    def _result(self, score_pct, cases, ts="2026-12-19T10:00:00+00:00"):
        return {
            "timestamp": ts,
            "mode": "prompt-only",
            "mode_key": "prompt",
            "threshold": 0.8,
            "score": score_pct / 100.0,
            "score_pct": score_pct,
            "passed_cases": sum(1 for c in cases if c.get("passed")),
            "total_cases": len(cases),
            "low_coverage": any(not c.get("passed") for c in cases),
            "low_cases": [c["id"] for c in cases if not c.get("passed")],
            "cases": cases,
        }

    def test_first_run_has_no_comparison_and_sets_trend(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)
            result = self._result(100.0, [{"id": "a", "passed": True, "score": 1.0}])
            path = self.qna_eval.write_result(result, out)
            saved = json.loads(path.read_text(encoding="utf-8"))
            self.assertIsNone(saved["comparison"]["delta_pct"])
            self.assertFalse(saved["comparison"]["regression"])
            self.assertEqual(len(saved["trend"]), 1)

    def test_comparison_detects_delta_and_regression(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)
            first = self._result(100.0, [{"id": "a", "passed": True, "score": 1.0}])
            self.qna_eval.write_result(first, out)
            second = self._result(
                50.0,
                [{"id": "a", "passed": False, "score": 0.5}],
                ts="2026-12-19T11:00:00+00:00",
            )
            path = self.qna_eval.write_result(second, out)
            saved = json.loads(path.read_text(encoding="utf-8"))
            comparison = saved["comparison"]
            self.assertEqual(comparison["previous_score_pct"], 100.0)
            self.assertEqual(comparison["delta_pct"], -50.0)
            self.assertTrue(comparison["regression"])
            self.assertEqual(comparison["regressed_cases"], ["a"])
            self.assertEqual(len(saved["trend"]), 2)

    def test_summary_includes_comparison(self):
        result = self._result(100.0, [{"id": "a", "passed": True, "score": 1.0}])
        result["comparison"] = {"delta_pct": -3.0, "regression": True}
        info = self.qna_eval.summary(result)
        self.assertEqual(info["comparison"]["delta_pct"], -3.0)

    def test_parse_judge_json_variants(self):
        parsed = self.qna_eval._parse_judge_json('```json\n{"score": 80, "reason": "ok"}\n```')
        self.assertEqual(parsed["score"], 0.8)
        parsed2 = self.qna_eval._parse_judge_json('Answer: {"score": 0.4, "reason": "meh"}')
        self.assertEqual(parsed2["score"], 0.4)
        with self.assertRaises(ValueError):
            self.qna_eval._parse_judge_json("no json")

    def test_live_judge_combines_scores_and_can_fail_case(self):
        case = {
            "id": "c1",
            "question": "Frage?",
            "live_groups": [["alpha"]],
        }
        with mock.patch.object(
            self.qna_eval.urllib.request,
            "urlopen",
            return_value=_FakeResponse({"answer": "alpha beta", "sommelier_consulted": True}),
        ):
            judged = self.qna_eval.evaluate_live_case(
                case, "http://127.0.0.1:8010", "token", judge_fn=lambda q, a: {"ok": True, "score": 0.4}
            )
        self.assertEqual(judged["keyword_score"], 1.0)
        self.assertAlmostEqual(judged["score"], 0.76, places=2)
        self.assertFalse(judged["passed"])
        self.assertIn("judge:0.40", judged["failed_checks"])

        with mock.patch.object(
            self.qna_eval.urllib.request,
            "urlopen",
            return_value=_FakeResponse({"answer": "alpha beta"}),
        ):
            good = self.qna_eval.evaluate_live_case(
                case, "http://127.0.0.1:8010", "token", judge_fn=lambda q, a: {"ok": True, "score": 0.9}
            )
        self.assertTrue(good["passed"])
        self.assertAlmostEqual(good["score"], 0.96, places=2)

        with mock.patch.object(
            self.qna_eval.urllib.request,
            "urlopen",
            return_value=_FakeResponse({"answer": "alpha beta"}),
        ):
            fallback = self.qna_eval.evaluate_live_case(
                case,
                "http://127.0.0.1:8010",
                "token",
                judge_fn=lambda q, a: {"ok": False, "error": "down"},
            )
        self.assertTrue(fallback["passed"])
        self.assertEqual(fallback["score"], 1.0)
        self.assertFalse(fallback["judge"]["ok"])


if __name__ == "__main__":
    unittest.main()
