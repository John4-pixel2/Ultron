"""Benchmark critical Master Sommelier milestone paths."""

import argparse
import asyncio
import json
import statistics
import sys
import time
from dataclasses import asdict, dataclass
from pathlib import Path
from unittest.mock import AsyncMock, Mock, patch

PROJECT_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from src.ai.agents.master_sommelier import MasterSommelierAgent
from src.core.qna_validation_engine import QnAValidationEngine
from src.core.swarm_command_parser import SwarmCommandParser


@dataclass
class BenchmarkResult:
    name: str
    iterations: int
    median_ms: float
    maximum_ms: float
    threshold_ms: float

    @property
    def passed(self) -> bool:
        return self.median_ms <= self.threshold_ms


def _benchmark(operation, iterations: int, rounds: int = 5) -> tuple[float, float]:
    """Return median and maximum per-operation milliseconds."""
    samples = []
    operation()
    for _ in range(rounds):
        start = time.perf_counter()
        for _ in range(iterations):
            operation()
        elapsed_ms = (time.perf_counter() - start) * 1000
        samples.append(elapsed_ms / iterations)
    return statistics.median(samples), max(samples)


def _build_master_sommelier() -> MasterSommelierAgent:
    agent = MasterSommelierAgent.__new__(MasterSommelierAgent)
    agent.knowledge = Mock()
    agent.knowledge.search.return_value = []
    agent.last_analysis = {
        "insights": [],
        "timestamp": "2026-12-15T00:00:00",
    }
    agent.project_context = {}
    agent.qna_validator = QnAValidationEngine()
    agent._analyze_intent = Mock(return_value="information_request")
    agent._generate_contextual_response = Mock(
        return_value="Use the tested path. It is safe and verified."
    )
    agent._apply_trust_calibration = Mock(
        return_value="Use the tested path. It is safe and verified."
    )
    agent._generate_suggestions = Mock(return_value=[])
    agent._log_interaction = Mock()
    return agent


async def _benchmark_master_sommelier(
    iterations: int,
    threshold_ms: float,
) -> BenchmarkResult:
    agent = _build_master_sommelier()
    dashboard = Mock()
    dashboard.record_llm_response_time = AsyncMock()
    dashboard.record_qna_validation = AsyncMock()

    async def operation():
        await agent.chat_with_context(
            "How should I proceed?",
            user_context={"source": "benchmark"},
        )

    async def run_once():
        await operation()

    async def measure():
        samples = []
        await run_once()
        for _ in range(5):
            start = time.perf_counter()
            for _ in range(iterations):
                await run_once()
            elapsed_ms = (time.perf_counter() - start) * 1000
            samples.append(elapsed_ms / iterations)
        return statistics.median(samples), max(samples)

    with patch("src.ai.agents.master_sommelier.dashboard", dashboard):
        median_ms, maximum_ms = await measure()

    return BenchmarkResult(
        name="master_sommelier_chat",
        iterations=iterations,
        median_ms=median_ms,
        maximum_ms=maximum_ms,
        threshold_ms=threshold_ms,
    )


async def run_benchmarks(
    parser_iterations: int = 10000,
    qna_iterations: int = 10000,
    chat_iterations: int = 100,
) -> list[BenchmarkResult]:
    """Run all milestone benchmarks and return their results."""
    parser = SwarmCommandParser()
    qna = QnAValidationEngine()

    parser_median, parser_maximum = _benchmark(
        lambda: parser.parse(
            "/swarm ask John to refactor the authentication module"
        ),
        parser_iterations,
    )
    qna_median, qna_maximum = _benchmark(
        lambda: qna.validate(
            "How does authentication work?",
            "Authentication validates credentials. It uses a secure flow.",
        ),
        qna_iterations,
    )
    chat_result = await _benchmark_master_sommelier(
        chat_iterations,
        threshold_ms=1.0,
    )

    return [
        BenchmarkResult(
            name="swarm_parser",
            iterations=parser_iterations,
            median_ms=parser_median,
            maximum_ms=parser_maximum,
            threshold_ms=0.1,
        ),
        BenchmarkResult(
            name="qna_validation",
            iterations=qna_iterations,
            median_ms=qna_median,
            maximum_ms=qna_maximum,
            threshold_ms=0.1,
        ),
        chat_result,
    ]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parser-iterations", type=int, default=10000)
    parser.add_argument("--qna-iterations", type=int, default=10000)
    parser.add_argument("--chat-iterations", type=int, default=100)
    args = parser.parse_args()

    results = asyncio.run(
        run_benchmarks(
            parser_iterations=args.parser_iterations,
            qna_iterations=args.qna_iterations,
            chat_iterations=args.chat_iterations,
        )
    )
    print(json.dumps([asdict(result) | {"passed": result.passed} for result in results], indent=2))
    return 0 if all(result.passed for result in results) else 1


if __name__ == "__main__":
    raise SystemExit(main())
