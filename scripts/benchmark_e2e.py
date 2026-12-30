"""Run opt-in end-to-end Master Sommelier benchmarks."""

import argparse
import asyncio
import json
import math
import os
import statistics
import subprocess
import sys
import time
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Awaitable, Callable, Optional

PROJECT_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from src.ai.commands.enhanced_swarm_command import execute_swarm_command
from src.ai.unified_llm_client import LLMProvider, UnifiedLLMClient
from src.core.metrics_manager import wait_for_background_tasks


@dataclass
class E2EResult:
    name: str
    status: str
    iterations: int
    median_ms: Optional[float]
    maximum_ms: Optional[float]
    p50_ms: Optional[float] = None
    p95_ms: Optional[float] = None
    p99_ms: Optional[float] = None
    warmup_ms: Optional[float] = None
    timeout_count: int = 0
    error_count: int = 0
    retry_count: int = 0
    error_type: Optional[str] = None
    provider: Optional[str] = None
    model: Optional[str] = None
    error: Optional[str] = None


def _provider_config(provider: str) -> tuple[Optional[LLMProvider], Optional[str]]:
    """Resolve provider and API key without exposing secrets."""
    if provider == "groq":
        return LLMProvider.GROQ, os.getenv("GROQ_API_KEY")
    if provider == "freellmapi":
        return LLMProvider.FREE_LLM_API, os.getenv("FREE_LLM_API_KEY")

    if os.getenv("GROQ_API_KEY"):
        return LLMProvider.GROQ, os.getenv("GROQ_API_KEY")
    if os.getenv("FREE_LLM_API_KEY"):
        return LLMProvider.FREE_LLM_API, os.getenv("FREE_LLM_API_KEY")
    return None, None


async def _measure(
    operation: Callable[[], Awaitable[object]],
    iterations: int,
    warmup: int,
    timeout_seconds: float,
) -> tuple[float, float, float, float, float, Optional[float], int, int]:
    """Measure operation latency with warmup and per-call timeout."""
    warmup_samples = []
    for _ in range(warmup):
        start = time.perf_counter()
        await asyncio.wait_for(operation(), timeout_seconds)
        warmup_samples.append((time.perf_counter() - start) * 1000)

    samples = []
    timeout_count = 0
    error_count = 0
    for _ in range(iterations):
        start = time.perf_counter()
        try:
            await asyncio.wait_for(operation(), timeout_seconds)
            samples.append((time.perf_counter() - start) * 1000)
        except asyncio.TimeoutError:
            timeout_count += 1
            error_count += 1
        except Exception:
            error_count += 1

    if not samples:
        raise RuntimeError(
            f"No successful samples (timeouts={timeout_count}, errors={error_count})"
        )

    sorted_samples = sorted(samples)
    p50 = statistics.median(sorted_samples)
    p95 = sorted_samples[max(0, math.ceil(len(sorted_samples) * 0.95) - 1)]
    p99 = sorted_samples[max(0, math.ceil(len(sorted_samples) * 0.99) - 1)]
    warmup_ms = statistics.median(warmup_samples) if warmup_samples else None
    return (
        p50,
        max(samples),
        p50,
        p95,
        p99,
        warmup_ms,
        timeout_count,
        error_count,
    )


async def _benchmark_local(
    iterations: int,
    warmup: int,
    timeout_seconds: float,
) -> E2EResult:
    """Benchmark the real Swarm -> Master Sommelier path."""
    prompt = "/swarm ask Sommelier What are our next steps?"

    async def operation():
        result = await execute_swarm_command(prompt)
        if not isinstance(result, dict) or not result.get("success"):
            raise RuntimeError(
                result.get("error", "Swarm command returned no success")
                if isinstance(result, dict)
                else "Swarm command returned an invalid result"
            )
        return result

    try:
        (
            median_ms,
            maximum_ms,
            p50_ms,
            p95_ms,
            p99_ms,
            warmup_ms,
            timeout_count,
            error_count,
        ) = await _measure(
            operation,
            iterations,
            warmup,
            timeout_seconds,
        )
        return E2EResult(
            name="local_swarm_master_sommelier",
            status=(
                "failed"
                if timeout_count or error_count
                else "passed"
            ),
            iterations=iterations,
            median_ms=median_ms,
            maximum_ms=maximum_ms,
            p50_ms=p50_ms,
            p95_ms=p95_ms,
            p99_ms=p99_ms,
            warmup_ms=warmup_ms,
            timeout_count=timeout_count,
            error_count=error_count,
            provider="local",
            error=(
                "Partial benchmark failures"
                if timeout_count or error_count
                else None
            ),
        )
    except Exception as error:
        return E2EResult(
            name="local_swarm_master_sommelier",
            status="failed",
            iterations=iterations,
            median_ms=None,
            maximum_ms=None,
            provider="local",
            error=str(error),
        )


