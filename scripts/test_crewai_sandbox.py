#!/usr/bin/env python3
"""
CrewAI Sandbox Test — minimal crew using FreeLLM as OpenAI-compatible backend.

Run with: crewai_env/bin/python scripts/test_crewai_sandbox.py
"""
import os
import sys
from pathlib import Path

# Load env for FreeLLM
from dotenv import load_dotenv
load_dotenv(Path(__file__).parent.parent / ".env")

FREE_LLM_URL = os.getenv("FREE_LLM_API_URL", "http://localhost:3001/v1")
FREE_LLM_KEY = os.getenv("FREE_LLM_API_KEY", "")

print(f"🔧 FreeLLM endpoint: {FREE_LLM_URL}")

try:
    from crewai import Agent, Crew, Task, LLM
    print("✅ crewai imports OK")
except ImportError as e:
    print(f"❌ crewai import failed: {e}")
    sys.exit(1)


def main():
    # CrewAI LLM via OpenAI-compatible endpoint (FreeLLM)
    llm = LLM(
        model="auto",  # FreeLLM auto-routes to best available provider
        base_url=FREE_LLM_URL,
        api_key=FREE_LLM_KEY,
        timeout=60,
    )

    researcher = Agent(
        role="Researcher",
        goal="Answer the question concisely and correctly",
        backstory="You are a precise technical researcher.",
        llm=llm,
        verbose=False,
    )

    writer = Agent(
        role="Writer",
        goal="Summarize the researcher's answer in one sentence",
        backstory="You are a concise technical writer.",
        llm=llm,
        verbose=False,
    )

    research_task = Task(
        description="What is a Markov chain? Answer in 2 sentences.",
        expected_output="A 2-sentence explanation of Markov chains",
        agent=researcher,
    )

    write_task = Task(
        description="Summarize the previous answer in exactly one sentence.",
        expected_output="One sentence summary",
        agent=writer,
    )

    crew = Crew(
        agents=[researcher, writer],
        tasks=[research_task, write_task],
        verbose=False,
    )

    print("🚀 Running sandbox crew (2 agents, sequential tasks)...")
    result = crew.kickoff()
    print("\n📋 RESULT:")
    print(str(result)[:800])
    print("\n✅ Sandbox test complete")


if __name__ == "__main__":
    main()
