"""
AI Swarm Sandbox

This script provides a simple, isolated environment to run experimental tasks
with individual agents from the swarm. It's a powerful tool for debugging,
prompt engineering, and validating agent capabilities without running the
full Supervisor loop.

Example Usage:
python sandbox.py test-developer     --file tests/unit/test_agent_factory_and_retriever.py     --instruction "Fix the failing tests in this file. The ContextualRetrieverAgent is not calling get_file_content_with_line_numbers."
"""

import argparse
import difflib
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).parent.resolve()
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))
from dotenv import load_dotenv

load_dotenv(dotenv_path=PROJECT_ROOT / ".env")
from src.utils.agent_log import log


def get_file_content(file_path: str) -> str | None:
    """Safely reads the content of a file."""
    try:
        return (PROJECT_ROOT / file_path).read_text(encoding="utf-8")
    except Exception as e:
        log("Sandbox", f"Error reading file {file_path}: {e}", level="error")
        return None


def handle_test_developer(args):
    """
    Tests the DeveloperAI's ability to fix a given file.
    """
    log("Sandbox", f"Starting 'test-developer' experiment on file: {args.file}")
    from src.ai.swarm_coordinator import AgentType, SwarmCoordinator

    coordinator = SwarmCoordinator()
    if not coordinator.is_operational():
        log(
            "Sandbox",
            "Swarm is not operational. Please check your API keys.",
            level="error",
        )
        return
    developer = coordinator.get_agent(AgentType.DEVELOPER)
    if not developer:
        log("Sandbox", "Could not find the Developer agent.", level="error")
        return
    original_content = get_file_content(args.file)
    if original_content is None:
        return
    log("Sandbox", f"Tasking DeveloperAI with instruction: '{args.instruction}'")
    success, suggested_content = developer.propose_fix(
        file_path=args.file, content=original_content, instruction=args.instruction
    )
    if not success:
        log(
            "Sandbox",
            f"DeveloperAI failed to generate a fix. Reason: {suggested_content}",
            level="error",
        )
        return
    log("Sandbox", "✅ DeveloperAI successfully generated a code fix.", level="info")
    diff = list(
        difflib.unified_diff(
            original_content.splitlines(keepends=True),
            suggested_content.splitlines(keepends=True),
            fromfile=f"a/{args.file}",
            tofile=f"b/{args.file}",
        )
    )
    print("\n" + "=" * 25 + " PROPOSED FIX " + "=" * 25)
    if not diff:
        print("The AI proposed no changes to the file.")
    else:
        print("".join(diff))
    print("=" * 64)


def main():
    """Main entry point for the sandbox."""
    parser = argparse.ArgumentParser(
        description="AI Swarm Sandbox for experimental validation."
    )
    subparsers = parser.add_subparsers(dest="command", required=True)
    dev_parser = subparsers.add_parser(
        "test-developer", help="Test the DeveloperAI's code-fixing ability."
    )
    dev_parser.add_argument(
        "--file", required=True, help="The relative path to the file to be fixed."
    )
    dev_parser.add_argument(
        "--instruction", required=True, help="The instruction for the developer agent."
    )
    dev_parser.set_defaults(func=handle_test_developer)
    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
