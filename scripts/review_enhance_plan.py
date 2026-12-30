#!/usr/bin/env python3
"""
Review, Enhance & Re-evaluate Script - Continuous Improvement Loop

This script implements the critical Review → Enhance → Re-evaluate cycle that ensures
our action plans continuously improve based on execution feedback and learning.

Usage:
    python scripts/review_enhance_plan.py --proposal action_proposal_20260227_234412.json
    python scripts/review_enhance_plan.py --latest  # Review latest proposal
    python scripts/review_enhance_plan.py --feedback "Implementation feedback here"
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


class PlanReviewer:
    """Reviews, enhances, and re-evaluates action plans for continuous improvement."""

    def __init__(self):
        self.factory = AgentFactory()
        self.client = self.factory.get_primary_client()

    def load_proposal(self, proposal_path: str) -> Dict[str, Any]:
        """Load an existing action proposal."""
        try:
            with open(proposal_path, "r") as f:
                return json.load(f)
        except Exception as e:
            return {"error": f"Failed to load proposal: {e}"}

    def review_execution_feedback(
        self, proposal: Dict[str, Any], feedback: str
    ) -> Dict[str, Any]:
        """Review execution feedback and identify improvement areas."""
        print("🔍 Reviewing execution feedback...")

        system_prompt = """You are an expert project reviewer who analyzes execution feedback to identify areas for improvement.

Your task is to:
1. Analyze what worked well and what didn't
2. Identify root causes of issues
3. Recognize unexpected opportunities
4. Assess alignment with original goals
5. Extract key learnings

Be specific, constructive, and actionable."""

        user_prompt = f"""Review this execution feedback for the action proposal:

Proposal ID: {proposal.get('proposal_id', 'Unknown')}
Original Goal: {proposal.get('implementation_plan', {}).get('implementation_plan', {}).get('overall_goal', 'No goal specified')}

Execution Feedback:
{feedback}

