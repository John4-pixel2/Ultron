#!/usr/bin/env python3
"""
AQUAL University - Clean Code Learning System.

Integrates clean code principles and side effect management
into the AQUAL framework for continuous learning and improvement.
"""

import asyncio
import json
import uuid
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple


class CleanCodePrinciple(Enum):
    """Clean code principles."""

    SINGLE_RESPONSIBILITY = "single_responsibility"
    NO_SIDE_EFFECTS = "no_side_effects"
    HONEST_FUNCTION_NAMES = "honest_function_names"
    PURE_FUNCTIONS = "pure_functions"
    IMMUTABILITY = "immutability"
    DEPENDENCY_INJECTION = "dependency_injection"
    ERROR_HANDLING = "error_handling"
    TESTABILITY = "testability"


class IssueSeverity(Enum):
    """Issue severity levels."""

    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


@dataclass
class CodeIssue:
    """Represents a code issue found during analysis."""

    issue_id: str
    principle: CleanCodePrinciple
    severity: IssueSeverity
    file_path: str
    function_name: str
    issue_description: str
    problematic_code: str
    suggested_fix: str
    side_effects: List[str] = field(default_factory=list)
    created_at: datetime = field(default_factory=datetime.now)


@dataclass
class CleanCodeLesson:
    """Represents a clean code lesson learned."""

    lesson_id: str
    title: str
    principle: CleanCodePrinciple
    description: str
    example_problem: str
    example_solution: str
    key_takeaway: str
    related_issues: List[str] = field(default_factory=list)
    created_at: datetime = field(default_factory=datetime.now)


