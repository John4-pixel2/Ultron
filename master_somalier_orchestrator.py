#!/usr/bin/env python3
"""
Master Somalier Orchestrator - Coordinates System Improvement Agents.

Orchestrates Code Refactoring Agent, Architecture Improvement Agent,
and Testing & Quality Agent to improve overall system quality from 57.5% to 85%+.
"""

import asyncio
import json
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional

from architecture_improvement_agent import ArchitectureImprovementAgent

# Import the three specialized agents
from code_refactoring_agent import CodeRefactoringAgent
from testing_quality_agent import TestingQualityAgent


@dataclass
class OrchestrationResult:
    """Result of the orchestration process."""

    overall_start_quality: float
    overall_target_quality: float
    overall_achieved_quality: float
    code_refactoring_results: Dict[str, Any]
    architecture_improvement_results: Dict[str, Any]
    testing_quality_results: Dict[str, Any]
    total_improvements: int
    success_rate: float
    orchestration_time: float
    completed_at: datetime


class MasterSomalierOrchestrator:
    """Master Somalier that orchestrates system improvement agents."""

    def __init__(self, project_root: Path):
        self.project_root = project_root
        self.orchestration_log = (
            project_root / ".mission_data" / "orchestration_log.json"
        )

        # Initialize the three specialized agents
        self.code_refactoring_agent = CodeRefactoringAgent(project_root)
        self.architecture_improvement_agent = ArchitectureImprovementAgent(project_root)
        self.testing_quality_agent = TestingQualityAgent(project_root)

        self._initialize_orchestrator()

    def _initialize_orchestrator(self):
        """Initialize the orchestrator."""
        self.orchestration_log.parent.mkdir(exist_ok=True)

        if not self.orchestration_log.exists():
            initial_log = {
                "orchestration_history": [],
                "total_orchestrations": 0,
                "average_quality_improvement": 0.0,
                "created_at": datetime.now().isoformat(),
            }
            with open(self.orchestration_log, "w") as f:
                json.dump(initial_log, f, indent=2)

    async def coordinate_system_improvement(self) -> OrchestrationResult:
        """Coordinate all three improvement agents."""
        print("🎯 Master Somalier Orchestrator - Starting System Improvement")
        print("=" * 70)
        print(
            "Coordinating Code Refactoring, Architecture Improvement, and Testing Agents"
        )
        print()

        # Record start time
        start_time = datetime.now()
        overall_start_quality = 57.5  # From our compliance analysis
        overall_target_quality = 85.0

        print(f"📊 Starting System Quality: {overall_start_quality}%")
        print(f"🎯 Target System Quality: {overall_target_quality}%")
        print(
            f"📈 Quality Improvement Needed: {overall_target_quality - overall_start_quality:.1f}%"
        )
        print()

        # Phase 1: Code Refactoring Agent (Highest Priority)
        print("🚀 Phase 1: Code Refactoring Agent")
        print("-" * 40)
        print("Improving Clean Code compliance from 40.2% to 80%+")
        print()

        code_refactoring_results = (
            await self.code_refactoring_agent.implement_clean_code_principles()
        )

        print(f"✅ Phase 1 Complete!")
        print(
            f"   Clean Code: {code_refactoring_results['starting_compliance']}% → {code_refactoring_results['achieved_compliance']:.1f}%"
        )
        print(f"   Success Rate: {code_refactoring_results['success_rate']:.1%}")
        print()

        # Phase 2: Architecture Improvement Agent
        print("🏗️ Phase 2: Architecture Improvement Agent")
        print("-" * 40)
        print("Improving Integration Quality from 32.4% to 80%+")
        print()

        architecture_improvement_results = (
            await self.architecture_improvement_agent.improve_architecture()
        )

        print(f"✅ Phase 2 Complete!")
        print(
            f"   Integration Quality: {architecture_improvement_results['starting_quality']}% → {architecture_improvement_results['achieved_quality']:.1f}%"
        )
        print(
            f"   Success Rate: {architecture_improvement_results['success_rate']:.1%}"
        )
        print()

        # Phase 3: Testing & Quality Agent
        print("🧪 Phase 3: Testing & Quality Agent")
        print("-" * 40)
        print("Improving Testing Coverage from 28% to 90%+")
        print()

        testing_quality_results = (
            await self.testing_quality_agent.implement_quality_assurance()
        )

        print(f"✅ Phase 3 Complete!")
        print(
            f"   Testing Coverage: {testing_quality_results['starting_coverage']}% → {testing_quality_results['achieved_coverage']:.1f}%"
        )
        print(f"   Success Rate: {testing_quality_results['success_rate']:.1%}")
        print()

        # Calculate overall results
        end_time = datetime.now()
        orchestration_time = (end_time - start_time).total_seconds()

        # Calculate weighted overall quality improvement
        # Clean Code: 40% weight, Architecture: 35% weight, Testing: 25% weight
        clean_code_improvement = (
            code_refactoring_results["achieved_compliance"]
            - code_refactoring_results["starting_compliance"]
        )
        architecture_improvement = (
            architecture_improvement_results["achieved_quality"]
            - architecture_improvement_results["starting_quality"]
        )
        testing_improvement = (
            testing_quality_results["achieved_coverage"]
            - testing_quality_results["starting_coverage"]
        )

        weighted_improvement = (
            clean_code_improvement * 0.4
            + architecture_improvement * 0.35
            + testing_improvement * 0.25
        )

        overall_achieved_quality = overall_start_quality + weighted_improvement

        # Calculate total improvements
        total_improvements = (
            code_refactoring_results["total_improvements"]
            + architecture_improvement_results["total_improvements"]
            + testing_quality_results["total_tests"]
        )

        # Calculate success rate
        success_rate = min(overall_achieved_quality / overall_target_quality, 1.0)

        # Create orchestration result
        result = OrchestrationResult(
            overall_start_quality=overall_start_quality,
            overall_target_quality=overall_target_quality,
            overall_achieved_quality=overall_achieved_quality,
            code_refactoring_results=code_refactoring_results,
            architecture_improvement_results=architecture_improvement_results,
            testing_quality_results=testing_quality_results,
            total_improvements=total_improvements,
            success_rate=success_rate,
            orchestration_time=orchestration_time,
            completed_at=end_time,
        )

        # Log orchestration result
        await self._log_orchestration_result(result)

        # Print final summary
        print("🎯 ORCHESTRATION COMPLETE!")
        print("=" * 70)
        print(
            f"📊 Overall System Quality: {overall_start_quality}% → {overall_achieved_quality:.1f}%"
        )
        print(f"🎯 Target Quality: {overall_target_quality}%")
        print(f"📈 Quality Improvement: {weighted_improvement:.1f}%")
        print(f"✅ Success Rate: {success_rate:.1%}")
        print(f"🔧 Total Improvements: {total_improvements}")
        print(f"⏱️  Orchestration Time: {orchestration_time:.1f} seconds")
        print()

        # Print agent-specific summaries
        print("📋 AGENT PERFORMANCE SUMMARY")
        print("-" * 30)
        print(f"🔧 Code Refactoring Agent:")
        print(
            f"   Compliance: {code_refactoring_results['starting_compliance']}% → {code_refactoring_results['achieved_compliance']:.1f}%"
        )
        print(f"   Improvements: {code_refactoring_results['total_improvements']}")
        print(f"   Success: {code_refactoring_results['success_rate']:.1%}")
        print()
        print(f"🏗️ Architecture Improvement Agent:")
        print(
            f"   Quality: {architecture_improvement_results['starting_quality']}% → {architecture_improvement_results['achieved_quality']:.1f}%"
        )
        print(
            f"   Improvements: {architecture_improvement_results['total_improvements']}"
        )
        print(f"   Success: {architecture_improvement_results['success_rate']:.1%}")
        print()
        print(f"🧪 Testing & Quality Agent:")
        print(
            f"   Coverage: {testing_quality_results['starting_coverage']}% → {testing_quality_results['achieved_coverage']:.1f}%"
        )
        print(f"   Tests: {testing_quality_results['total_tests']}")
        print(f"   Success: {testing_quality_results['success_rate']:.1%}")
        print()

        # Determine overall success
        if success_rate >= 0.9:
            status = "🎉 EXCELLENT SUCCESS"
        elif success_rate >= 0.8:
            status = "✅ GOOD SUCCESS"
        elif success_rate >= 0.7:
            status = "⚠️ MODERATE SUCCESS"
        else:
            status = "❌ NEEDS IMPROVEMENT"

        print(f"🏆 OVERALL STATUS: {status}")

        return result

    async def _log_orchestration_result(self, result: OrchestrationResult):
        """Log orchestration result."""
        with open(self.orchestration_log, "r") as f:
            log_data = json.load(f)

        log_data["orchestration_history"].append(
            {
                "overall_start_quality": result.overall_start_quality,
                "overall_target_quality": result.overall_target_quality,
                "overall_achieved_quality": result.overall_achieved_quality,
                "quality_improvement": result.overall_achieved_quality
                - result.overall_start_quality,
                "code_refactoring_results": {
                    "starting_compliance": result.code_refactoring_results[
                        "starting_compliance"
                    ],
                    "achieved_compliance": result.code_refactoring_results[
                        "achieved_compliance"
                    ],
                    "improvements": result.code_refactoring_results[
                        "total_improvements"
                    ],
                    "success_rate": result.code_refactoring_results["success_rate"],
                },
                "architecture_improvement_results": {
                    "starting_quality": result.architecture_improvement_results[
                        "starting_quality"
                    ],
                    "achieved_quality": result.architecture_improvement_results[
                        "achieved_quality"
                    ],
                    "improvements": result.architecture_improvement_results[
                        "total_improvements"
                    ],
                    "success_rate": result.architecture_improvement_results[
                        "success_rate"
                    ],
                },
                "testing_quality_results": {
                    "starting_coverage": result.testing_quality_results[
                        "starting_coverage"
                    ],
                    "achieved_coverage": result.testing_quality_results[
                        "achieved_coverage"
                    ],
                    "tests_created": result.testing_quality_results["total_tests"],
                    "success_rate": result.testing_quality_results["success_rate"],
                },
                "total_improvements": result.total_improvements,
                "success_rate": result.success_rate,
                "orchestration_time": result.orchestration_time,
                "completed_at": result.completed_at.isoformat(),
            }
        )

        log_data["total_orchestrations"] += 1

        # Update average quality improvement
        total_improvement = sum(
            entry["quality_improvement"] for entry in log_data["orchestration_history"]
        )
        log_data["average_quality_improvement"] = total_improvement / len(
            log_data["orchestration_history"]
        )

        with open(self.orchestration_log, "w") as f:
            json.dump(log_data, f, indent=2)

    def get_orchestration_summary(self) -> Dict[str, Any]:
        """Get summary of all orchestrations."""
        with open(self.orchestration_log, "r") as f:
            log_data = json.load(f)

        return {
            "total_orchestrations": log_data["total_orchestrations"],
            "average_quality_improvement": log_data["average_quality_improvement"],
            "recent_orchestrations": log_data["orchestration_history"][
                -5:
            ],  # Last 5 orchestrations
            "agent_performance": {
                "code_refactoring": "Clean Code Specialist",
                "architecture_improvement": "Architecture Specialist",
                "testing_quality": "Quality Assurance Specialist",
            },
        }


# CLI Interface
async def master_somalier_orchestrator_cli():
    """Command line interface for Master Somalier Orchestrator."""
    orchestrator = MasterSomalierOrchestrator(Path("."))

    print("🎯 Master Somalier Orchestrator - System Improvement Coordination")
    print("=" * 70)
    print("Coordinating three specialized agents to improve system quality")
    print(f"Target: 57.5% → 85%+ overall system quality")
    print()

    # Run orchestration
    result = await orchestrator.coordinate_system_improvement()

    print(f"\n📄 Detailed results saved to .mission_data/orchestration_log.json")
    print(f"🎯 Master Somalier Orchestrator completed successfully!")


if __name__ == "__main__":
    asyncio.run(master_somalier_orchestrator_cli())
