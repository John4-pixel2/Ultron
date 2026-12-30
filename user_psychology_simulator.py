#!/usr/bin/env python3
"""
User Psychology Simulator - Advanced UX Validation Agent
Simulates how real users interact with software to catch UX issues.

Based on Johnny's insight: "It does not understand human Psychology"
"""

import asyncio
import json
import re
from dataclasses import dataclass
from datetime import datetime
from enum import Enum
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple


class UserType(Enum):
    NOVICE_USER = "novice"  # First-time users
    CASUAL_USER = "casual"  # Regular but non-technical users
    EXPERT_USER = "expert"  # Power users
    STRESSED_USER = "stressed"  # Users under pressure
    IMPATIENT_USER = "impatient"  # Users with low patience


class FrustrationLevel(Enum):
    NONE = "none"
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


@dataclass
class UserJourney:
    """Represents a user's journey through the application."""

    user_type: UserType
    goal: str
    steps: List[str]
    expected_behavior: str
    actual_experience: str
    frustration_points: List[str]
    success_rate: float


@dataclass
class UXIssue:
    """Represents a UX issue from user psychology perspective."""

    issue_type: str
    user_type: UserType
    frustration_level: FrustrationLevel
    description: str
    user_quote: str  # What user would say/think
    suggested_fix: str
    impact_on_conversion: str