async def _benchmark_external(
    provider: str,
    iterations: int,
    warmup: int,
    timeout_seconds: float,
    model: Optional[str] = None,
) -> E2EResult:
    """Benchmark the current external UnifiedLLMClient."""
    provider_enum, api_key = _provider_config(provider)
    if provider_enum is None:
        return E2EResult(
            name="external_unified_llm",
            status="skipped",
            iterations=iterations,
            median_ms=None,
            maximum_ms=None,
            error="No external API key configured",
        )

    client = UnifiedLLMClient(
        model=model,
        api_key=api_key,
        enable_cost_tracking=False,
        force_provider=provider_enum,
    )
    last_result = {}
    if not client.is_available():
        return E2EResult(
            name="external_unified_llm",
            status="failed",
            iterations=iterations,
            median_ms=None,
            maximum_ms=None,
            provider=provider_enum.value,
            model=client.model,
            retry_count=last_result.get("retry_count", 0),
            error_type=last_result.get("error_type"),
            error="UnifiedLLMClient provider is unavailable",
        )

    async def operation():
        nonlocal last_result
        result = await client.get_text_response(
            "Answer concisely and accurately.",
            "What are our next steps?",
        )
        last_result = result
        if not result.get("success") or result.get("provider") == "simulation":
            raise RuntimeError(
                f"External provider returned no real answer: {result.get('provider')}"
            )
        return result

    try:
        (
            median_ms,
            maximum_ms,
            p50_ms,
            p95_ms,
            p99_ms,
            warmup_ms,
            timeout_count,
            error_count,
        ) = await _measure(
            operation,
            iterations,
            warmup,
            timeout_seconds,
        )
        return E2EResult(
            name="external_unified_llm",
            status=(
                "failed"
                if timeout_count or error_count
                else "passed"
            ),
            iterations=iterations,
            median_ms=median_ms,
            maximum_ms=maximum_ms,
            p50_ms=p50_ms,
            p95_ms=p95_ms,
            p99_ms=p99_ms,
            warmup_ms=warmup_ms,
            timeout_count=timeout_count,
            error_count=error_count,
            provider=provider_enum.value,
            model=client.model,
            retry_count=last_result.get("retry_count", 0),
            error_type=last_result.get("error_type"),
            error=(
                "Partial benchmark failures"
                if timeout_count or error_count
                else None
            ),
        )
    except Exception as error:
        return E2EResult(
            name="external_unified_llm",
            status="failed",
            iterations=iterations,
            median_ms=None,
            maximum_ms=None,
            provider=provider_enum.value,
            model=client.model,
            retry_count=last_result.get("retry_count", 0),
            error_type=last_result.get("error_type"),
            error=str(error),
        )
    finally:
        close = getattr(client.client, "close", None)
        if close:
            await close()


async def run_e2e_benchmarks(
    scenario: str,
    provider: str,
    iterations: int,
    warmup: int,
    timeout_seconds: float,
    model: Optional[str] = None,
) -> list[E2EResult]:
    """Run selected end-to-end benchmark scenarios."""
    from src.core.db import db

    try:
        results = []
        if scenario in {"local", "both"}:
            results.append(
                await _benchmark_local(iterations, warmup, timeout_seconds)
            )
        if scenario in {"external", "both"}:
            results.append(
                await _benchmark_external(
                    provider,
                    iterations,
                    warmup,
                    timeout_seconds,
                    model,
                )
            )
        return results
    finally:
        await wait_for_background_tasks()
        await db.close()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--scenario",
        choices=["local", "external", "both"],
        default="local",
    )
    parser.add_argument(
        "--provider",
        choices=["auto", "groq", "freellmapi"],
        default="auto",
    )
    parser.add_argument("--iterations", type=int, default=3)
    parser.add_argument("--warmup", type=int, default=1)
    parser.add_argument("--timeout", type=float, default=30.0)
    parser.add_argument("--model")
    parser.add_argument("--require-external", action="store_true")
    parser.add_argument("--isolated-run", action="store_true", help=argparse.SUPPRESS)
    args = parser.parse_args()

    if not args.isolated_run:
        child_args = [
            sys.executable,
            str(Path(__file__).resolve()),
            "--isolated-run",
            *sys.argv[1:],
        ]
        completed = subprocess.run(child_args)
        return completed.returncode

    results = asyncio.run(
        run_e2e_benchmarks(
            scenario=args.scenario,
            provider=args.provider,
            iterations=args.iterations,
            warmup=args.warmup,
            timeout_seconds=args.timeout,
            model=args.model,
        )
    )
    print(json.dumps([asdict(result) for result in results], indent=2))
    sys.stdout.flush()
    sys.stderr.flush()

    failed = any(result.status == "failed" for result in results)
    external_skipped = any(
        result.name == "external_unified_llm" and result.status == "skipped"
        for result in results
    )
    if failed or (args.require_external and external_skipped):
        os._exit(1)
    os._exit(0)


if __name__ == "__main__":
    raise SystemExit(main())
