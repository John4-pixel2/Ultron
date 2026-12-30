"""
SWARM Coordinator - Zentrale Koordination für Multi-Agent-Systeme

Integriert AI University, SWARMS und MOE für maximale Synergie.
"""

import asyncio
import json
import logging
import sys
import uuid
from datetime import datetime
from enum import Enum
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

# Add project root to path
PROJECT_ROOT = Path(__file__).parent.parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

# Import AI University components

from src.ai.swarm.swarm_worker import execute_swarm_task, inspect_repository

logger = logging.getLogger(__name__)


class SwarmType(Enum):
    """Types of specialized SWARMS."""

    LEARNING = "learning"
    TECHNICAL = "technical"
    UX = "ux"
    VALIDATION = "validation"
    INTEGRATION = "integration"
    INNOVATION = "innovation"


class ExpertType(Enum):
    """Types of MOE experts."""

    LEARNING = "learning"
    TECHNICAL = "technical"
    UX = "ux"
    ANALYTICS = "analytics"
    COMMUNICATION = "communication"
    INNOVATION = "innovation"


class SwarmCoordinator:
    """
    Central coordinator for AI University + SWARMS + MOE integration.

    This coordinator manages the interaction between:
    - AI University Learning Pipeline
    - Multi-Agent SWARMS
    - Mixture of Experts (MOE)
    """

    def __init__(self, project_root: Path):
        self.project_root = project_root
        self.coordinator_id = f"swarm_coordinator_{uuid.uuid4().hex[:8]}"

        # Initialize AI University components
        self._init_components()

        # Initialize SWARM components
        self.active_swarms = {}
        self.swarm_tasks = {}
        self.swarm_results = {}

        # Initialize MOE components
        self.expert_router = ExpertRouter()
        self.active_experts = {}
        self.expert_assignments = {}

        # Integration state
        self.integration_history = []
        self.performance_metrics = {
            "tasks_completed": 0,
            "success_rate": 0.0,
            "average_completion_time": 0.0,
            "swarm_efficiency": {},
            "expert_effectiveness": {},
        }

        logger.info(f"🐝 Swarm Coordinator initialized: {self.coordinator_id}")

    def _init_components(self):
        """Initialize optional components with fault tolerance."""
        self.learning_pipeline = None
        try:
            from src.ai.agents.auto_healing_agent import AutoHealingAgent
            from src.ai.knowledge.harvester import HarvesterAgent

            self.knowledge_harvester = HarvesterAgent(self.project_root)
            self.auto_healing = AutoHealingAgent(self.project_root)
            logger.info("✅ Core AI components loaded successfully")
        except ImportError as e:
            logger.warning(f"⚠️ Could not load some AI components: {e}")
            logger.info("ℹ️ System running in degraded mode (Orchestration only)")
            self.knowledge_harvester = None
            self.auto_healing = None

    async def solve_complex_problem(
        self, problem: str, context: Dict[str, Any] = None
    ) -> Dict[str, Any]:
        """
        Solve complex problems using full AI University + SWARMS + MOE integration.

        Args:
            problem: The problem to solve
            context: Additional context information

        Returns:
            Complete solution with all system contributions
        """
        start_time = datetime.now()
        task_id = f"task_{uuid.uuid4().hex[:8]}"

        logger.info(f"🐝 Solving complex problem: {problem}")

        try:
            # Phase 1: AI University - real repository evidence
            learning_result = await self._learning_phase(problem, context)

            # Phase 2: SWARM Coordination - Task Distribution
            swarm_plan = await self._swarm_coordination_phase(learning_result, problem)

            # Phase 3: MOE Assignment - Expert Selection
            expert_assignments = await self._moe_assignment_phase(swarm_plan, problem)

            # Phase 4: Collective Execution
            execution_results = await self._collective_execution_phase(
                learning_result, swarm_plan, expert_assignments, problem, context
            )

            # Phase 5: Integration & Learning
            final_solution = await self._integration_phase(
                execution_results, learning_result, problem
            )

            overall_success = bool(execution_results.get("overall_success"))
            errors = {
                swarm: result.get("error", "worker failed")
                for swarm, result in execution_results.get("execution_results", {}).items()
                if not result.get("success")
            }

            # Calculate metrics
            completion_time = (datetime.now() - start_time).total_seconds()

            # Update performance metrics
            self._update_performance_metrics(task_id, overall_success, completion_time)

            # Store in integration history
            self.integration_history.append(
                {
                    "task_id": task_id,
                    "problem": problem,
                    "solution": final_solution,
                    "completion_time": completion_time,
                    "timestamp": datetime.now().isoformat(),
                    "success": overall_success,
                }
            )

            if overall_success:
                logger.info(f"🐝 Complex problem solved successfully: {problem}")
            else:
                logger.warning(f"⚠️ Swarm workers failed for problem: {problem}")

            return {
                "task_id": task_id,
                "problem": problem,
                "solution": final_solution,
                "phases": {
                    "learning": learning_result,
                    "swarm": swarm_plan,
                    "expert": expert_assignments,
                    "execution": execution_results,
                },
                "metrics": {"completion_time": completion_time, "success": overall_success},
                "errors": errors,
                "success": overall_success,
            }

        except Exception as e:
            logger.error(f"❌ Failed to solve complex problem: {e}")

            # Update failure metrics
            completion_time = (datetime.now() - start_time).total_seconds()
            self._update_performance_metrics(task_id, False, completion_time)

            return {
                "task_id": task_id,
                "problem": problem,
                "error": str(e),
                "completion_time": completion_time,
                "success": False,
            }

    async def _learning_phase(
        self, problem: str, context: Optional[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """Phase 1: collect real repository evidence instead of simulated learning."""
        logger.info("🎓 Phase 1: Repository Evidence")
        context = context or {}
        inspection = inspect_repository(
            problem,
            repo_path=context.get("repo_path") or context.get("project_root") or str(self.project_root),
            files=context.get("files"),
            max_files=4,
        )
        files = [entry["path"] for entry in inspection.get("files", [])]
        return {
            "success": bool(inspection.get("ok")),
            "mode": "repo_evidence",
            "repo": inspection.get("repo", ""),
            "evidence_files": files,
            "insights": [f"Read repository file: {path}" for path in files],
            "validated_skills": [],
            "success_rate": 1.0 if inspection.get("ok") else 0.0,
            "error": inspection.get("error"),
        }

    async def _swarm_coordination_phase(
        self, learning_result: Dict[str, Any], problem: str
    ) -> Dict[str, Any]:
        """Phase 2: SWARM Task Coordination"""
        logger.info("🐝 Phase 2: SWARM Coordination")

        # Analyze problem complexity
        complexity = self._analyze_problem_complexity(problem, learning_result)

        # Create swarm tasks based on learning results
        swarm_tasks = self._create_swarm_tasks(learning_result, complexity)

        # Distribute tasks to appropriate swarms
        distributed_tasks = {}
        for task_type, task_details in swarm_tasks.items():
            swarm_type = self._map_task_to_swarm(task_type)
            swarm_key = swarm_type.value if hasattr(swarm_type, "value") else str(swarm_type)
            distributed_tasks[swarm_key] = task_details

            # Initialize swarm if not active
            if swarm_type not in self.active_swarms:
                self.active_swarms[swarm_type] = self._create_swarm(swarm_type)

        return {
            "complexity": complexity,
            "swarm_tasks": distributed_tasks,
            "active_swarms": [
                swarm.value if hasattr(swarm, "value") else str(swarm)
                for swarm in self.active_swarms
            ],
            "coordination_strategy": "parallel_execution",
        }

    async def _moe_assignment_phase(
        self, swarm_plan: Dict[str, Any], problem: str
    ) -> Dict[str, Any]:
        """Phase 3: MOE Expert Assignment"""
        logger.info("🧠 Phase 3: MOE Expert Assignment")

        expert_assignments = {}

        # Assign experts to each swarm task
        for swarm_type, tasks in swarm_plan["swarm_tasks"].items():
            swarm_key = swarm_type.value if hasattr(swarm_type, "value") else str(swarm_type)
            # Determine required expertise
            required_expertise = self._analyze_required_expertise(tasks)

            # Select best experts
            selected_experts = self.expert_router.select_experts(
                required_expertise, problem_context=problem
            )

            expert_assignments[swarm_key] = {
                "tasks": tasks,
                "assigned_experts": selected_experts,
                "expertise_coverage": [
                    expertise.value if hasattr(expertise, "value") else str(expertise)
                    for expertise in required_expertise
                ],
            }

        return {
            "expert_assignments": expert_assignments,
            "total_experts": sum(
                len(experts["assigned_experts"])
                for experts in expert_assignments.values()
            ),
            "expertise_coverage": self._calculate_expertise_coverage(
                expert_assignments
            ),
            "success": True,
        }

    async def _collective_execution_phase(
        self,
        learning_result: Dict[str, Any],
        swarm_plan: Dict[str, Any],
        expert_assignments: Dict[str, Any],
        problem: str = "",
        context: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """Phase 4: Collective Execution"""
        logger.info("🚀 Phase 4: Collective Execution")

        execution_results = {}
        assignments = expert_assignments.get("expert_assignments", expert_assignments)

        # Execute all swarm tasks in parallel
        tasks = []
        for swarm_type, assignment in assignments.items():
            task = self._execute_swarm_with_experts(
                swarm_type, assignment, problem, context
            )
            tasks.append(task)

        # Wait for all tasks to complete
        swarm_results = await asyncio.gather(*tasks, return_exceptions=True)

        # Process results
        for i, (swarm_type, assignment) in enumerate(assignments.items()):
            swarm_key = swarm_type.value if hasattr(swarm_type, "value") else str(swarm_type)
            result = swarm_results[i]
            if isinstance(result, Exception):
                logger.error(f"❌ Swarm {swarm_key} failed: {result}")
                execution_results[swarm_key] = {
                    "success": False,
                    "error": str(result),
                    "swarm_type": swarm_key,
                }
            else:
                execution_results[swarm_key] = result

        return {
            "execution_results": execution_results,
            "successful_swarms": [
                swarm
                for swarm, result in execution_results.items()
                if result.get("success", False)
            ],
            "failed_swarms": [
                swarm
                for swarm, result in execution_results.items()
                if not result.get("success", False)
            ],
            "overall_success": len(execution_results) > 0
            and all(
                result.get("success", False) for result in execution_results.values()
            ),
        }

    async def _integration_phase(
        self,
        execution_results: Dict[str, Any],
        learning_result: Dict[str, Any],
        problem: str,
    ) -> Dict[str, Any]:
        """Phase 5: Integration & Learning"""
        logger.info("🔗 Phase 5: Integration & Learning")

        results = execution_results.get("execution_results", execution_results)

        # Integrate all swarm results
        integrated_solution = self._integrate_swarm_results(results)

        # Validate solution quality
        quality_score = self._validate_solution_quality(integrated_solution, problem)

        # Extract learning insights from real worker results
        learning_insights = self._extract_learning_insights(results)

        # Update expert effectiveness
        self._update_expert_effectiveness(results)

        recommendations = self._generate_recommendations(integrated_solution, problem)
        failed = [
            f"{swarm}: {result.get('error', 'failed')}"
            for swarm, result in results.items()
            if not result.get("success", False)
        ]
        integrated_solution["recommendations"] = recommendations

        return {
            "integrated_solution": integrated_solution,
            "quality_score": quality_score,
            "learning_insights": learning_insights,
            "recommendations": recommendations + [f"Failed worker {item}" for item in failed],
        }

    def _get_relevant_sources(self, problem: str) -> List[str]:
        """Get relevant external sources based on problem type."""
        sources = []

        # Problem type analysis
        problem_lower = problem.lower()

        if "tts" in problem_lower or "speech" in problem_lower:
            sources.extend(
                [
                    "https://stackoverflow.com/questions/tagged/javascript+speech-synthesis",
                    "https://developer.mozilla.org/en-US/docs/Web/API/Web_Speech_API",
                    "https://git1file.com/mdn/web-speech-api",
                ]
            )

        if "dashboard" in problem_lower or "ui" in problem_lower:
            sources.extend(
                [
                    "https://stackoverflow.com/questions/tagged/streamlit",
                    "https://stackoverflow.com/questions/tagged/react",
                    "https://reddit.com/r/webdev",
                ]
            )

        if "error" in problem_lower or "bug" in problem_lower:
            sources.extend(
                [
                    "https://stackoverflow.com/questions/tagged/error-handling",
                    "https://stackoverflow.com/questions/tagged/debugging",
                    "https://docs.python.org/3/library/exceptions.html",
                ]
            )

        # Add general sources if no specific ones found
        if not sources:
            sources = [
                "https://stackoverflow.com/questions/tagged/python",
                "https://stackoverflow.com/questions/tagged/javascript",
                "https://github.com/trending",
            ]

        return sources

    def _analyze_problem_complexity(
        self, problem: str, learning_result: Dict[str, Any]
    ) -> str:
        """Analyze problem complexity."""
        # Simple complexity analysis
        complexity_indicators = {
            "low": ["simple", "basic", "easy", "quick"],
            "medium": ["complex", "multiple", "integration", "system"],
            "high": ["advanced", "architecture", "scalable", "optimization"],
        }

        problem_lower = problem.lower()

        for complexity, indicators in complexity_indicators.items():
            if any(indicator in problem_lower for indicator in indicators):
                return complexity

        # Default to medium
        return "medium"

    def _create_swarm_tasks(
        self, learning_result: Dict[str, Any], complexity: str
    ) -> Dict[str, Any]:
        """Create swarm tasks based on learning results."""
        tasks = {}

        # Learning tasks
        tasks["knowledge_acquisition"] = {
            "description": "Acquire additional knowledge",
            "priority": "high",
            "estimated_effort": "medium",
            "dependencies": [],
        }

        # Technical tasks
        tasks["implementation"] = {
            "description": "Implement solution",
            "priority": "high",
            "estimated_effort": "high" if complexity == "high" else "medium",
            "dependencies": ["knowledge_acquisition"],
        }

        # Validation tasks
        tasks["validation"] = {
            "description": "Validate solution quality",
            "priority": "medium",
            "estimated_effort": "low",
            "dependencies": ["implementation"],
        }

        # Integration tasks
        tasks["integration"] = {
            "description": "Integrate with existing system",
            "priority": "medium",
            "estimated_effort": "medium",
            "dependencies": ["validation"],
        }

        return tasks

    def _map_task_to_swarm(self, task_type: str) -> SwarmType:
        """Map task type to appropriate swarm."""
        mapping = {
            "knowledge_acquisition": SwarmType.LEARNING,
            "implementation": SwarmType.TECHNICAL,
            "validation": SwarmType.VALIDATION,
            "integration": SwarmType.INTEGRATION,
            "ux_improvement": SwarmType.UX,
            "innovation": SwarmType.INNOVATION,
        }

        return mapping.get(task_type, SwarmType.TECHNICAL)

    def _create_swarm(self, swarm_type: SwarmType) -> Dict[str, Any]:
        """Create a new swarm of specified type."""
        swarm = {
            "swarm_id": f"{swarm_type.value}_{uuid.uuid4().hex[:8]}",
            "swarm_type": swarm_type,
            "agents": [],
            "status": "active",
            "created_at": datetime.now().isoformat(),
        }

        return swarm

    def _analyze_required_expertise(self, tasks: Dict[str, Any]) -> List[ExpertType]:
        """Analyze required expertise for tasks."""
        required_expertise = []

        task_description = tasks.get("description", "").lower()

        if "knowledge" in task_description or "learning" in task_description:
            required_expertise.append(ExpertType.LEARNING)

        if "implement" in task_description or "technical" in task_description:
            required_expertise.append(ExpertType.TECHNICAL)

        if "validate" in task_description or "quality" in task_description:
            required_expertise.append(ExpertType.ANALYTICS)

        if "integrate" in task_description or "system" in task_description:
            required_expertise.append(ExpertType.TECHNICAL)

        if "user" in task_description or "experience" in task_description:
            required_expertise.append(ExpertType.UX)

        # Default to technical if no specific expertise found
        if not required_expertise:
            required_expertise.append(ExpertType.TECHNICAL)

        return required_expertise

    async def _execute_swarm_with_experts(
        self,
        swarm_type: SwarmType,
        assignment: Dict[str, Any],
        problem: str = "",
        context: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """Execute swarm task with real tool-backed workers."""
        swarm_key = swarm_type.value if hasattr(swarm_type, "value") else str(swarm_type)
        logger.info(f"🐝 Executing {swarm_key} swarm with experts")

        try:
            tasks = assignment["tasks"]
            experts = assignment["assigned_experts"]
            result = await execute_swarm_task(
                swarm_key, tasks, problem, context or {}
            )
            result["swarm_type"] = swarm_key
            result["experts_used"] = experts
            return result
        except Exception as e:
            logger.error(f"❌ Swarm execution failed: {e}")
            return {"success": False, "swarm_type": swarm_key, "error": str(e)}

    def _integrate_swarm_results(
        self, execution_results: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Integrate real worker results without inventing missing outcomes."""
        components = []
        summaries = []
        evidence = []
        for swarm_type, result in execution_results.items():
            if not result.get("success", False):
                continue
            quality = float(result.get("quality_score", result.get("confidence", 0.0)) or 0.0)
            components.append(
                {
                    "swarm": swarm_type,
                    "result": result,
                    "quality": max(0.0, min(1.0, quality)),
                }
            )
            if result.get("summary"):
                summaries.append(f"{swarm_type}: {result['summary']}")
            evidence.extend(result.get("evidence") or [])

        total = len(execution_results)
        successful = len(components)
        overall_quality = (
            sum(comp["quality"] for comp in components) / successful
            if successful
            else 0.0
        )
        summary = " | ".join(summaries) if summaries else "No swarm worker produced a successful result"
        return {
            "summary": summary,
            "components": components,
            "evidence": evidence,
            "quality_metrics": {
                "successful_components": successful,
                "total_components": total,
                "confidence_average": round(overall_quality, 3),
            },
            "overall_quality": round(overall_quality, 3),
            "recommendations": [],
        }

    def _validate_solution_quality(
        self, solution: Dict[str, Any], problem: str
    ) -> float:
        """Validate quality from worker confidence and successful coverage."""
        if not solution.get("components"):
            return 0.0
        metrics = solution.get("quality_metrics", {})
        total = int(metrics.get("total_components", 0) or 0)
        successful = int(metrics.get("successful_components", len(solution["components"])) or 0)
        coverage = successful / total if total else 0.0
        quality = float(solution.get("overall_quality", 0.0) or 0.0)
        return round(max(0.0, min(quality * coverage, 1.0)), 3)

    def _extract_learning_insights(
        self, execution_results: Dict[str, Any]
    ) -> List[Dict[str, Any]]:
        """Extract learning insights from real worker results."""
        insights = []

        for swarm_type, result in execution_results.items():
            if result.get("success", False):
                insights.append(
                    {
                        "source": f"{swarm_type}_swarm",
                        "pattern": "worker_execution",
                        "what_worked": [result.get("summary", "worker completed")],
                        "key_factors": list(result.get("evidence") or []),
                        "provider": result.get("provider", ""),
                        "confidence": float(result.get("confidence", 0.0) or 0.0),
                    }
                )
            else:
                insights.append(
                    {
                        "source": f"{swarm_type}_swarm",
                        "pattern": "worker_failure",
                        "error": result.get("error", "unknown error"),
                        "confidence": 0.0,
                    }
                )

        return insights

    def _update_expert_effectiveness(self, execution_results: Dict[str, Any]):
        """Update expert effectiveness metrics."""
        for swarm_type, result in execution_results.items():
            if result.get("success", False):
                experts = result.get("experts_used", [])
                for expert in experts:
                    if expert not in self.performance_metrics["expert_effectiveness"]:
                        self.performance_metrics["expert_effectiveness"][expert] = {
                            "successes": 0,
                            "failures": 0,
                            "effectiveness": 0.0,
                        }

                    self.performance_metrics["expert_effectiveness"][expert][
                        "successes"
                    ] += 1
            else:
                experts = result.get("experts_used", [])
                for expert in experts:
                    if expert not in self.performance_metrics["expert_effectiveness"]:
                        self.performance_metrics["expert_effectiveness"][expert] = {
                            "successes": 0,
                            "failures": 0,
                            "effectiveness": 0.0,
                        }

                    self.performance_metrics["expert_effectiveness"][expert][
                        "failures"
                    ] += 1

        # Calculate effectiveness
        for expert, metrics in self.performance_metrics["expert_effectiveness"].items():
            total = metrics["successes"] + metrics["failures"]
            if total > 0:
                metrics["effectiveness"] = metrics["successes"] / total

    def _generate_recommendations(
        self, solution: Dict[str, Any], problem: str
    ) -> List[str]:
        """Generate recommendations from actual worker findings."""
        recommendations: List[str] = []

        for component in solution.get("components", []):
            result = component.get("result", {})
            for risk in result.get("risks") or []:
                recommendations.append(f"Risk: {risk}")
            for change in result.get("recommended_changes") or []:
                if isinstance(change, dict):
                    path = change.get("path") or "unknown path"
                    text = change.get("change") or ""
                    recommendations.append(f"Change {path}: {text}".strip())
                elif str(change).strip():
                    recommendations.append(str(change).strip())
            for step in result.get("verification_steps") or []:
                recommendations.append(f"Verify: {step}")

        if not recommendations and solution.get("components"):
            recommendations.append("All workers completed without reported risks or changes")
        return recommendations[:20]

    def _calculate_expertise_coverage(
        self, expert_assignments: Dict[str, Any]
    ) -> float:
        """Calculate expertise coverage ratio."""
        total_required = sum(
            len(assignment["expertise_coverage"])
            for assignment in expert_assignments.values()
        )
        total_assigned = sum(
            len(assignment["assigned_experts"])
            for assignment in expert_assignments.values()
        )

        if total_required == 0:
            return 1.0

        return min(total_assigned / total_required, 1.0)

    def _update_performance_metrics(
        self, task_id: str, success: bool, completion_time: float
    ):
        """Update performance metrics."""
        self.performance_metrics["tasks_completed"] += 1

        # Update success rate
        if "successes" not in self.performance_metrics:
            self.performance_metrics["successes"] = 0
        if "failures" not in self.performance_metrics:
            self.performance_metrics["failures"] = 0

        if success:
            self.performance_metrics["successes"] += 1
        else:
            self.performance_metrics["failures"] += 1

        total_tasks = (
            self.performance_metrics["successes"] + self.performance_metrics["failures"]
        )
        self.performance_metrics["success_rate"] = (
            self.performance_metrics["successes"] / total_tasks
        )

        # Update average completion time
        current_avg = self.performance_metrics["average_completion_time"]
        n = self.performance_metrics["tasks_completed"]
        self.performance_metrics["average_completion_time"] = (
            current_avg * (n - 1) + completion_time
        ) / n

    def get_performance_summary(self) -> Dict[str, Any]:
        """Get performance summary."""
        return {
            "coordinator_id": self.coordinator_id,
            "performance_metrics": self.performance_metrics,
            "active_swarms": list(self.active_swarms.keys()),
            "integration_history_size": len(self.integration_history),
            "last_updated": datetime.now().isoformat(),
        }


class ExpertRouter:
    """MOE Expert Router for intelligent expert selection."""

    def __init__(self):
        self.experts = {
            ExpertType.LEARNING: ["learning_expert_1", "learning_expert_2"],
            ExpertType.TECHNICAL: [
                "technical_expert_1",
                "technical_expert_2",
                "technical_expert_3",
            ],
            ExpertType.UX: ["ux_expert_1", "ux_expert_2"],
            ExpertType.ANALYTICS: ["analytics_expert_1"],
            ExpertType.COMMUNICATION: ["communication_expert_1"],
            ExpertType.INNOVATION: ["innovation_expert_1"],
        }

    def select_experts(
        self, required_expertise: List[ExpertType], problem_context: str = ""
    ) -> List[str]:
        """Select best experts for required expertise."""
        selected_experts = []

        for expertise_type in required_expertise:
            if expertise_type in self.experts:
                # Select best expert for this type (simplified - just take first)
                available_experts = self.experts[expertise_type]
                if available_experts:
                    selected_experts.append(available_experts[0])

        return selected_experts

    def assign_expert_team(self, swarm_plan: Dict[str, Any]) -> Dict[str, List[str]]:
        """Assign expert team to swarm plan."""
        team_assignments = {}

        for swarm_type, tasks in swarm_plan.items():
            # Simplified expert assignment
            if "learning" in swarm_type:
                team_assignments[swarm_type] = self.experts[ExpertType.LEARNING][:1]
            elif "technical" in swarm_type:
                team_assignments[swarm_type] = self.experts[ExpertType.TECHNICAL][:1]
            elif "validation" in swarm_type:
                team_assignments[swarm_type] = self.experts[ExpertType.ANALYTICS][:1]
            else:
                team_assignments[swarm_type] = self.experts[ExpertType.TECHNICAL][:1]

        return team_assignments


# Global coordinator instance
swarm_coordinator = SwarmCoordinator(PROJECT_ROOT)


# Convenience functions
async def solve_with_full_system(
    problem: str, context: Dict[str, Any] = None
) -> Dict[str, Any]:
    """Solve problem using full AI University + SWARMS + MOE system."""
    return await swarm_coordinator.solve_complex_problem(problem, context)


def get_system_performance() -> Dict[str, Any]:
    """Get system performance summary."""
    return swarm_coordinator.get_performance_summary()


if __name__ == "__main__":
    import asyncio

    async def test_integration():
        """Test the full integration."""
        problem = "fix TTS audio playback in Streamlit dashboard"

        result = await solve_with_full_system(problem)

        print("🐝 Full System Integration Test:")
        print(f"Problem: {result['problem']}")
        print(
            f"Success: {result['solution']['integrated_solution']['overall_quality']:.2f}"
        )
        print(f"Completion Time: {result['metrics']['completion_time']:.2f}s")

        # Show performance summary
        performance = get_system_performance()
        print(f"\n📊 Performance Summary:")
        print(
            f"Tasks Completed: {performance['performance_metrics']['tasks_completed']}"
        )
        print(f"Success Rate: {performance['performance_metrics']['success_rate']:.2%}")

    asyncio.run(test_integration())