class AQUALUniversityCleanCode:
    """AQUAL University Clean Code Learning System."""

    def __init__(self, project_root: Path):
        self.project_root = project_root
        self.knowledge_base = (
            project_root / ".mission_data" / "aqual_university_clean_code.json"
        )
        self.issues_log = project_root / ".mission_data" / "clean_code_issues.json"
        self.lessons_db = project_root / ".mission_data" / "clean_code_lessons.json"

        self._initialize_university()
        self._load_your_insights()

    def _initialize_university(self):
        """Initialize clean code university system."""
        self.knowledge_base.parent.mkdir(exist_ok=True)
        self.issues_log.parent.mkdir(exist_ok=True)
        self.lessons_db.parent.mkdir(exist_ok=True)

        if not self.knowledge_base.exists():
            initial_knowledge = {
                "clean_code_principles": {},
                "best_practices": {},
                "anti_patterns": {},
                "framework_guidelines": {},
                "created_at": datetime.now().isoformat(),
            }
            with open(self.knowledge_base, "w") as f:
                json.dump(initial_knowledge, f, indent=2)

        if not self.issues_log.exists():
            initial_issues = {
                "detected_issues": [],
                "fixed_issues": [],
                "learning_patterns": {},
                "created_at": datetime.now().isoformat(),
            }
            with open(self.issues_log, "w") as f:
                json.dump(initial_issues, f, indent=2)

        if not self.lessons_db.exists():
            initial_lessons = {
                "lessons": [],
                "framework_lessons": [],
                "user_insights": [],
                "created_at": datetime.now().isoformat(),
            }
            with open(self.lessons_db, "w") as f:
                json.dump(initial_lessons, f, indent=2)

    def _load_your_insights(self):
        """Load your specific insights about side effects."""
        # Your specific lesson about side effects
        side_effect_lesson = CleanCodeLesson(
            lesson_id=str(uuid.uuid4()),
            title="Side Effects: When Functions Lie",
            principle=CleanCodePrinciple.NO_SIDE_EFFECTS,
            description="""
            A side effect occurs when a function modifies state outside its own scope
            or interacts with the outside world. When code does more than it promises
            on the surface, bugs find their way in.
            """,
            example_problem="""
            def check_password(current_password):
                if password_matches(current_password):
                    start_session()  # SIDE EFFECT!
                    return True
                return False

            # Function name promises to "check" - nothing more
            # But it also reinitializes the session
            # User's cart becomes empty, preferences reset
            """,
            example_solution="""
            def check_password(current_password):
                # Function does ONE thing: check password
                return password_matches(current_password)

            def handle_user_session():
                # Separate function handles session
                if check_password(get_current_password()):
                    start_session()
                    restore_user_state()
            """,
            key_takeaway="Side effects my functions lie, and lies become bugs. Keep it honest.",
        )

        self._save_lesson(side_effect_lesson)

    def analyze_framework_for_side_effects(self) -> List[CodeIssue]:
        """Analyze AQUAL framework for side effect issues."""
        issues = []

        # Analyze key framework files
        framework_files = [
            "master_somalier_system.py",
            "documentation_somalier_agent.py",
            "harvester_file_system.py",
            "file_upload_system.py",
            "banking_auth_demo.py",
        ]

        for file_name in framework_files:
            file_path = self.project_root / file_name
            if file_path.exists():
                file_issues = self._analyze_file_for_side_effects(file_path)
                issues.extend(file_issues)

        # Save detected issues
        self._save_issues(issues)

        return issues

    def _analyze_file_for_side_effects(self, file_path: Path) -> List[CodeIssue]:
        """Analyze a single file for side effect issues."""
        issues = []

        try:
            with open(file_path, "r", encoding="utf-8") as f:
                content = f.read()
                lines = content.split("\n")

            # Look for potential side effect patterns
            for i, line in enumerate(lines, 1):
                line_stripped = line.strip()

                # Pattern 1: Functions that modify global state
                if "def " in line and (
                    "session" in line_stripped.lower()
                    or "global" in line_stripped.lower()
                    or "write" in line_stripped.lower()
                    or "save" in line_stripped.lower()
                ):

                    function_name = self._extract_function_name(line)
                    if function_name:
                        issue = CodeIssue(
                            issue_id=str(uuid.uuid4()),
                            principle=CleanCodePrinciple.NO_SIDE_EFFECTS,
                            severity=IssueSeverity.MEDIUM,
                            file_path=str(file_path),
                            function_name=function_name,
                            issue_description=f"Function '{function_name}' may have side effects",
                            problematic_code=line_stripped,
                            suggested_fix="Consider separating side effects from pure logic",
                            side_effects=[
                                "Potential state modification",
                                "File I/O",
                                "Session management",
                            ],
                        )
                        issues.append(issue)

                # Pattern 2: Functions that do multiple things
                if "def " in line and (
                    " and " in line_stripped
                    or " then " in line_stripped.lower()
                    or " also " in line_stripped.lower()
                ):

                    function_name = self._extract_function_name(line)
                    if function_name:
                        issue = CodeIssue(
                            issue_id=str(uuid.uuid4()),
                            principle=CleanCodePrinciple.SINGLE_RESPONSIBILITY,
                            severity=IssueSeverity.MEDIUM,
                            file_path=str(file_path),
                            function_name=function_name,
                            issue_description=f"Function '{function_name}' may violate single responsibility principle",
                            problematic_code=line_stripped,
                            suggested_fix="Split into multiple focused functions",
                            side_effects=["Multiple responsibilities"],
                        )
                        issues.append(issue)

                # Pattern 3: Dishonest function names
                if "def " in line:
                    function_name = self._extract_function_name(line)
                    if function_name:
                        # Check if function name is honest
                        if not self._is_function_name_honest(
                            function_name, line_stripped
                        ):
                            issue = CodeIssue(
                                issue_id=str(uuid.uuid4()),
                                principle=CleanCodePrinciple.HONEST_FUNCTION_NAMES,
                                severity=IssueSeverity.HIGH,
                                file_path=str(file_path),
                                function_name=function_name,
                                issue_description=f"Function '{function_name}' name may not honestly describe its behavior",
                                problematic_code=line_stripped,
                                suggested_fix="Rename function to accurately reflect its behavior",
                                side_effects=[
                                    "Misleading interface",
                                    "Hidden side effects",
                                ],
                            )
                            issues.append(issue)

        except Exception as e:
            print(f"Error analyzing {file_path}: {e}")

        return issues

    def _extract_function_name(self, line: str) -> Optional[str]:
        """Extract function name from definition line."""
        if "def " in line:
            parts = line.split("def ")[1].split("(")[0].strip()
            return parts
        return None

    def _is_function_name_honest(self, function_name: str, line_content: str) -> bool:
        """Check if function name honestly describes its behavior."""
        function_name_lower = function_name.lower()
        line_content_lower = line_content.lower()

        # Check for common dishonest patterns
        dishonest_patterns = {
            "get": ["set", "save", "write", "delete", "create", "update"],
            "check": ["start", "stop", "initialize", "reset", "clear"],
            "validate": ["process", "transform", "execute", "run"],
            "calculate": ["store", "save", "write", "send"],
            "analyze": ["modify", "change", "update", "delete"],
        }

        for prefix, dishonest_actions in dishonest_patterns.items():
            if function_name_lower.startswith(prefix):
                for action in dishonest_actions:
                    if action in line_content_lower:
                        return False

        return True

    def generate_framework_improvements(
        self, issues: List[CodeIssue]
    ) -> List[Dict[str, Any]]:
        """Generate framework improvement suggestions."""
        improvements = []

        # Group issues by principle
        issues_by_principle = {}
        for issue in issues:
            if issue.principle not in issues_by_principle:
                issues_by_principle[issue.principle] = []
            issues_by_principle[issue.principle].append(issue)

        # Generate improvements for each principle
        for principle, principle_issues in issues_by_principle.items():
            if principle == CleanCodePrinciple.NO_SIDE_EFFECTS:
                improvement = {
                    "principle": principle.value,
                    "issue_count": len(principle_issues),
                    "improvement": "Implement Pure Function Pattern",
                    "description": "Separate pure logic from side effects using pure functions",
                    "action_items": [
                        "Extract pure functions from existing code",
                        "Create separate side effect handlers",
                        "Use dependency injection for external dependencies",
                        "Implement command-query separation",
                    ],
                    "framework_impact": "High - Improves reliability and testability",
                }
                improvements.append(improvement)

            elif principle == CleanCodePrinciple.SINGLE_RESPONSIBILITY:
                improvement = {
                    "principle": principle.value,
                    "issue_count": len(principle_issues),
                    "improvement": "Apply Single Responsibility Principle",
                    "description": "Ensure each function has one, and only one, reason to change",
                    "action_items": [
                        "Split multi-responsibility functions",
                        "Create focused, single-purpose methods",
                        "Use composition over inheritance",
                        "Implement clear interfaces",
                    ],
                    "framework_impact": "Medium - Improves maintainability",
                }
                improvements.append(improvement)

            elif principle == CleanCodePrinciple.HONEST_FUNCTION_NAMES:
                improvement = {
                    "principle": principle.value,
                    "issue_count": len(principle_issues),
                    "improvement": "Implement Honest Naming Convention",
                    "description": "Function names should accurately describe their behavior",
                    "action_items": [
                        "Rename dishonest functions",
                        "Use verb-noun naming patterns",
                        "Document side effects explicitly",
                        "Create clear interfaces",
                    ],
                    "framework_impact": "High - Reduces bugs and improves usability",
                }
                improvements.append(improvement)

        return improvements

    def create_framework_guidelines(self) -> Dict[str, Any]:
        """Create clean code guidelines for AQUAL framework."""
        guidelines = {
            "framework_name": "AQUAL Multi-Layer Agentic Framework",
            "clean_code_principles": {
                "no_side_effects": {
                    "description": "Functions should not modify state outside their scope",
                    "implementation": "Use pure functions and separate side effect handlers",
                    "examples": [
                        "❌ Bad: check_password() that starts session",
                        "✅ Good: check_password() returns boolean, handle_session() manages state",
                    ],
                    "framework_application": "Critical for agent swarm coordination",
                },
                "single_responsibility": {
                    "description": "Each function should have one reason to change",
                    "implementation": "Split complex functions into focused units",
                    "examples": [
                        "❌ Bad: process_document() that extracts, analyzes, and saves",
                        "✅ Good: extract_content(), analyze_document(), save_results()",
                    ],
                    "framework_application": "Essential for agent specialization",
                },
                "honest_naming": {
                    "description": "Function names must accurately describe behavior",
                    "implementation": "Use descriptive, honest naming conventions",
                    "examples": [
                        "❌ Bad: get_user() that creates user if not exists",
                        "✅ Good: get_user() retrieves, create_user_if_missing() creates",
                    ],
                    "framework_application": "Critical for swarm communication",
                },
            },
            "agent_specific_guidelines": {
                "master_somalier": {
                    "pure_coordination": "Coordination logic should be pure",
                    "side_effect_separation": "State changes handled separately",
                    "honest_interfaces": "Agent communication must be explicit",
                },
                "documentation_somalier": {
                    "pure_generation": "Document generation should be pure",
                    "file_operations": "File I/O handled separately",
                    "clear_contracts": "Function signatures must be honest",
                },
                "security_agents": {
                    "pure_validation": "Security checks should be pure",
                    "state_changes": "Security state changes explicit",
                    "clear_audit": "All side effects audited",
                },
            },
            "healing_integration": {
                "self_healing_clean_code": "Apply clean code principles to self-healing system",
                "honest_healing": "Healing functions should honestly describe their actions",
                "pure_analysis": "System analysis should be pure logic",
                "separated_recovery": "Recovery actions handled separately",
            },
            "created_at": datetime.now().isoformat(),
        }

        # Save guidelines
        with open(self.knowledge_base, "r") as f:
            knowledge = json.load(f)

        knowledge["framework_guidelines"] = guidelines

        with open(self.knowledge_base, "w") as f:
            json.dump(knowledge, f, indent=2)

        return guidelines

    def _save_lesson(self, lesson: CleanCodeLesson):
        """Save lesson to lessons database."""
        with open(self.lessons_db, "r") as f:
            lessons_data = json.load(f)

        lesson_data = {
            "lesson_id": lesson.lesson_id,
            "title": lesson.title,
            "principle": lesson.principle.value,
            "description": lesson.description,
            "example_problem": lesson.example_problem,
            "example_solution": lesson.example_solution,
            "key_takeaway": lesson.key_takeaway,
            "related_issues": lesson.related_issues,
            "created_at": lesson.created_at.isoformat(),
        }

        lessons_data["user_insights"].append(lesson_data)

        with open(self.lessons_db, "w") as f:
            json.dump(lessons_data, f, indent=2)

    def _save_issues(self, issues: List[CodeIssue]):
        """Save detected issues."""
        with open(self.issues_log, "r") as f:
            issues_data = json.load(f)

        for issue in issues:
            issue_data = {
                "issue_id": issue.issue_id,
                "principle": issue.principle.value,
                "severity": issue.severity.value,
                "file_path": issue.file_path,
                "function_name": issue.function_name,
                "issue_description": issue.issue_description,
                "problematic_code": issue.problematic_code,
                "suggested_fix": issue.suggested_fix,
                "side_effects": issue.side_effects,
                "created_at": issue.created_at.isoformat(),
            }
            issues_data["detected_issues"].append(issue_data)

        with open(self.issues_log, "w") as f:
            json.dump(issues_data, f, indent=2)

    async def run_clean_code_analysis(self) -> Dict[str, Any]:
        """Run complete clean code analysis on AQUAL framework."""
        print("🎓 AQUAL University - Clean Code Analysis")
        print("=" * 50)

        # Analyze framework for issues
        print("🔍 Analyzing framework for side effects...")
        issues = self.analyze_framework_for_side_effects()

        print(f"📊 Found {len(issues)} potential issues")

        # Generate improvements
        print("🚀 Generating framework improvements...")
        improvements = self.generate_framework_improvements(issues)

        # Create guidelines
        print("📚 Creating framework guidelines...")
        guidelines = self.create_framework_guidelines()

        # Summary
        summary = {
            "analysis_date": datetime.now().isoformat(),
            "total_issues": len(issues),
            "issues_by_severity": {
                "critical": len(
                    [i for i in issues if i.severity == IssueSeverity.CRITICAL]
                ),
                "high": len([i for i in issues if i.severity == IssueSeverity.HIGH]),
                "medium": len(
                    [i for i in issues if i.severity == IssueSeverity.MEDIUM]
                ),
                "low": len([i for i in issues if i.severity == IssueSeverity.LOW]),
            },
            "issues_by_principle": {
                principle.value: len([i for i in issues if i.principle == principle])
                for principle in CleanCodePrinciple
            },
            "improvements_generated": len(improvements),
            "guidelines_created": True,
            "key_insight": "Side effects my functions lie, and lies become bugs. Keep it honest.",
        }

        print(f"✅ Analysis complete: {summary['total_issues']} issues found")
        print(f"🎯 Key insight: {summary['key_insight']}")

        return {
            "summary": summary,
            "issues": issues,
            "improvements": improvements,
            "guidelines": guidelines,
        }


