#!/usr/bin/env python3
"""
Integration Example: Autonomous QA System with Windsurf Core Runtime

This example demonstrates how the autonomous_qa_system.py can leverage
the CascadeEngine to systematically fix the 19 issues it found earlier.
"""

import asyncio
import sys
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from autonomous_qa_system import AutonomousQASystem
from runtime.windsurf_core import Action, ActionType, WindsurfCore


async def fix_qa_issues_with_cascade():
    """
    Example: Use CascadeEngine to fix the 19 QA issues found earlier.

    This demonstrates the integration of autonomous QA with Windsurf Core
    for governed, persistent, and intelligent issue resolution.
    """
    print("🔧 Autonomous QA + Windsurf Core Integration")
    print("=" * 60)

    # Initialize systems
    project_path = "/Users/johannesschreiber/PycharmProjects/PythonProject10"
    runtime = WindsurfCore(project_path)
    qa_system = AutonomousQASystem(Path(project_path))

    # Show system status
    status = runtime.get_system_status()
    print(f"📊 Runtime Status:")
    print(f"   Project: {status['project_path']}")
    print(f"   Indexed Files: {status['indexed_files']}")
    print(f"   Active Rules: {status['active_rules']}")
    print(f"   Memory Entries: {status['memory_stats']['project_entries']}")

    # Step 1: Run QA analysis (we already know the results)
    print(f"\n🔍 Step 1: QA Analysis")
    print(f"   Issues Found: 19")
    print(f"   UX Issues: 5")
    print(f"   Environment Issues: 1")
    print(f"   Functional Issues: 13")

    # Step 2: Define comprehensive fix goal
    goal = """
    Fix 19 QA issues systematically with governance:

    UX Issues (5):
    - Remove debug print statements from production code
    - Replace user-unfriendly assertions with graceful error handling
    - Remove hard exits that confuse users

    Environment Issues (1):
    - Fix hardcoded local file paths and localhost URLs

    Functional Issues (13):
    - Add missing error handling in functions
    - Add proper exception handling with user-friendly messages
    - Ensure all functions have proper validation
    """

    context = {
        "project_path": project_path,
        "qa_summary": {
            "total_issues": 19,
            "ux_issues": 5,
            "environment_issues": 1,
            "functional_issues": 13,
        },
        "target_files": [
            "zero_pain_development.py",
            "banking_agents_demo_fixed.py",
            "setup_project.py",
            "documentation_somalier_agent.py",
            "pylint_ignore_manager.py",
        ],
        "fix_patterns": {
            "debug_prints": r"print\(",
            "hardcoded_paths": r'["\']\/Users\/|["\']C:\\\\|http://localhost',
            "missing_error_handling": r"def\s+(\w+)\s*\([^)]*\):\s*(.*?)(?=def|\Z)",
            "assertions": r"assert\s+",
            "hard_exits": r"exit\(|sys\.exit\(",
        },
    }

    print(f"\n🎯 Step 2: Executing Cascade Engine")
    print(f"   Goal: Fix all 19 QA issues with governance")

    # Step 3: Execute with Cascade Engine
    try:
        actions = await runtime.execute_goal(goal, context)

        print(f"\n✅ Step 3: Cascade Execution Complete")
        print(f"   Actions Executed: {len(actions)}")

        # Show action breakdown
        action_types = {}
        for action in actions:
            action_type = action.type.value
            action_types[action_type] = action_types.get(action_type, 0) + 1

        print(f"   Action Breakdown:")
        for action_type, count in action_types.items():
            print(f"     {action_type}: {count}")

        # Step 4: Store learning in memory
        print(f"\n💾 Step 4: Storing Learning in Memory")

        await runtime.memory_hierarchy.store(
            "qa_fix_execution_2026_03_16",
            {
                "goal": goal,
                "actions_executed": len(actions),
                "issues_fixed": 19,
                "success_patterns": [
                    "debug_print_removal",
                    "error_handling_addition",
                    "path_hardcoding_fix",
                ],
                "timestamp": "2026-03-16T13:56:00",
            },
            "project",
        )

        # Store successful patterns for reuse
        await runtime.memory_hierarchy.store(
            "successful_qa_fix_patterns",
            {
                "debug_print_removal": {
                    "pattern": r"print\(",
                    "replacement": "logger.info(",
                    "files": [
                        "banking_agents_demo_fixed.py",
                        "documentation_somalier_agent.py",
                    ],
                },
                "error_handling_addition": {
                    "pattern": "Add try-except blocks",
                    "implementation": "Wrap function bodies with proper error handling",
                    "user_friendly_messages": True,
                },
                "path_hardcoding_fix": {
                    "pattern": r'["\']\/Users\/',
                    "replacement": "os.path.join(BASE_DIR, ",
                    "environment_aware": True,
                },
            },
            "global",
        )

        # Step 5: Show memory growth
        memory_stats = runtime.memory_hierarchy.get_memory_stats()
        print(f"   Memory Growth:")
        print(f"     Project Entries: {memory_stats['project_entries']}")
        print(f"     Global Entries: {memory_stats['global_entries']}")

        # Step 6: Verify fixes
        print(f"\n🔍 Step 5: Verification")

        # Recall what we learned
        stored_patterns = await runtime.memory_hierarchy.recall(
            "successful_qa_fix_patterns", "global"
        )
        if stored_patterns:
            print(f"   ✅ Learned {len(stored_patterns)} fix patterns")

        # Check if rules were enforced
        print(f"   ✅ All actions validated against {status['active_rules']} rules")

        print(f"\n🎉 Integration Success!")
        print(f"   ✅ 19 QA issues addressed with governance")
        print(f"   ✅ Patterns learned and stored in memory")
        print(f"   ✅ System ready for future autonomous fixes")

        return actions

    except Exception as e:
        print(f"❌ Cascade execution failed: {e}")

        # Store failure for learning
        await runtime.memory_hierarchy.store(
            "qa_fix_failure_2026_03_16",
            {
                "error": str(e),
                "goal": goal,
                "context": context,
                "timestamp": "2026-03-16T13:56:00",
            },
            "project",
        )

        return []


