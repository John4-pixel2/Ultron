#!/usr/bin/env python3
"""
CrewAI Parallel Sandbox Test — async_execution=True with 2 agents.

Tests whether CrewAI can run agents in parallel on 8GB RAM via FreeLLM.
Run with: crewai_env/bin/python scripts/test_crewai_parallel.py
"""
import os
import sys
import time
from pathlib import Path

from dotenv import load_dotenv
load_dotenv(Path(__file__).parent.parent / ".env")

FREE_LLM_URL = os.getenv("FREE_LLM_API_URL", "http://localhost:3001/v1")
FREE_LLM_KEY = os.getenv("FREE_LLM_API_KEY", "")

try:
    from crewai import Agent, Crew, Task, LLM
except ImportError as e:
    print(f"❌ crewai import failed: {e}")
    sys.exit(1)


def main():
    llm = LLM(
        model="auto",
        base_url=FREE_LLM_URL,
        api_key=FREE_LLM_KEY,
        timeout=90,
    )

    # Two independent agents — no dependency between tasks
    analyst_a = Agent(
        role="Analyst A",
        goal="Analyze the given topic briefly",
        backstory="You are analyst A.",
        llm=llm,
        verbose=False,
        allow_delegation=False,
    )
    analyst_b = Agent(
        role="Analyst B",
        goal="Analyze the given topic briefly",
        backstory="You are analyst B.",
        llm=llm,
        verbose=False,
        allow_delegation=False,
    )

    # CrewAI constraint: at most ONE async task per crew, must be last
    task_a = Task(
        description="In 2 sentences: What are the benefits of async execution in multi-agent systems?",
        expected_output="2 sentences",
        agent=analyst_a,
    )
    task_b = Task(
        description="In 2 sentences: What are the risks of parallel agent execution?",
        expected_output="2 sentences",
        agent=analyst_b,
        async_execution=True,  # only async task, positioned last
    )

    crew = Crew(
        agents=[analyst_a, analyst_b],
        tasks=[task_a, task_b],
        verbose=False,
    )

    print("🚀 Running PARALLEL crew (2 async tasks)...")
    t0 = time.time()
    result = crew.kickoff()
    elapsed = time.time() - t0

    print(f"\n⏱️  Elapsed: {elapsed:.1f}s")
    print("📋 RESULT:")
    print(str(result)[:1200])
    print("\n✅ Parallel sandbox test complete")


if __name__ == "__main__":
    main()
