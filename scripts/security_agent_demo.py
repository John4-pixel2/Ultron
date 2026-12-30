#!/usr/bin/env python3
"""
Security Agent Integration Demo.

Shows how the SecurityAgent can use the learned security skills
to autonomously fix security issues.
"""

import json
import sys
from pathlib import Path
from typing import Any, Dict, List

# Add project root to path
PROJECT_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(PROJECT_ROOT))


class SecurityAgent:
    """Autonomous Security Agent that uses learned security skills."""

    def __init__(self, project_root: Path):
        self.project_root = project_root
        self.kb_path = project_root / ".mission_data" / "knowledge_base.json"
        self.security_skills = self._load_security_skills()

    def _load_security_skills(self) -> List[Dict[str, Any]]:
        """Load all security skills from knowledge base."""
        try:
            with open(self.kb_path, "r", encoding="utf-8") as f:
                kb_data = json.load(f)
                return kb_data.get("security_skills", [])
        except Exception as e:
            print(f"❌ Failed to load security skills: {e}")
            return []

    def analyze_security_alert(self, alert_text: str) -> Dict[str, Any]:
        """
        Analyzes a security alert and finds relevant skills to fix it.

        Args:
            alert_text: The security alert text

        Returns:
            Analysis and recommended actions
        """
        print(f"🔍 SecurityAgent analyzing alert...")
        print(f"📄 Alert: {alert_text[:100]}...")

        # Find matching security skills
        matching_skills = []
        for skill in self.security_skills:
            if self._skill_matches_alert(skill, alert_text):
                matching_skills.append(skill)

        if not matching_skills:
            return {
                "status": "no_skill_found",
                "message": "❌ No matching security skill found",
                "recommendation": "Manual security review required",
            }

        # Use the best matching skill
        best_skill = matching_skills[0]

        return {
            "status": "skill_found",
            "message": f"✅ Found security skill: {best_skill['skill_name']}",
            "skill": best_skill,
            "actions": self._generate_actions(best_skill, alert_text),
        }

    def _skill_matches_alert(self, skill: Dict[str, Any], alert_text: str) -> bool:
        """Check if a security skill matches the alert."""
        alert_lower = alert_text.lower()

        # Check issue type
        issue_type = skill.get("problem_description", {}).get("issue_type", "").lower()
        if issue_type and issue_type in alert_lower:
            return True

        # Check tags
        tags = skill.get("tags", [])
        for tag in tags:
            if tag.lower() in alert_lower:
                return True

        # Check affected components
        components = skill.get("problem_description", {}).get("affected_components", [])
        for component in components:
            if component.lower() in alert_lower:
                return True

        return False

    def _generate_actions(
        self, skill: Dict[str, Any], alert_text: str
    ) -> List[Dict[str, Any]]:
        """Generate actionable steps from the security skill."""
        actions = []

        # Solution steps
        solution = skill.get("solution", {})
        if solution.get("sql_commands"):
            actions.append(
                {
                    "type": "sql_fix",
                    "description": "Execute SQL commands to fix the issue",
                    "commands": solution["sql_commands"],
                    "priority": "high",
                }
            )

        # Verification steps
        verification = skill.get("verification", {})
        if verification.get("steps"):
            actions.append(
                {
                    "type": "verification",
                    "description": "Verify the fix worked correctly",
                    "steps": verification["steps"],
                    "priority": "medium",
                }
            )

        # Prevention measures
        prevention = skill.get("prevention", {})
        if prevention.get("measures"):
            actions.append(
                {
                    "type": "prevention",
                    "description": "Prevent future occurrences",
                    "measures": prevention["measures"],
                    "priority": "low",
                }
            )

        return actions

    def get_skill_summary(self) -> Dict[str, Any]:
        """Get summary of available security skills."""
        return {
            "total_skills": len(self.security_skills),
            "categories": list(
                set(skill.get("category", "unknown") for skill in self.security_skills)
            ),
            "severities": list(
                set(skill.get("severity", "unknown") for skill in self.security_skills)
            ),
            "skills": [
                {
                    "name": skill.get("skill_name"),
                    "severity": skill.get("severity"),
                    "category": skill.get("category"),
                    "tags": skill.get("tags", []),
                }
                for skill in self.security_skills
            ],
        }


def demo_security_agent():
    """Demo the SecurityAgent with learned skills."""
    print("🤖 SecurityAgent Demo")
    print("=" * 50)

    agent = SecurityAgent(PROJECT_ROOT)

    # Show available skills
    summary = agent.get_skill_summary()
    print(f"📚 SecurityAgent has {summary['total_skills']} security skills:")
    for skill in summary["skills"]:
        print(f"   • {skill['name']} ({skill['severity'].upper()})")

    print("\n" + "=" * 50)

    # Test with a security alert
    test_alert = """
    SECURITY ALERT: Row Level Security (RLS) is disabled on the accounts table.
    Risk Level: HIGH
    Immediate action required to enable RLS policies.
    """

    print("🚨 Testing with security alert:")
    print(test_alert)

    result = agent.analyze_security_alert(test_alert)

    print(f"\n🤖 SecurityAgent Response:")
    print(f"   {result['message']}")

    if result["status"] == "skill_found":
        actions = result.get("actions", [])
        print(f"\n🎯 Recommended Actions:")
        for i, action in enumerate(actions, 1):
            print(f"   {i}. {action['description']} ({action['priority'].upper()})")

            if action["type"] == "sql_fix":
                print("      SQL Commands:")
                for cmd in action["commands"]:
                    print(f"         • {cmd}")

            elif action["type"] == "verification":
                print("      Verification Steps:")
                for step in action["steps"]:
                    print(f"         • {step}")

            elif action["type"] == "prevention":
                print(f"      Prevention: {action['measures']}")

    print("\n🎉 SecurityAgent demo completed!")


if __name__ == "__main__":
    demo_security_agent()