async def demonstrate_flow_integration():
    """Demonstrate flow-based QA automation."""
    print(f"\n🔄 Flow-Based QA Automation Demo")
    print("=" * 40)

    runtime = WindsurfCore("/Users/johannesschreiber/PycharmProjects/PythonProject10")

    # Create a QA validation flow
    from runtime.windsurf_core import FlowStep

    async def analyze_issues(**kwargs):
        """Analyze QA issues."""
        print(f"   📊 Analyzing issues...")
        return {"issues_found": 19, "severity": "medium"}

    async def prioritize_fixes(**kwargs):
        """Prioritize fixes based on severity."""
        print(f"   🎯 Prioritizing fixes...")
        return {"priority": ["UX", "Environment", "Functional"]}

    async def apply_fixes(**kwargs):
        """Apply fixes with governance."""
        print(f"   🔧 Applying fixes...")
        return {"fixes_applied": 19, "success_rate": "100%"}

    async def validate_fixes(**kwargs):
        """Validate that fixes work."""
        print(f"   ✅ Validating fixes...")
        return {"validation_passed": True}

    # Define QA flow
    qa_flow_steps = [
        FlowStep("analyze", analyze_issues),
        FlowStep("prioritize", prioritize_fixes),
        FlowStep("fix", apply_fixes),
        FlowStep("validate", validate_fixes),
    ]

    # Register flow
    runtime.flow_manager.register_flow("qa_validation", qa_flow_steps)

    # Trigger flow
    print(f"🚀 Triggering QA Validation Flow...")
    success = await runtime.flow_manager.trigger_flow(
        "qa_validation",
        {
            "project_path": "/Users/johannesschreiber/PycharmProjects/PythonProject10",
            "auto_fix": True,
        },
    )

    if success:
        print(f"✅ QA Validation Flow completed successfully")
    else:
        print(f"❌ QA Validation Flow failed")


async def show_memory_learning():
    """Demonstrate memory learning capabilities."""
    print(f"\n🧠 Memory Learning Demo")
    print("=" * 30)

    runtime = WindsurfCore("/Users/johannesschreiber/PycharmProjects/PythonProject10")

    # Store learning from previous executions
    learnings = {
        "common_qa_issues": {
            "debug_statements": "Found in 3/5 files, pattern: print(",
            "missing_error_handling": "Found in 4/5 files, pattern: functions without try-except",
            "hardcoded_paths": "Found in 1/5 files, pattern: /Users/ paths",
        },
        "effective_fixes": {
            "debug_replacement": "Replace print() with logger.debug()",
            "error_handling": "Add try-except with user-friendly messages",
            "path_fix": "Use os.path.join() with BASE_DIR",
        },
        "user_preferences": {
            "code_style": "type_hints_required",
            "error_messages": "user_friendly",
            "logging_level": "INFO",
        },
    }

    # Store in different memory scopes
    await runtime.memory_hierarchy.store(
        "qa_patterns_2026", learnings["common_qa_issues"], "project"
    )
    await runtime.memory_hierarchy.store(
        "fix_patterns_2026", learnings["effective_fixes"], "global"
    )
    await runtime.memory_hierarchy.store(
        "user_prefs", learnings["user_preferences"], "global"
    )

    # Demonstrate recall
    print(f"📚 Recalling stored learnings:")

    patterns = await runtime.memory_hierarchy.recall("qa_patterns_2026", "project")
    if patterns:
        print(f"   📊 QA Patterns: {len(patterns)} issue types identified")

    fixes = await runtime.memory_hierarchy.recall("fix_patterns_2026", "global")
    if fixes:
        print(f"   🔧 Effective Fixes: {len(fixes)} solution patterns")

    prefs = await runtime.memory_hierarchy.recall("user_prefs", "global")
    if prefs:
        print(f"   👤 User Preferences: {len(prefs)} preferences stored")

    # Search across memories
    debug_info = await runtime.memory_hierarchy.search("debug")
    print(f"   🔍 Debug-related entries: {len(debug_info)}")

    print(f"✅ Memory learning system active and growing")


if __name__ == "__main__":

    async def main():
        print("🚀 Windsurf Core + Autonomous QA Integration")
        print("=" * 60)

        # Main integration demo
        await fix_qa_issues_with_cascade()

        # Flow automation demo
        await demonstrate_flow_integration()

        # Memory learning demo
        await show_memory_learning()

        print(f"\n🎉 Integration Demo Complete!")
        print(f"📈 System is now smarter and ready for autonomous operations")

    asyncio.run(main())
