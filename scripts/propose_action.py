#!/usr/bin/env python3
"""
Propose Action Script - From Research to Implementation

This script bridges the gap between Research Agent insights and Action Agent execution.
It takes research output and converts it into concrete, actionable implementation plans.

Usage:
    python scripts/propose_action.py --research-output "research findings here"
    python scripts/propose_action.py --file research_results.json
    python scripts/propose_action.py --latest  # Use latest research results
"""

import argparse
import json
import sys
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional

# Add project root to path
PROJECT_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from src.ai.agent_factory import AgentFactory
from src.ai.knowledge.harvester import HarvesterAgent


class ActionProposer:
    """Converts research insights into actionable implementation plans."""

    def __init__(self):
        self.factory = AgentFactory()
        self.client = self.factory.get_primary_client()
        self.knowledge_harvester = HarvesterAgent(PROJECT_ROOT)

    def analyze_research_output(self, research_output: str) -> Dict[str, Any]:
        """Analyze research output and extract key insights."""
        print("🔍 Analyzing research output...")

        system_prompt = """You are an expert AI architect who specializes in converting research findings into actionable implementation plans.

Your task is to analyze research output and extract:
1. Key findings and insights
2. Recommendations made
3. Actionable opportunities
4. Implementation requirements
5. Potential challenges and solutions

Respond in JSON format with these sections."""

        user_prompt = f"""Analyze this research output and extract actionable insights:

{research_output}

Focus on identifying concrete actions that can be implemented."""

        response = self.client.get_json_response(system_prompt, user_prompt)

        if response.get("success"):
            return response.get("content", {})
        else:
            return {"error": response.get("error", "Analysis failed")}

    def create_implementation_plan(
        self, research_analysis: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Convert research analysis into concrete implementation plan."""
        print("🏗️ Creating implementation plan...")

        system_prompt = """You are an expert implementation planner who creates detailed, step-by-step action plans.

Your task is to convert research insights into a concrete implementation plan that includes:
1. Overall goal and objectives
2. Step-by-step implementation phases
3. Required resources and dependencies
4. Timeline estimates
5. Success metrics and validation criteria
6. Risk mitigation strategies

Make the plan specific, actionable, and realistic."""

        user_prompt = f"""Based on this research analysis, create a detailed implementation plan:

{json.dumps(research_analysis, indent=2)}

Create a plan that bridges the gap between insights and action."""

        response = self.client.get_json_response(system_prompt, user_prompt)

        if response.get("success"):
            return response.get("content", {})
        else:
            return {"error": response.get("error", "Planning failed")}

    def identify_action_agents(self, implementation_plan: Dict[str, Any]) -> List[str]:
        """Identify which action agents are needed for the implementation plan."""
        print("🤖 Identifying required action agents...")

        system_prompt = """You are an AI system coordinator who identifies the right agents for specific tasks.

Based on an implementation plan, identify which types of action agents would be needed:
- CodeAgent: For implementation and coding tasks
- TestAgent: For testing and validation
- DeployAgent: For deployment and infrastructure
- AnalyzeAgent: For analysis and optimization
- DesignAgent: For UI/UX design
- ResearchAgent: For additional research needs
- SwarmAgent: For multi-agent coordination

Return a list of required agent types with brief justifications."""

        user_prompt = f"""Analyze this implementation plan and identify the required action agents:

{json.dumps(implementation_plan, indent=2)}

Focus on matching specific tasks to appropriate agent capabilities."""

        response = self.client.get_json_response(system_prompt, user_prompt)

        if response.get("success"):
            return response.get("content", {}).get("agents", [])
        else:
            return ["CodeAgent", "TestAgent"]  # Default fallback

    def generate_action_proposal(self, research_output: str) -> Dict[str, Any]:
        """Complete pipeline from research to action proposal."""
        print("🚀 Generating complete action proposal...")
        print("=" * 60)

        # Step 1: Analyze research output
        research_analysis = self.analyze_research_output(research_output)
        if "error" in research_analysis:
            return {"error": f"Research analysis failed: {research_analysis['error']}"}

        # Step 2: Create implementation plan
        implementation_plan = self.create_implementation_plan(research_analysis)
        if "error" in implementation_plan:
            return {
                "error": f"Implementation planning failed: {implementation_plan['error']}"
            }

        # Step 3: Identify action agents
        required_agents = self.identify_action_agents(implementation_plan)

        # Step 4: Compile final proposal
        proposal = {
            "proposal_id": f"action_proposal_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
            "created_at": datetime.now().isoformat(),
            "research_analysis": research_analysis,
            "implementation_plan": implementation_plan,
            "required_agents": required_agents,
            "next_steps": self._generate_next_steps(
                implementation_plan, required_agents
            ),
            "metadata": {
                "client_used": self.client.__class__.__name__,
                "simulation_mode": getattr(self.client, "simulation_mode", False),
            },
        }

        return proposal

    def _generate_next_steps(
        self, implementation_plan: Dict[str, Any], required_agents: List[str]
    ) -> List[str]:
        """Generate immediate next steps for implementation."""
        next_steps = [
            "Review and validate the implementation plan",
            "Prepare development environment",
            "Initialize required action agents",
            "Begin Phase 1 implementation",
        ]

        # Add agent-specific next steps
        if "CodeAgent" in required_agents:
            next_steps.append("Set up code repositories and workflows")
        if "TestAgent" in required_agents:
            next_steps.append("Prepare testing infrastructure")
        if "DeployAgent" in required_agents:
            next_steps.append("Configure deployment pipelines")

        return next_steps

    def save_proposal(
        self, proposal: Dict[str, Any], filename: Optional[str] = None
    ) -> str:
        """Save the action proposal to a file."""
        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"action_proposal_{timestamp}.json"

        proposals_dir = PROJECT_ROOT / "data" / "action_proposals"
        proposals_dir.mkdir(parents=True, exist_ok=True)

        filepath = proposals_dir / filename
        with open(filepath, "w") as f:
            json.dump(proposal, f, indent=2)

        print(f"💾 Action proposal saved to: {filepath}")
        return str(filepath)


def load_latest_research_results() -> Optional[str]:
    """Load the latest research results from knowledge base."""
    knowledge_path = PROJECT_ROOT / "data" / "knowledge_base.json"

    if not knowledge_path.exists():
        return None

    try:
        with open(knowledge_path, "r") as f:
            kb_data = json.load(f)

        external_insights = kb_data.get("external_insights", [])
        if not external_insights:
            return None

        # Get the most recent insight
        latest_insight = external_insights[-1]
        return f"Source: {latest_insight.get('source', 'Unknown')}\n\nInsight: {latest_insight.get('insight', 'No insight data')}"

    except Exception as e:
        print(f"⚠️ Error loading research results: {e}")
        return None


def main():
    parser = argparse.ArgumentParser(
        description="Convert research insights into actionable implementation plans"
    )
    parser.add_argument("--research-output", help="Research output text to analyze")
    parser.add_argument("--file", help="File containing research results")
    parser.add_argument(
        "--latest",
        action="store_true",
        help="Use latest research results from knowledge base",
    )
    parser.add_argument("--save", action="store_true", help="Save proposal to file")
    parser.add_argument("--output", help="Output filename for saved proposal")

    args = parser.parse_args()

    # Get research input
    research_output = None

    if args.latest:
        research_output = load_latest_research_results()
        if not research_output:
            print("❌ No latest research results found")
            return 1
        print("📚 Using latest research results from knowledge base")

    elif args.file:
        try:
            with open(args.file, "r") as f:
                research_output = f.read()
            print(f"📖 Loaded research from: {args.file}")
        except Exception as e:
            print(f"❌ Error reading file {args.file}: {e}")
            return 1

    elif args.research_output:
        research_output = args.research_output
        print("💭 Using provided research output")

    else:
        print(
            "❌ Please provide research output via --research-output, --file, or --latest"
        )
        parser.print_help()
        return 1

    # Generate action proposal
    proposer = ActionProposer()
    proposal = proposer.generate_action_proposal(research_output)

    if "error" in proposal:
        print(f"❌ Failed to generate action proposal: {proposal['error']}")
        return 1

    # Display results
    print("\n🎯 ACTION PROPOSAL GENERATED")
    print("=" * 60)
    print(f"Proposal ID: {proposal['proposal_id']}")
    print(f"Created: {proposal['created_at']}")
    print(f"Client: {proposal['metadata']['client_used']}")
    print(
        f"Mode: {'Real AI' if not proposal['metadata']['simulation_mode'] else 'Simulation'}"
    )

    print("\n📋 IMPLEMENTATION PLAN SUMMARY:")
    plan = proposal["implementation_plan"]
    if "goal" in plan:
        print(f"Goal: {plan['goal']}")
    if "phases" in plan:
        print(f"Phases: {len(plan['phases'])}")
        for i, phase in enumerate(plan.get("phases", [])[:3], 1):
            print(f"  {i}. {phase.get('name', f'Phase {i}')}")

    print(f"\n🤖 REQUIRED ACTION AGENTS:")
    for agent in proposal["required_agents"]:
        print(f"  • {agent}")

    print(f"\n📈 NEXT STEPS:")
    for i, step in enumerate(proposal["next_steps"][:5], 1):
        print(f"  {i}. {step}")

    # Save if requested
    if args.save:
        filepath = proposer.save_proposal(proposal, args.output)
        print(f"\n💾 Full proposal saved to: {filepath}")

    return 0


if __name__ == "__main__":
    sys.exit(main())