class UserPsychologySimulator:
    """Simulates user psychology to catch UX issues."""

    def __init__(self, project_root: Path):
        self.project_root = project_root
        self.psychology_patterns = (
            project_root / ".mission_data" / "psychology_patterns.json"
        )
        self.user_journeys = project_root / ".mission_data" / "user_journeys.json"

        self._initialize_simulator()

    def _initialize_simulator(self):
        """Initialize the simulator."""
        self.psychology_patterns.parent.mkdir(exist_ok=True)
        self.user_journeys.parent.mkdir(exist_ok=True)

        if not self.psychology_patterns.exists():
            patterns = {
                "frustration_triggers": [
                    "Loading times > 3 seconds",
                    "Unclear error messages",
                    "Hidden navigation",
                    "Complex forms",
                    "Inconsistent terminology",
                ],
                "success_indicators": [
                    "Clear feedback",
                    "Predictable behavior",
                    "Consistent design",
                    "Helpful error messages",
                    "Quick task completion",
                ],
                "user_behaviors": {
                    "novice": [
                        "Click everywhere",
                        "Read all text",
                        "Fear of breaking things",
                    ],
                    "casual": [
                        "Scan quickly",
                        "Skip instructions",
                        "Expect familiar patterns",
                    ],
                    "expert": ["Use shortcuts", "Want efficiency", "Ignore help text"],
                    "stressed": ["Make mistakes", "Miss information", "Give up easily"],
                    "impatient": [
                        "Rush through",
                        "Skip steps",
                        "Get frustrated quickly",
                    ],
                },
            }
            with open(self.psychology_patterns, "w") as f:
                json.dump(patterns, f, indent=2)

    async def simulate_user_interactions(
        self, target_file: Path = None
    ) -> Dict[str, Any]:
        """Simulate user interactions to find UX issues."""
        print("🧠 User Psychology Simulator - Analyzing User Experience")
        print("=" * 60)

        all_issues = []
        all_journeys = []

        # Test different user types
        for user_type in UserType:
            print(f"\n👤 Simulating {user_type.value} user experience...")

            if target_file:
                journeys = await self._simulate_file_for_user_type(
                    target_file, user_type
                )
            else:
                journeys = await self._simulate_codebase_for_user_type(user_type)

            issues = self._extract_ux_issues(journeys, user_type)
            all_issues.extend(issues)
            all_journeys.extend(journeys)

            print(f"   Found {len(issues)} UX issues for {user_type.value} users")

        # Generate comprehensive report
        report = self._generate_psychology_report(all_issues, all_journeys)

        print(f"\n✅ Psychology Simulation Complete!")
        print(f"   Total UX Issues: {len(all_issues)}")
        print(
            f"   Critical Frustration: {report['summary']['critical_frustration_count']}"
        )
        print(f"   User Journeys Simulated: {len(all_journeys)}")

        return report

    async def _simulate_file_for_user_type(
        self, file_path: Path, user_type: UserType
    ) -> List[UserJourney]:
        """Simulate user journey for specific file and user type."""
        journeys = []

        try:
            with open(file_path, "r", encoding="utf-8") as f:
                content = f.read()

            # Identify user interaction points
            interaction_points = self._identify_interaction_points(content)

            for point in interaction_points:
                journey = await self._create_user_journey(file_path, point, user_type)
                journeys.append(journey)

        except Exception as e:
            print(f"   ⚠️  Error simulating {file_path}: {e}")

        return journeys

    async def _simulate_codebase_for_user_type(
        self, user_type: UserType
    ) -> List[UserJourney]:
        """Simulate user journey for entire codebase."""
        journeys = []
        python_files = self._get_python_files()

        for file_path in python_files[:3]:  # Limit for demo
            file_journeys = await self._simulate_file_for_user_type(
                file_path, user_type
            )
            journeys.extend(file_journeys)

        return journeys

    def _identify_interaction_points(self, content: str) -> List[str]:
        """Identify points where users interact with the system."""
        interaction_points = []

        # Look for user interface elements
        ui_patterns = [
            r"input\(",  # User input
            r"print\(",  # User output
            r"error|exception",  # Error handling
            r"validate|check",  # Validation
            r"form|submit",  # Forms
            r"click|button",  # Buttons
            r"navigation|menu",  # Navigation
        ]

        for pattern in ui_patterns:
            if re.search(pattern, content, re.IGNORECASE):
                interaction_points.append(pattern)

        return interaction_points

    async def _create_user_journey(
        self, file_path: Path, interaction_point: str, user_type: UserType
    ) -> UserJourney:
        """Create a simulated user journey."""

        # Define user goals based on type
        user_goals = {
            UserType.NOVICE_USER: "Complete task without breaking anything",
            UserType.CASUAL_USER: "Complete task quickly and easily",
            UserType.EXPERT_USER: "Complete task efficiently with shortcuts",
            UserType.STRESSED_USER: "Complete task under pressure",
            UserType.IMPATIENT_USER: "Complete task immediately",
        }

        # Simulate user behavior
        user_behavior = self._simulate_user_behavior(user_type, interaction_point)

        # Calculate frustration level
        frustration = self._calculate_frustration(
            user_type, interaction_point, user_behavior
        )

        return UserJourney(
            user_type=user_type,
            goal=user_goals[user_type],
            steps=[
                f"Encounter {interaction_point}",
                user_behavior["action"],
                user_behavior["outcome"],
            ],
            expected_behavior=self._get_expected_behavior(user_type, interaction_point),
            actual_experience=user_behavior["experience"],
            frustration_points=user_behavior["frustration_points"],
            success_rate=user_behavior["success_rate"],
        )

    def _simulate_user_behavior(
        self, user_type: UserType, interaction_point: str
    ) -> Dict[str, Any]:
        """Simulate how a specific user type would behave."""

        behaviors = {
            UserType.NOVICE_USER: {
                "action": "Reads instructions carefully, proceeds slowly",
                "outcome": "May get confused by technical terms",
                "experience": "Finds it challenging but manageable",
                "frustration_points": ["Technical jargon", "Unclear next steps"],
                "success_rate": 0.6,
            },
            UserType.CASUAL_USER: {
                "action": "Skims text, looks for familiar patterns",
                "outcome": "May miss important details",
                "experience": "Wants to get it done quickly",
                "frustration_points": ["Too many steps", "Unexpected behavior"],
                "success_rate": 0.8,
            },
            UserType.EXPERT_USER: {
                "action": "Looks for shortcuts and advanced options",
                "outcome": "Finds basic interface limiting",
                "experience": "Wants more control and efficiency",
                "frustration_points": ["Missing shortcuts", "Too basic"],
                "success_rate": 0.9,
            },
            UserType.STRESSED_USER: {
                "action": "Rushes through, makes mistakes",
                "outcome": "May need to start over",
                "experience": "Feels overwhelmed and pressured",
                "frustration_points": ["Time pressure", "Complexity"],
                "success_rate": 0.4,
            },
            UserType.IMPATIENT_USER: {
                "action": "Clicks rapidly, skips reading",
                "outcome": "May break things or get errors",
                "experience": "Gets frustrated with delays",
                "frustration_points": ["Slow response", "Too many clicks"],
                "success_rate": 0.5,
            },
        }

        return behaviors.get(user_type, behaviors[UserType.CASUAL_USER])

    def _calculate_frustration(
        self, user_type: UserType, interaction_point: str, behavior: Dict
    ) -> FrustrationLevel:
        """Calculate frustration level based on user type and behavior."""

        # Base frustration from success rate
        if behavior["success_rate"] >= 0.8:
            base_frustration = FrustrationLevel.NONE
        elif behavior["success_rate"] >= 0.6:
            base_frustration = FrustrationLevel.LOW
        elif behavior["success_rate"] >= 0.4:
            base_frustration = FrustrationLevel.MEDIUM
        else:
            base_frustration = FrustrationLevel.HIGH

        # Increase frustration for certain interaction points
        frustration_triggers = {
            "error": 1,  # Increase by 1 level
            "exception": 1,
            "validate": 0,
            "check": 0,
            "form": 1,  # Forms are often frustrating
            "submit": 0,
        }

        for trigger, increase in frustration_triggers.items():
            if trigger in interaction_point.lower():
                # Increase frustration level
                levels = list(FrustrationLevel)
                current_index = levels.index(base_frustration)
                new_index = min(current_index + increase, len(levels) - 1)
                base_frustration = levels[new_index]
                break

        return base_frustration

    def _get_expected_behavior(
        self, user_type: UserType, interaction_point: str
    ) -> str:
        """Get what the user expects to happen."""

        expectations = {
            UserType.NOVICE_USER: "Clear guidance and reassurance",
            UserType.CASUAL_USER: "Quick, intuitive interaction",
            UserType.EXPERT_USER: "Efficient, powerful options",
            UserType.STRESSED_USER: "Simple, forgiving interface",
            UserType.IMPATIENT_USER: "Instant response and results",
        }

        return expectations.get(user_type, "Intuitive interaction")

    def _extract_ux_issues(
        self, journeys: List[UserJourney], user_type: UserType
    ) -> List[UXIssue]:
        """Extract UX issues from user journeys."""
        issues = []

        for journey in journeys:
            if journey.frustration_points:
                for frustration_point in journey.frustration_points:
                    behavior = self._simulate_user_behavior(user_type, "")
                    issue = UXIssue(
                        issue_type="User Experience",
                        user_type=user_type,
                        frustration_level=self._calculate_frustration(
                            user_type, "", behavior
                        ),
                        description=f"{user_type.value} user: {frustration_point}",
                        user_quote=self._generate_user_quote(
                            user_type, frustration_point
                        ),
                        suggested_fix=self._suggest_fix_for_frustration(
                            frustration_point
                        ),
                        impact_on_conversion=self._assess_conversion_impact(
                            user_type, frustration_point
                        ),
                    )
                    issues.append(issue)

        return issues

    def _generate_user_quote(self, user_type: UserType, frustration_point: str) -> str:
        """Generate what the user would say/think."""

        quotes = {
            UserType.NOVICE_USER: [
                "I don't understand what this means",
                "Am I doing this right?",
                "I'm scared I'll break something",
            ],
            UserType.CASUAL_USER: [
                "Just let me get this done",
                "Why is this taking so long?",
                "This should be simpler",
            ],
            UserType.EXPERT_USER: [
                "Where are the keyboard shortcuts?",
                "This is so inefficient",
                "Let me customize this",
            ],
            UserType.STRESSED_USER: [
                "I don't have time for this",
                "This is too complicated right now",
                "I'm going to make a mistake",
            ],
            UserType.IMPATIENT_USER: [
                "Hurry up already!",
                "Too many clicks!",
                "Just work!",
            ],
        }

        import random

        return random.choice(quotes.get(user_type, ["This is frustrating"]))

    def _suggest_fix_for_frustration(self, frustration_point: str) -> str:
        """Suggest fixes for frustration points."""

        fix_suggestions = {
            "Technical jargon": "Use plain language or provide explanations",
            "Unclear next steps": "Add clear progress indicators and guidance",
            "Too many steps": "Simplify the workflow or provide shortcuts",
            "Unexpected behavior": "Make behavior more predictable and consistent",
            "Missing shortcuts": "Add keyboard shortcuts and power user features",
            "Slow response": "Optimize performance and add loading indicators",
            "Too many clicks": "Reduce clicks and streamline the interface",
            "Time pressure": "Add auto-save and recovery features",
            "Complexity": "Simplify interface or provide progressive disclosure",
        }

        return fix_suggestions.get(frustration_point, "Improve user experience design")

    def _assess_conversion_impact(
        self, user_type: UserType, frustration_point: str
    ) -> str:
        """Assess impact on user conversion/retention."""

        high_impact_issues = [
            "Technical jargon",
            "Unclear next steps",
            "Too many steps",
            "Unexpected behavior",
            "Time pressure",
            "Complexity",
        ]

        if frustration_point in high_impact_issues:
            return "High - Users may abandon the process"
        else:
            return "Medium - Users may be frustrated but complete the task"

    def _generate_psychology_report(
        self, issues: List[UXIssue], journeys: List[UserJourney]
    ) -> Dict[str, Any]:
        """Generate comprehensive psychology report."""

        # Group issues by user type
        issues_by_type = {}
        for issue in issues:
            user_type = issue.user_type.value
            if user_type not in issues_by_type:
                issues_by_type[user_type] = []
            issues_by_type[user_type].append(issue)

        # Group issues by frustration level
        issues_by_frustration = {}
        for issue in issues:
            level = issue.frustration_level.value
            if level not in issues_by_frustration:
                issues_by_frustration[level] = []
            issues_by_frustration[level].append(issue)

        return {
            "timestamp": datetime.now().isoformat(),
            "summary": {
                "total_issues": len(issues),
                "total_journeys": len(journeys),
                "critical_frustration_count": len(
                    issues_by_frustration.get("critical", [])
                ),
                "high_frustration_count": len(issues_by_frustration.get("high", [])),
                "user_types_affected": list(issues_by_type.keys()),
            },
            "issues_by_user_type": {
                user_type: [
                    {
                        "description": issue.description,
                        "user_quote": issue.user_quote,
                        "suggested_fix": issue.suggested_fix,
                        "frustration_level": issue.frustration_level.value,
                        "conversion_impact": issue.impact_on_conversion,
                    }
                    for issue in user_issues
                ]
                for user_type, user_issues in issues_by_type.items()
            },
            "issues_by_frustration": {
                level: [
                    {
                        "user_type": issue.user_type.value,
                        "description": issue.description,
                        "user_quote": issue.user_quote,
                        "suggested_fix": issue.suggested_fix,
                    }
                    for issue in frustration_issues
                ]
                for level, frustration_issues in issues_by_frustration.items()
            },
            "recommendations": self._generate_psychology_recommendations(issues),
        }

    def _generate_psychology_recommendations(self, issues: List[UXIssue]) -> List[str]:
        """Generate recommendations based on psychology analysis."""

        recommendations = []

        # Analyze common patterns
        user_types = set(issue.user_type for issue in issues)
        frustration_levels = [issue.frustration_level for issue in issues]

        if UserType.NOVICE_USER in user_types:
            recommendations.append(
                "🎯 Add guided tutorials and tooltips for novice users"
            )

        if UserType.EXPERT_USER in user_types:
            recommendations.append(
                "⚡ Implement keyboard shortcuts and advanced features"
            )

        if UserType.STRESSED_USER in user_types:
            recommendations.append(
                "🧘 Add stress-reducing features like auto-save and recovery"
            )

        if UserType.IMPATIENT_USER in user_types:
            recommendations.append("⚡ Optimize performance and reduce click counts")

        if any(
            level in [FrustrationLevel.HIGH, FrustrationLevel.CRITICAL]
            for level in frustration_levels
        ):
            recommendations.append(
                "🚨 URGENT: Address critical frustration points immediately"
            )

        return recommendations

    def _get_python_files(self) -> List[Path]:
        """Get Python files to analyze."""
        python_files = []
        for file_path in self.project_root.rglob("*.py"):
            if any(
                skip in str(file_path)
                for skip in ["venv/", ".venv/", "__pycache__/", ".git/", "test_"]
            ):
                continue
            python_files.append(file_path)
        return python_files


# CLI Interface
if __name__ == "__main__":
    import sys

    project_root = Path(__file__).parent
    simulator = UserPsychologySimulator(project_root)

    target_file = Path(sys.argv[1]) if len(sys.argv) > 1 else None

    asyncio.run(simulator.simulate_user_interactions(target_file))