Provide a comprehensive review focusing on lessons learned and improvement opportunities."""

        response = self.client.get_json_response(system_prompt, user_prompt)

        if response.get("success"):
            return response.get("content", {})
        else:
            return {"error": response.get("error", "Review failed")}

    def enhance_implementation_plan(
        self, proposal: Dict[str, Any], review_insights: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Enhance the implementation plan based on review insights."""
        print("🔧 Enhancing implementation plan...")

        system_prompt = """You are an expert implementation strategist who improves plans based on execution feedback.

Your task is to enhance the existing implementation plan by:
1. Incorporating lessons learned
2. Adjusting timelines and resources
3. Adding missing steps or precautions
4. Optimizing the approach based on what worked/didn't work
5. Strengthening risk mitigation
6. Improving success metrics

Make the enhanced plan more realistic and effective."""

        user_prompt = f"""Enhance this implementation plan based on review insights:

Original Plan:
{json.dumps(proposal.get('implementation_plan', {}), indent=2)}

Review Insights:
{json.dumps(review_insights, indent=2)}

Create an enhanced version that addresses the feedback and improves the approach."""

        response = self.client.get_json_response(system_prompt, user_prompt)

        if response.get("success"):
            return response.get("content", {})
        else:
            return {"error": response.get("error", "Enhancement failed")}

    def re_evaluate_success_metrics(
        self, proposal: Dict[str, Any], enhanced_plan: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Re-evaluate and update success metrics based on enhanced plan."""
        print("📊 Re-evaluating success metrics...")

        system_prompt = """You are an expert metrics analyst who defines meaningful success criteria.

Your task is to:
1. Assess if current metrics are still relevant
2. Add new metrics based on enhanced plan
3. Make metrics more specific and measurable
4. Include leading and lagging indicators
5. Define success thresholds and targets
6. Add monitoring and reporting mechanisms"""

        user_prompt = f"""Re-evaluate success metrics for this enhanced implementation plan:

Enhanced Plan:
{json.dumps(enhanced_plan, indent=2)}

Previous Metrics:
{proposal.get('implementation_plan', {}).get('implementation_plan', {}).get('success_metrics', [])}

Update and improve the success metrics to better measure the enhanced plan's effectiveness."""

        response = self.client.get_json_response(system_prompt, user_prompt)

        if response.get("success"):
            return response.get("content", {})
        else:
            return {"error": response.get("error", "Re-evaluation failed")}

    def generate_improvement_summary(
        self,
        proposal: Dict[str, Any],
        review: Dict[str, Any],
        enhanced_plan: Dict[str, Any],
        new_metrics: Dict[str, Any],
    ) -> Dict[str, Any]:
        """Generate a comprehensive improvement summary."""
        print("📋 Generating improvement summary...")

        system_prompt = """You are an expert communicator who summarizes improvements clearly and concisely.

Create a summary that includes:
1. Key changes made and why
2. Expected impact of improvements
3. New risks or considerations
4. Updated confidence level
5. Critical success factors for the enhanced plan
6. Next immediate priorities"""

        user_prompt = f"""Summarize the improvements made to this action proposal:

Original Proposal ID: {proposal.get('proposal_id', 'Unknown')}
Review Insights: {json.dumps(review, indent=2)}
Enhanced Plan: {json.dumps(enhanced_plan, indent=2)}
New Metrics: {json.dumps(new_metrics, indent=2)}

Focus on what changed, why it changed, and what impact this will have."""

        response = self.client.get_json_response(system_prompt, user_prompt)

        if response.get("success"):
            return response.get("content", {})
        else:
            return {"error": response.get("error", "Summary failed")}

    def review_enhance_re_evaluate(
        self, proposal: Dict[str, Any], feedback: str
    ) -> Dict[str, Any]:
        """Complete Review → Enhance → Re-evaluate cycle."""
        print("🔄 Starting Review → Enhance → Re-evaluate Cycle")
        print("=" * 60)

        # Step 1: Review execution feedback
        review_insights = self.review_execution_feedback(proposal, feedback)
        if "error" in review_insights:
            return {"error": f"Review failed: {review_insights['error']}"}

        # Step 2: Enhance implementation plan
        enhanced_plan = self.enhance_implementation_plan(proposal, review_insights)
        if "error" in enhanced_plan:
            return {"error": f"Enhancement failed: {enhanced_plan['error']}"}

        # Step 3: Re-evaluate success metrics
        new_metrics = self.re_evaluate_success_metrics(proposal, enhanced_plan)
        if "error" in new_metrics:
            return {"error": f"Re-evaluation failed: {new_metrics['error']}"}

        # Step 4: Generate improvement summary
        improvement_summary = self.generate_improvement_summary(
            proposal, review_insights, enhanced_plan, new_metrics
        )
        if "error" in improvement_summary:
            return {"error": f"Summary failed: {improvement_summary['error']}"}

        # Step 5: Compile enhanced proposal
        enhanced_proposal = {
            "enhanced_proposal_id": f"enhanced_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
            "based_on_proposal": proposal.get("proposal_id", "Unknown"),
            "created_at": datetime.now().isoformat(),
            "review_insights": review_insights,
            "enhanced_implementation_plan": enhanced_plan,
            "updated_success_metrics": new_metrics,
            "improvement_summary": improvement_summary,
            "cycle_metadata": {
                "review_date": datetime.now().isoformat(),
                "feedback_processed": True,
                "enhancement_version": 1,
                "client_used": self.client.__class__.__name__,
                "simulation_mode": getattr(self.client, "simulation_mode", False),
            },
        }

        return enhanced_proposal

    def save_enhanced_proposal(
        self, enhanced_proposal: Dict[str, Any], filename: Optional[str] = None
    ) -> str:
        """Save the enhanced proposal to a file."""
        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"enhanced_proposal_{timestamp}.json"

        enhanced_dir = PROJECT_ROOT / "data" / "enhanced_proposals"
        enhanced_dir.mkdir(parents=True, exist_ok=True)

        filepath = enhanced_dir / filename
        with open(filepath, "w") as f:
            json.dump(enhanced_proposal, f, indent=2)

        print(f"💾 Enhanced proposal saved to: {filepath}")
        return str(filepath)


def load_latest_proposal() -> Optional[str]:
    """Load the most recent action proposal."""
    proposals_dir = PROJECT_ROOT / "data" / "action_proposals"

    if not proposals_dir.exists():
        return None

    try:
        proposal_files = list(proposals_dir.glob("action_proposal_*.json"))
        if not proposal_files:
            return None

        # Get the most recent file
        latest_file = max(proposal_files, key=lambda f: f.stat().st_mtime)
        return str(latest_file)

    except Exception as e:
        print(f"⚠️ Error finding latest proposal: {e}")
        return None


def main():
    parser = argparse.ArgumentParser(
        description="Review, enhance, and re-evaluate action plans"
    )
    parser.add_argument("--proposal", help="Path to action proposal file")
    parser.add_argument(
        "--latest", action="store_true", help="Use latest action proposal"
    )
    parser.add_argument("--feedback", help="Execution feedback to review")
    parser.add_argument("--feedback-file", help="File containing execution feedback")
    parser.add_argument("--save", action="store_true", help="Save enhanced proposal")
    parser.add_argument("--output", help="Output filename for enhanced proposal")

    args = parser.parse_args()

    # Get proposal
    proposal_path = None

    if args.latest:
        proposal_path = load_latest_proposal()
        if not proposal_path:
            print("❌ No latest proposal found")
            return 1
        print(f"📁 Using latest proposal: {proposal_path}")

    elif args.proposal:
        proposal_path = args.proposal
        if not Path(proposal_path).exists():
            print(f"❌ Proposal file not found: {proposal_path}")
            return 1
        print(f"📖 Loading proposal: {proposal_path}")

    else:
        print("❌ Please provide proposal via --proposal or --latest")
        parser.print_help()
        return 1

    # Get feedback
    feedback = None

    if args.feedback_file:
        try:
            with open(args.feedback_file, "r") as f:
                feedback = f.read()
            print(f"📝 Loaded feedback from: {args.feedback_file}")
        except Exception as e:
            print(f"❌ Error reading feedback file: {e}")
            return 1

    elif args.feedback:
        feedback = args.feedback
        print("💭 Using provided feedback")

    else:
        # Sample feedback for demonstration
        feedback = """
        Execution Progress Report:
        - Phase 1 completed successfully with minor delays
        - Code generation agents integrated well, but need more training
        - Testing automation took 2 weeks longer than planned
        - Team adoption was slower than expected
        - Deployment pipelines working smoothly
        - Key learning: Need more change management and training
        """
        print("📝 Using sample feedback for demonstration")

    # Load proposal
    reviewer = PlanReviewer()
    proposal = reviewer.load_proposal(proposal_path)
    if "error" in proposal:
        print(f"❌ {proposal['error']}")
        return 1

    # Run review-enhance-re-evaluate cycle
    enhanced_proposal = reviewer.review_enhance_re_evaluate(proposal, feedback)

    if "error" in enhanced_proposal:
        print(f"❌ Enhancement cycle failed: {enhanced_proposal['error']}")
        return 1

    # Display results
    print("\n🎯 ENHANCED PROPOSAL GENERATED")
    print("=" * 60)
    print(f"Enhanced ID: {enhanced_proposal['enhanced_proposal_id']}")
    print(f"Based on: {enhanced_proposal['based_on_proposal']}")
    print(f"Created: {enhanced_proposal['created_at']}")
    print(f"Client: {enhanced_proposal['cycle_metadata']['client_used']}")
    print(
        f"Mode: {'Real AI' if not enhanced_proposal['cycle_metadata']['simulation_mode'] else 'Simulation'}"
    )

    print("\n🔍 KEY IMPROVEMENTS:")
    summary = enhanced_proposal.get("improvement_summary", {})
    if "key_changes" in summary:
        for change in summary.get("key_changes", [])[:3]:
            print(f"  • {change}")

    print(f"\n📈 UPDATED SUCCESS METRICS:")
    metrics = enhanced_proposal.get("updated_success_metrics", {})
    if "updated_metrics" in metrics:
        for metric in metrics.get("updated_metrics", [])[:3]:
            print(f"  • {metric}")

    print(f"\n🚀 NEXT PRIORITIES:")
    priorities = summary.get("next_immediate_priorities", [])
    for priority in priorities[:3]:
        print(f"  {priorities.index(priority) + 1}. {priority}")

    # Save if requested
    if args.save:
        filepath = reviewer.save_enhanced_proposal(enhanced_proposal, args.output)
        print(f"\n💾 Enhanced proposal saved to: {filepath}")

    return 0


if __name__ == "__main__":
    sys.exit(main())