# CLI Interface
async def aqual_university_cli():
    """Command line interface for AQUAL University Clean Code."""
    university = AQUALUniversityCleanCode(Path("."))

    print("🎓 AQUAL University - Clean Code Learning System")
    print("=" * 60)
    print("Learning from side effects and improving framework quality")
    print()

    # Run analysis
    results = await university.run_clean_code_analysis()

    print("\n📊 ANALYSIS SUMMARY")
    print("-" * 30)
    summary = results["summary"]
    print(f"Total Issues: {summary['total_issues']}")
    print(f"Critical: {summary['issues_by_severity']['critical']}")
    print(f"High: {summary['issues_by_severity']['high']}")
    print(f"Medium: {summary['issues_by_severity']['medium']}")
    print(f"Low: {summary['issues_by_severity']['low']}")

    print("\n🚀 IMPROVEMENTS GENERATED")
    print("-" * 30)
    for improvement in results["improvements"]:
        print(f"• {improvement['improvement']}")
        print(f"  Impact: {improvement['framework_impact']}")
        print(f"  Issues: {improvement['issue_count']}")

    print("\n📚 FRAMEWORK GUIDELINES CREATED")
    print("-" * 30)
    guidelines = results["guidelines"]
    print(f"Principles: {len(guidelines['clean_code_principles'])}")
    print(f"Agent Guidelines: {len(guidelines['agent_specific_guidelines'])}")

    print(f"\n🎯 KEY TAKEAWAY")
    print("-" * 30)
    print("Side effects my functions lie, and lies become bugs. Keep it honest.")

    print(f"\n✅ Results saved to .mission_data/")


if __name__ == "__main__":
    asyncio.run(aqual_university_cli())
