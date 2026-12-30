"""Tests for opt-in end-to-end benchmark setup."""

import asyncio
import sys
import unittest
from pathlib import Path
from unittest.mock import AsyncMock, Mock, patch

from scripts.benchmark_e2e import (
    _benchmark_external,
    _benchmark_local,
    _measure,
    main,
)


class TestE2EBenchmark(unittest.TestCase):
    def test_measure_returns_percentiles_and_warmup(self):
        async def run():
            async def operation():
                return {"success": True}

            clock_values = [
                0.0,
                0.01,
                1.0,
                1.2,
                2.0,
                2.4,
                3.0,
                3.8,
                4.0,
                4.9,
            ]
            with patch(
                "scripts.benchmark_e2e.time.perf_counter",
                side_effect=clock_values,
            ):
                result = await _measure(
                    operation,
                    iterations=4,
                    warmup=1,
                    timeout_seconds=1.0,
                )

            self.assertAlmostEqual(result[0], 600.0)
            self.assertAlmostEqual(result[2], 600.0)
            self.assertAlmostEqual(result[3], 900.0)
            self.assertAlmostEqual(result[4], 900.0)
            self.assertAlmostEqual(result[5], 10.0)
            self.assertEqual(result[6], 0)
            self.assertEqual(result[7], 0)

        asyncio.run(run())

    def test_partial_sample_failure_marks_benchmark_failed(self):
        async def run():
            calls = 0

            async def operation():
                nonlocal calls
                calls += 1
                if calls == 1:
                    raise RuntimeError("provider failure")
                return {"success": True}

            return await _measure(
                operation,
                iterations=2,
                warmup=0,
                timeout_seconds=1.0,
            )

        result = asyncio.run(run())
        self.assertEqual(result[7], 1)

    def test_cli_spawns_isolated_child_process(self):
        completed = Mock(returncode=0)
        with patch(
            "scripts.benchmark_e2e.subprocess.run",
            return_value=completed,
        ) as run, patch(
            "sys.argv",
            ["benchmark_e2e.py", "--scenario", "local"],
        ):
            exit_code = main()

        self.assertEqual(exit_code, 0)
        command = run.call_args.args[0]
        self.assertEqual(command[0], sys.executable)
        self.assertEqual(command[1], str(Path(__file__).resolve().parents[3] / "scripts" / "benchmark_e2e.py"))
        self.assertEqual(command[2], "--isolated-run")
        self.assertEqual(command[3:], ["--scenario", "local"])

    def test_local_benchmark_uses_real_swarm_entrypoint(self):
        async def run():
            with patch(
                "scripts.benchmark_e2e.execute_swarm_command",
                AsyncMock(return_value={"success": True}),
            ) as execute:
                result = await _benchmark_local(
                    iterations=1,
                    warmup=0,
                    timeout_seconds=1.0,
                )
            self.assertEqual(result.status, "passed")
            execute.assert_awaited_once()

        asyncio.run(run())

    def test_external_benchmark_skips_without_api_key(self):
        async def run():
            with patch.dict(
                "os.environ",
                {"GROQ_API_KEY": "", "FREE_LLM_API_KEY": ""},
                clear=False,
            ):
                result = await _benchmark_external(
                    provider="auto",
                    iterations=1,
                    warmup=0,
                    timeout_seconds=1.0,
                )
            self.assertEqual(result.status, "skipped")

        asyncio.run(run())

    def test_external_benchmark_rejects_simulation_fallback(self):
        async def run():
            client = Mock()
            client.is_available.return_value = True
            client.get_text_response = AsyncMock(return_value={
                "success": True,
                "provider": "simulation",
                "retry_count": 2,
                "error_type": "rate_limit",
            })
            client.client.close = AsyncMock()
            with patch.dict(
                "os.environ",
                {"GROQ_API_KEY": "test-key"},
                clear=False,
            ), patch(
                "scripts.benchmark_e2e.UnifiedLLMClient",
                return_value=client,
            ) as client_factory:
                result = await _benchmark_external(
                    provider="groq",
                    iterations=1,
                    warmup=0,
                    timeout_seconds=1.0,
                    model="openai/gpt-oss-20b",
                )
            self.assertEqual(result.status, "failed")
            self.assertEqual(result.retry_count, 2)
            self.assertEqual(result.error_type, "rate_limit")
            self.assertEqual(
                client_factory.call_args.kwargs["model"],
                "openai/gpt-oss-20b",
            )

        asyncio.run(run())


if __name__ == "__main__":
    unittest.main()
