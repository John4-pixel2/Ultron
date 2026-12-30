"""
Module for the Strategist Swarm.

This script runs a dedicated AutoGen swarm to perform high-level strategic
analysis of the project and generate a structured plan.
"""

import argparse
import json
import sys
from collections import Counter
from pathlib import Path
from typing import Optional

from dotenv import load_dotenv
from src.ai.agent_factory import AgentFactory
from src.ai.agent_types import AgentType

PROJECT_ROOT = Path(__file__).parent.parent.parent.resolve()
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))
load_dotenv(dotenv_path=PROJECT_ROOT / ".env")
SYSTEM_PROMPT_TEMPLATE = "{mission}\n\n    **CRITICAL OUTPUT FORMAT:**\n    Your final response MUST be a single JSON object containing two keys: 'analysis_summary' and 'task_plan'.\n    - 'analysis_summary': A brief, one-paragraph summary of your findings.\n    - 'task_plan': A list of strings, where each string is a single, actionable task.\n    "


def health_check():
    """
    AQUAL-Healthcheck: Verifies that the Strategist Swarm has its necessary configuration.
    Now, it relies on the AgentFactory's health check.
    """
    print("--- 🕵️ StrategistSwarm Health Check ---")
    factory = AgentFactory()
    primary_client = factory.get_primary_client()
    if primary_client and primary_client.client_name != "FallbackClient":
        print(
            f"✅ SUCCESS: AgentFactory found a valid primary client: {primary_client.client_name}"
        )
    else:
        print(
            "🔴 FAILED: AgentFactory could not find a valid primary client. Check your .env file for API keys (e.g., GROQ_API_KEY)."
        )
        sys.exit(1)


class StrategicAnalyticsEngine:
    """
    AQUAL-compliant engine to analyze raw refactoring candidates and create a
    high-level strategic summary to avoid large AI payloads.
    """

    def __init__(self, refactoring_candidates: dict):
        self.candidates = refactoring_candidates

    @staticmethod
    def estimate_tokens(text: str) -> int:
        """A simple heuristic to estimate token count (approx. 4 chars/token)."""
        return len(text) // 4

    def generate_summary(self, max_tokens: int = 1500) -> str:
        """Generates a concise, insight-rich summary for the AI prompt."""
        if not self.candidates:
            return "No complex issues were identified for strategic review."
        file_count = len(self.candidates)
        issue_codes = [
            issue.get("code", "unknown")
            for issues in self.candidates.values()
            for issue in issues
        ]
        issue_counter = Counter(issue_codes)
        top_5_issues = issue_counter.most_common(5)
        file_issue_counts = {
            file: len(issues) for file, issues in self.candidates.items()
        }
        hotspots = sorted(
            file_issue_counts.items(), key=lambda item: item[1], reverse=True
        )[:5]
        summary = f"Strategic Analysis Summary:\n"
        summary += f"- {file_count} files have complex issues requiring attention.\n"
        summary += "\nTop Issue Patterns:\n"
        summary += "\n".join(
            [f"- '{code}': found {count} times." for code, count in top_5_issues]
        )
        summary += "\n\nArchitectural Hotspots (files with most issues):\n"
        summary += "\n".join(
            [f"- '{file}': {count} issues." for file, count in hotspots]
        )
        if self.estimate_tokens(summary) > max_tokens:
            truncated_summary = f"Strategic Analysis Summary (TRUNCATED DUE TO SIZE):\n"
            truncated_summary += (
                f"- {file_count} files have complex issues requiring attention.\n"
            )
            truncated_summary += (
                f"- Analysis identified {len(issue_counter)} unique issue patterns.\n"
            )
            return truncated_summary
        return summary


def run_swarm(status_file_path: Optional[str] = None):
    """
    Executes the strategic agent swarm to create an analysis and a task plan.
    The output is a structured JSON printed to stdout.
    """
    factory = AgentFactory()
    agents = factory.create_agents()
    architect = agents.get(AgentType.ARCHITECT)
    if not architect or architect.client.client_name == "FallbackClient":
        print(
            "⚠️ WARNING: No valid API key found. Running in OFFLINE/DEGRADED mode. Generating a mock strategic plan.",
            file=sys.stderr,
        )
        mock_plan = {
            "analysis_summary": "Running in OFFLINE/DEGRADED mode. No valid API key was found. This is a mock strategic plan.",
            "task_plan": [
                "1. Configure a valid API key in the .env file (e.g., GROQ_API_KEY).",
                "2. Review the project_status.json for a list of identified issues.",
                "3. Re-run the supervisor to generate a real strategic plan.",
            ],
        }
        print(json.dumps(mock_plan, indent=2))
        return
    if status_file_path and Path(status_file_path).exists():
        with open(status_file_path, "r", encoding="utf-8") as f:
            project_status = json.load(f)
        pylint_score = project_status.get("pylint_score", 0.0)
        issue_count = len(project_status.get("refactoring_candidates_failed_ai", {}))
        mission_prompt = f"You are a world-class AI Project Manager. Your goal is to analyze a project's health report and generate a clear, strategic, and actionable plan.\n\n    **Mission:**\n    1.  Review the provided project status. The current Pylint score is {pylint_score:.2f}/10.0, with {issue_count} files containing complex issues.\n    2.  Based on the list of 'refactoring_candidates_failed_ai', identify the top 3 most impactful, high-level tasks to improve the codebase. Focus on architectural improvements, not just fixing single linting errors.\n    3.  Propose a concrete, strategic plan.\n\n    **Intelligent Summary of Project Status:**\n    {StrategicAnalyticsEngine(project_status.get('refactoring_candidates_failed_ai', {})).generate_summary(max_tokens=1500)}\n"
    else:
        target_files = ["supervisor.py", "run_ai_debugger.py"]
        context_str = ""
        max_context_tokens = 1500
        for file in target_files:
            try:
                content = (PROJECT_ROOT / file).read_text(encoding="utf-8")
                if (
                    StrategicAnalyticsEngine.estimate_tokens(context_str + content)
                    > max_context_tokens
                ):
                    content = content[: max_context_tokens * 3] + "\n... (TRUNCATED)"
                context_str += (
                    f"\n\n--- CONTENT OF {file} ---\n```python\n{content}\n```"
                )
            except FileNotFoundError:
                context_str += f"\n\n--- WARNING: Could not find file {file} ---"
        mission_prompt = f"You are a proactive AI Project Manager. Your goal is to analyze the provided (potentially truncated) code and generate a clear, actionable plan.\n\n    **Mission:**\n    1.  Analyze the provided code for `supervisor.py` and `run_ai_debugger.py`.\n    2.  Identify potential weaknesses (e.g., bugs, performance, design flaws).\n    3.  Propose exactly 3 concrete, focused tasks for a developer to improve the project today.\n\n{context_str}"
    system_prompt = SYSTEM_PROMPT_TEMPLATE.format(mission=mission_prompt)
    success, result = architect.create_strategic_plan(system_prompt)
    if not success:
        result = {
            "error": "Architect agent failed to generate a plan.",
            "details": result,
        }
    try:
        print(json.dumps(result, indent=2))
    except TypeError:
        print(
            json.dumps(
                {
                    "error": "Architect agent produced non-serializable output.",
                    "raw_output": str(result),
                }
            )
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Run the Strategist Swarm.")
    parser.add_argument(
        "--health-check",
        action="store_true",
        help="Run a health check on the component's configuration.",
    )
    parser.add_argument(
        "--status-file", type=str, help="Path to the project_status.json file."
    )
    args = parser.parse_args()
    if args.health_check:
        health_check()
    else:
        run_swarm(args.status_file)
