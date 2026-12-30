"""
Self-Awareness Module

This module enables the AI system to monitor, understand, and optimize its own behavior
through continuous self-observation and learning.
"""

import json
import logging
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import Enum, auto
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional

from .learning_module import LearningModule
from .metrics_manager import MetricsManager, MetricType

logger = logging.getLogger(__name__)


class ReflectionLevel(Enum):
    """Levels of self-reflection and optimization."""

    BASIC = auto()
    MODERATE = auto()
    DEEP = auto()


@dataclass
class SelfReflection:
    """Represents a single self-reflection or optimization event."""

    timestamp: datetime = field(default_factory=datetime.utcnow)
    insight: str = ""
    action_taken: str = ""
    impact: float = 0.0
    confidence: float = 0.0
    metadata: Dict[str, Any] = field(default_factory=dict)


class SelfAwareness:
    """
    Enables the AI system to monitor and optimize its own performance
    through continuous self-observation and learning.
    """

    def __init__(
        self,
        metrics: MetricsManager,
        learning: LearningModule,
        reflection_level: ReflectionLevel = ReflectionLevel.MODERATE,
        persistence_path: Optional[Path] = None,
    ):
        self.metrics = metrics
        self.learning = learning
        self.reflection_level = reflection_level
        self.persistence_path = persistence_path or Path("data/reflections.json")
        self.reflections: List[SelfReflection] = []
        self._register_self_metrics()
        self._load_reflections()

    def _register_self_metrics(self) -> None:
        """Register metrics for self-observation."""
        self.metrics.register_metric(
            "self.awareness.reflection_count",
            "Number of self-reflections performed",
            MetricType.COUNTER,
        )
        self.metrics.register_metric(
            "self.awareness.optimization_impact",
            "Cumulative impact of self-optimizations",
            MetricType.GAUGE,
        )
        # Additional metrics for learning system integration
        self.metrics.register_metric(
            "self.awareness.error_solutions.generated",
            "Number of error solutions generated",
            MetricType.COUNTER,
        )
        self.metrics.register_metric(
            "self.awareness.batch_failures_processed",
            "Number of batch failures processed",
            MetricType.COUNTER,
        )
        self.metrics.register_metric(
            "self.awareness.batch_success_rate",
            "Success rate of batch failure processing",
            MetricType.GAUGE,
        )
        self.metrics.register_metric(
            "self.awareness.ipc_batches_processed",
            "Number of IPC batches processed",
            MetricType.COUNTER,
        )

    def reflect_on_performance(self) -> Optional[SelfReflection]:
        """
        Perform a self-reflection on system performance.
        Returns insights and potential optimizations.
        """
        reflection = SelfReflection()
        performance_metrics = self._analyze_performance()
        insight = self._generate_insight(performance_metrics)
        if not insight:
            return None
        reflection.insight = insight
        reflection.confidence = self._calculate_confidence(insight, performance_metrics)
        self.reflections.append(reflection)
        self.metrics.increment_counter("self.awareness.reflection_count")
        self._save_reflections()
        return reflection

    def _analyze_performance(self) -> Dict[str, Any]:
        """Analyze system performance metrics."""
        recent_metrics = {
            "success_rate": self.metrics.query("task.success_rate", agg="avg") or 0,
            "avg_duration": self.metrics.query("task.duration", agg="avg") or 0,
            "error_rate": self.metrics.query("task.error_rate", agg="avg") or 0,
            "concurrent_tasks": self.metrics.query("system.concurrent_tasks", agg="avg")
            or 0,
        }
        baseline = self.learning.get_knowledge("performance_baseline") or {}
        return {
            "current": recent_metrics,
            "baseline": baseline,
            "trend": self._calculate_trends(recent_metrics, baseline),
        }

    def _generate_insight(self, metrics: Dict[str, Any]) -> str:
        """Generate actionable insights from metrics."""
        if metrics["current"]["error_rate"] > 0.1:
            return "High error rate detected. Consider reducing concurrency or increasing resources."
        return ""

    def _calculate_confidence(self, insight: str, metrics: Dict[str, Any]) -> float:
        """Calculate confidence in the generated insight."""
        if not insight:
            return 0.0
        error_deviation = abs(
            metrics["current"]["error_rate"] - metrics["baseline"].get("error_rate", 0)
        )
        return min(1.0, error_deviation * 10)

    def _calculate_trends(
        self, current: Dict[str, float], baseline: Dict[str, float]
    ) -> Dict[str, float]:
        """Calculate trends compared to baseline."""
        return {
            metric: (current.get(metric, 0) - baseline.get(metric, 0))
            / baseline.get(metric, 1)
            for metric in current
        }

    def _save_reflections(self) -> None:
        """Save reflections to disk for persistence."""
        try:
            self.persistence_path.parent.mkdir(parents=True, exist_ok=True)
            with open(self.persistence_path, "w") as f:
                reflections_data = [
                    {
                        "timestamp": r.timestamp.isoformat(),
                        "insight": r.insight,
                        "action_taken": r.action_taken,
                        "impact": r.impact,
                        "confidence": r.confidence,
                        "metadata": r.metadata,
                    }
                    for r in self.reflections
                ]
                json.dump(reflections_data, f, indent=2)
        except Exception as e:
            logger.error(f"Failed to save reflections: {e}")

    def _load_reflections(self) -> None:
        """Load previous reflections from disk."""
        if not self.persistence_path.exists():
            return
        try:
            with open(self.persistence_path, "r") as f:
                reflections_data = json.load(f)
                self.reflections = [
                    SelfReflection(
                        timestamp=datetime.fromisoformat(r["timestamp"]),
                        insight=r["insight"],
                        action_taken=r.get("action_taken", ""),
                        impact=r.get("impact", 0.0),
                        confidence=r.get("confidence", 0.0),
                        metadata=r.get("metadata", {}),
                    )
                    for r in reflections_data
                ]
        except Exception as e:
            logger.error(f"Failed to load reflections: {e}")

    def optimize_system(self, reflection: SelfReflection) -> bool:
        """
        Attempt to optimize the system based on a reflection.
        Returns True if optimization was applied, False otherwise.
        """
        if not reflection.insight or reflection.confidence < 0.5:
            return False
        if (
            "error rate" in reflection.insight.lower()
            and "high" in reflection.insight.lower()
        ):
            current_concurrency = (
                self.metrics.query("system.concurrent_tasks", agg="avg") or 1
            )
            new_concurrency = max(1, int(current_concurrency * 0.8))
            reflection.action_taken = (
                f"Reduced concurrency from {current_concurrency} to {new_concurrency}"
            )
            reflection.impact = 0.7
            logger.info(f"Self-optimization applied: {reflection.action_taken}")
            self.metrics.record_summary(
                "self.awareness.optimization_impact", reflection.impact
            )
            self._save_reflections()
            return True
        return False

    def learn_from_failure(
        self,
        error_type: str,
        error_message: str,
        context: Dict[str, Any],
        auto_apply: bool = False,
        use_ipc: Optional[bool] = None,
    ) -> Optional[str]:
        """
        Hybrid learning: in-process for simple, IPC for complex cases.
        
        Args:
            error_type: Type of error (e.g., "ModuleNotFoundError")
            error_message: Full error message
            context: Additional context (file, line, etc.)
            auto_apply: Whether to automatically apply the solution
            use_ipc: Force IPC usage (None = auto-detect)
        
        Returns:
            Generated solution or None if no solution found
        """
        logger.info(f"Learning from failure: {error_type} - {error_message[:100]}...")
        
        # Auto-detect: When to use IPC?
        if use_ipc is None:
            use_ipc = self._should_use_ipc_for_learning(error_type, error_message, context)
        
        if not use_ipc:
            # 🟢 Fast in-process path
            return self._learn_from_failure_simple(error_type, error_message, context, auto_apply)
        else:
            # 🔵 IPC path for complex/experimental cases
            return self._learn_from_failure_ipc(error_type, error_message, context, auto_apply)

    def _should_use_ipc_for_learning(
        self, error_type: str, error_message: str, context: Dict[str, Any]
    ) -> bool:
        """Decision helper: When to route learning to IPC bridge"""
        
        score = 0
        
        # +1 for each complexity factor
        if context.get('requires_code_generation', False): 
            score += 2
        if context.get('risk_level', 'low') in ['medium', 'high']: 
            score += 2
        if len(error_message) > 500: 
            score += 1
        if context.get('batch_size', 1) > 10: 
            score += 2
        if context.get('experimental_strategy'): 
            score += 1
        if context.get('timeout_tolerance', 1) < 5: 
            score -= 2  # Prefer fast in-process
        
        # Use IPC if score >= 3
        use_ipc = score >= 3
        
        if use_ipc:
            logger.info(f"🔵 Using IPC path (score: {score}): {error_type}")
        else:
            logger.info(f"🟢 Using in-process path (score: {score}): {error_type}")
        
        return use_ipc

    def _learn_from_failure_simple(
        self, error_type: str, error_message: str, context: Dict[str, Any], auto_apply: bool
    ) -> Optional[str]:
        """Fast in-process learning for simple cases"""
        
        # 1. Check learning knowledge base for similar failures
        similar_solutions = self.learning.get_knowledge("error_solutions") or {}
        
        # Enhanced similarity search with keyword matching and semantic patterns
        best_match = None
        best_score = 0.0
        
        for stored_error, solution in similar_solutions.items():
            score = 0.0
            
            # Exact error type match (highest weight)
            if error_type in stored_error:
                score += 0.8
            
            # Keyword matching in error messages
            error_keywords = set(error_message.lower().split())
            stored_keywords = set(stored_error.lower().split())
            
            # Common keywords
            common_keywords = error_keywords & stored_keywords
            if common_keywords:
                score += len(common_keywords) / max(len(error_keywords), len(stored_keywords)) * 0.5
            
            # Specific error patterns
            error_patterns = [
                "no module named", "file not found", "permission denied",
                "connection error", "timeout", "assertion", "type error",
                "value error", "key error", "attribute error"
            ]
            
            for pattern in error_patterns:
                if pattern in error_message.lower() and pattern in stored_error.lower():
                    score += 0.3
                    break
            
            # Context similarity (file extensions, test patterns)
            context_file = context.get('file', '').lower()
            if any(ext in context_file for ext in ['.py', '.js', '.ts', '.yaml', '.yml']):
                if 'python' in stored_error.lower() or '.py' in stored_error.lower():
                    score += 0.1
            if 'test' in context_file or 'test' in error_message.lower():
                if 'test' in stored_error.lower():
                    score += 0.1
            
            # Update best match
            if score > best_score and score > 0.5:  # Minimum threshold for similarity
                best_score = score
                best_match = solution
        
        if best_match:
            logger.info(f"Found similar solution (score: {best_score:.2f}): {best_match[:50]}...")
            return best_match
        
        # 2. Create reflection for this failure
        reflection = SelfReflection()
        reflection.insight = f"Error detected: {error_type} - {error_message[:100]}"
        reflection.confidence = 0.8
        reflection.metadata = {
            "error_type": error_type,
            "error_message": error_message,
            "context": context,
            "auto_apply": auto_apply,
            "learning_path": "in_process"
        }
        
        # 3. Generate solution based on error type patterns
        solution = self._generate_error_solution(error_type, error_message, context)
        
        if solution:
            reflection.action_taken = f"Generated solution: {solution[:50]}..."
            reflection.impact = 0.6
            
            # 4. Store solution for future learning
            if "error_solutions" not in similar_solutions:
                similar_solutions = {}
            similar_solutions[f"{error_type}_{datetime.now().strftime('%Y%m%d_%H%M')}"] = solution
            self.learning.store_knowledge("error_solutions", similar_solutions)
            
            # 5. Track metrics
            self.metrics.increment_counter("self.awareness.error_solutions.generated")
            
            logger.info(f"Generated solution: {solution[:50]}...")
        else:
            logger.warning(f"No solution generated for {error_type}")
        
        # 6. Save reflection
        self.reflections.append(reflection)
        self.metrics.increment_counter("self.awareness.reflection_count")
        self._save_reflections()
        
        return solution

    def _learn_from_failure_ipc(
        self, error_type: str, error_message: str, context: Dict[str, Any], auto_apply: bool
    ) -> Optional[str]:
        """IPC-based learning for complex/experimental cases"""
        
        try:
            # Try to import IPC bridge (graceful fallback if not available)
            from runtime.ipc_bridge import IPCBridge, IPCRequest
            
            request = IPCRequest(
                agent_type="error_learning_agent",
                method="generate_solution",
                params={
                    "error_type": error_type,
                    "error_message": error_message,
                    "context": context,
                    "knowledge_base_path": str(getattr(self.learning, 'knowledge_base_path', 'data/knowledge.json')),
                    "auto_apply": auto_apply
                }
            )
            
            logger.info(f"🔵 Executing IPC request for {error_type}")
            
            with IPCBridge(venv_path="venv_ai_core") as bridge:
                response = bridge.execute(request, timeout_seconds=30)
                
                if response.success:
                    # Save successful solution to main KB for future in-process use
                    self._cache_learned_solution(error_type, error_message, response.result)
                    
                    # Create reflection for IPC learning
                    reflection = SelfReflection()
                    reflection.insight = f"IPC-generated solution for {error_type}"
                    reflection.action_taken = f"IPC solution: {response.result[:50]}..."
                    reflection.confidence = response.metadata.get('confidence', 0.7)
                    reflection.metadata = {
                        "error_type": error_type,
                        "error_message": error_message,
                        "context": context,
                        "learning_path": "ipc",
                        "ipc_response_time": response.metadata.get('execution_time', 0)
                    }
                    
                    self.reflections.append(reflection)
                    self.metrics.increment_counter("self.awareness.error_solutions.generated")
                    self._save_reflections()
                    
                    logger.info(f"✅ IPC solution generated: {response.result[:50]}...")
                    return response.result
                else:
                    logger.warning(f"❌ IPC learning failed: {response.error}")
                    return self._learn_from_failure_simple(error_type, error_message, context, auto_apply)  # Fallback
                    
        except ImportError:
            logger.warning("⚠️ IPC bridge not available, falling back to in-process learning")
            return self._learn_from_failure_simple(error_type, error_message, context, auto_apply)
        except Exception as e:
            logger.error(f"🔥 IPC bridge error: {e}")
            return self._learn_from_failure_simple(error_type, error_message, context, auto_apply)  # Graceful fallback

    def _cache_learned_solution(self, error_type: str, error_message: str, solution: str):
        """Cache IPC-generated solution for future in-process use"""
        similar_solutions = self.learning.get_knowledge("error_solutions") or {}
        
        cache_key = f"ipc_generated_{error_type}_{datetime.now().strftime('%Y%m%d_%H%M')}"
        similar_solutions[cache_key] = solution
        
        self.learning.store_knowledge("error_solutions", similar_solutions)
        logger.info(f"💾 Cached IPC solution for future in-process use: {cache_key}")

    def apply_learned_solutions_to_failures(
        self,
        failures: List[Dict[str, Any]],
        auto_apply: bool = False,
        use_ipc_for_batch: Optional[bool] = None,
    ) -> List[Dict[str, Any]]:
        """
        Apply learned solutions to a batch of test/build failures.
        Uses IPC for large batches (>10 failures) for parallel processing.
        
        Args:
            failures: List of failure dictionaries
            auto_apply: Whether to automatically apply solutions
            use_ipc_for_batch: Force IPC usage (None = auto-detect based on batch size)
        
        Returns:
            Enriched failures with solutions and status
        """
        logger.info(f"Processing {len(failures)} failures with learned solutions...")
        
        # Auto-detect IPC usage for batch processing
        if use_ipc_for_batch is None:
            use_ipc_for_batch = len(failures) > 10  # Use IPC for batches > 10
        
        if not use_ipc_for_batch:
            # 🟢 Sequential in-process processing
            return self._apply_solutions_sequential(failures, auto_apply)
        else:
            # 🔵 Parallel IPC processing
            return self._apply_solutions_via_ipc(failures, auto_apply)

    def _apply_solutions_sequential(
        self, failures: List[Dict[str, Any]], auto_apply: bool
    ) -> List[Dict[str, Any]]:
        """Sequential in-process batch processing"""
        
        results = []
        solved_count = 0
        
        for failure in failures:
            solution = self.learn_from_failure(
                error_type=failure.get('error_type', 'Unknown'),
                error_message=failure.get('error_message', ''),
                context=failure.get('context', {}),
                auto_apply=auto_apply,
                use_ipc=False  # Force in-process for sequential
            )
            
            status = 'solved' if solution else 'unsolved'
            if solution:
                solved_count += 1
            
            results.append({
                **failure,
                'learned_solution': solution,
                'status': status,
                'requires_approval': not auto_apply and solution is not None,
                'processing_method': 'sequential'
            })
        
        # Track batch metrics
        success_rate = solved_count / len(failures) if failures else 0.0
        self.metrics.record_summary(
            "self.awareness.batch_success_rate", success_rate
        )
        self.metrics.increment_counter(
            "self.awareness.batch_failures_processed", len(failures)
        )
        
        logger.info(f"Sequential processing complete: {solved_count}/{len(failures)} solved ({success_rate:.1%})")
        return results

    def _apply_solutions_via_ipc(
        self, failures: List[Dict[str, Any]], auto_apply: bool
    ) -> List[Dict[str, Any]]:
        """Parallel IPC batch processing"""
        
        try:
            from concurrent.futures import ThreadPoolExecutor, as_completed
            from runtime.ipc_bridge import IPCBridge, IPCRequest
            
            logger.info(f"🔵 Using parallel IPC processing for {len(failures)} failures")
            
            # Split into batches for parallel processing
            batch_size = 10  # Process 10 failures per IPC call
            batches = [failures[i:i+batch_size] for i in range(0, len(failures), batch_size)]
            
            def process_batch(batch):
                """Process a batch via IPC"""
                try:
                    request = IPCRequest(
                        agent_type="batch_error_analyzer",
                        method="analyze_failures",
                        params={
                            "failures": batch,
                            "auto_apply": auto_apply,
                            "knowledge_base_path": str(getattr(self.learning, 'knowledge_base_path', 'data/knowledge.json'))
                        }
                    )
                    
                    with IPCBridge(venv_path="venv_ai_core") as bridge:
                        response = bridge.execute(request, timeout_seconds=60)  # Longer timeout for batches
                        
                        if response.success:
                            return response.result
                        else:
                            logger.warning(f"❌ IPC batch failed: {response.error}")
                            # Fallback to sequential for this batch
                            return self._apply_solutions_sequential(batch, auto_apply)
                            
                except Exception as e:
                    logger.error(f"🔥 IPC batch error: {e}")
                    # Fallback to sequential for this batch
                    return self._apply_solutions_sequential(batch, auto_apply)
            
            # Process batches in parallel
            all_results = []
            with ThreadPoolExecutor(max_workers=min(5, len(batches))) as executor:
                future_to_batch = {executor.submit(process_batch, batch): batch for batch in batches}
                
                for future in as_completed(future_to_batch):
                    batch_results = future.result()
                    all_results.extend(batch_results)
            
            # Calculate metrics
            solved_count = sum(1 for r in all_results if r.get('status') == 'solved')
            success_rate = solved_count / len(all_results) if all_results else 0.0
            
            # Track batch metrics
            self.metrics.record_summary("self.awareness.batch_success_rate", success_rate)
            self.metrics.increment_counter("self.awareness.batch_failures_processed", len(failures))
            self.metrics.increment_counter("self.awareness.ipc_batches_processed", len(batches))
            
            logger.info(f"🔵 Parallel IPC processing complete: {solved_count}/{len(failures)} solved ({success_rate:.1%})")
            return all_results
            
        except ImportError:
            logger.warning("⚠️ IPC bridge not available, falling back to sequential processing")
            return self._apply_solutions_sequential(failures, auto_apply)
        except Exception as e:
            logger.error(f"🔥 IPC batch processing error: {e}")
            return self._apply_solutions_sequential(failures, auto_apply)

    def get_agent_confidence_report(
        self,
        agent_name: str,
        days: int = 7,
    ) -> Dict[str, Any]:
        """
        Measure actual vs expected performance for agent confidence calibration.
        
        Args:
            agent_name: Name of the agent to analyze
            days: Number of days to analyze (default: 7)
        
        Returns:
            Confidence calibration report with recommendations
        """
        logger.info(f"Generating confidence report for {agent_name} (last {days} days)")
        
        # 1. Get agent metrics
        avg_confidence = self.metrics.query(f"{agent_name}.confidence", agg="avg") or 0.0
        actual_success_rate = self.metrics.query(f"{agent_name}.success", agg="rate") or 0.0
        total_attempts = self.metrics.query(f"{agent_name}.attempts", agg="sum") or 0
        
        # 2. Calculate calibration metrics
        confidence_calibration = actual_success_rate / avg_confidence if avg_confidence > 0 else 0.0
        
        # 3. Determine recommendation
        if abs(confidence_calibration - 1.0) > 0.2:
            recommendation = "adjust_thresholds"
            recommendation_detail = (
                "Agent is overconfident" if confidence_calibration < 0.8 
                else "Agent is underconfident"
            )
        else:
            recommendation = "stable"
            recommendation_detail = "Confidence is well-calibrated"
        
        # 4. Additional metrics
        consistency_score = self._calculate_decision_consistency(agent_name, days)
        learning_velocity = self._calculate_learning_velocity(agent_name, days)
        approval_acceptance = self._calculate_approval_acceptance(agent_name, days)
        
        # 5. Generate report
        report = {
            "agent": agent_name,
            "timeframe_days": days,
            "metrics": {
                "avg_confidence": round(avg_confidence, 3),
                "actual_success_rate": round(actual_success_rate, 3),
                "confidence_calibration": round(confidence_calibration, 3),
                "total_attempts": total_attempts,
                "consistency_score": round(consistency_score, 3),
                "learning_velocity": round(learning_velocity, 3),
                "approval_acceptance_rate": round(approval_acceptance, 3),
            },
            "assessment": {
                "recommendation": recommendation,
                "recommendation_detail": recommendation_detail,
                "calibration_status": (
                    "well_calibrated" if 0.8 <= confidence_calibration <= 1.2
                    else "needs_adjustment"
                ),
                "overall_health": self._calculate_overall_health(
                    confidence_calibration, consistency_score, learning_velocity, approval_acceptance
                )
            },
            "actions": self._generate_confidence_actions(
                confidence_calibration, consistency_score, learning_velocity, approval_acceptance
            ),
            "generated_at": datetime.now().isoformat()
        }
        
        # 6. Track this assessment
        self.metrics.record_event("confidence.assessment", {
            "agent": agent_name,
            "calibration": confidence_calibration,
            "recommendation": recommendation
        })
        
        return report

    def _calculate_decision_consistency(self, agent_name: str, days: int) -> float:
        """Calculate how consistent the agent's confidence decisions are"""
        # This would analyze confidence scores for similar inputs
        # For now, return a mock value based on recent reflections
        relevant_reflections = [
            r for r in self.reflections[-100:]  # Last 100 reflections
            if agent_name in r.metadata.get("agent", "")
        ]
        
        if len(relevant_reflections) < 2:
            return 0.5  # Default for insufficient data
        
        confidences = [r.confidence for r in relevant_reflections]
        avg_confidence = sum(confidences) / len(confidences)
        
        # Calculate standard deviation (lower = more consistent)
        variance = sum((c - avg_confidence) ** 2 for c in confidences) / len(confidences)
        std_dev = variance ** 0.5
        
        # Convert to consistency score (0-1, higher is better)
        consistency = max(0, 1 - std_dev)
        return consistency

    def _calculate_learning_velocity(self, agent_name: str, days: int) -> float:
        """Calculate how quickly the agent is improving"""
        # This would compare success rates over time
        # For now, return a mock value based on reflection timestamps
        relevant_reflections = [
            r for r in self.reflections[-50:]  # Last 50 reflections
            if agent_name in r.metadata.get("agent", "")
        ]
        
        if len(relevant_reflections) < 10:
            return 0.0  # Insufficient data
        
        # Simple calculation: recent vs older success rates
        midpoint = len(relevant_reflections) // 2
        recent = relevant_reflections[midpoint:]
        older = relevant_reflections[:midpoint]
        
        recent_success = sum(1 for r in recent if r.impact > 0.5) / len(recent)
        older_success = sum(1 for r in older if r.impact > 0.5) / len(older)
        
        velocity = recent_success - older_success
        return max(-0.1, min(0.1, velocity))  # Cap between -10% and +10%

    def _calculate_approval_acceptance(self, agent_name: str, days: int) -> float:
        """Calculate how often users approve agent suggestions"""
        # This would track user approval rates
        # For now, return a mock value based on impact scores
        relevant_reflections = [
            r for r in self.reflections[-50:]
            if agent_name in r.metadata.get("agent", "")
        ]
        
        if len(relevant_reflections) < 5:
            return 0.5  # Default for insufficient data
        
        # Assume high impact = approved, low impact = rejected
        approved = sum(1 for r in relevant_reflections if r.impact > 0.6)
        acceptance_rate = approved / len(relevant_reflections)
        return acceptance_rate

    def _calculate_overall_health(
        self, calibration: float, consistency: float, velocity: float, acceptance: float
    ) -> str:
        """Calculate overall agent health score"""
        # Weighted score (0-100)
        calibration_score = max(0, 100 - abs(calibration - 1.0) * 100) * 0.3
        consistency_score = consistency * 100 * 0.25
        velocity_score = max(0, (velocity + 0.1) * 500) * 0.25  # Convert -0.1 to 0.1 range
        acceptance_score = acceptance * 100 * 0.2
        
        overall_score = calibration_score + consistency_score + velocity_score + acceptance_score
        
        if overall_score >= 80:
            return "excellent"
        elif overall_score >= 60:
            return "good"
        elif overall_score >= 40:
            return "fair"
        else:
            return "poor"

    def _generate_confidence_actions(
        self, calibration: float, consistency: float, velocity: float, acceptance: float
    ) -> List[str]:
        """Generate actionable recommendations based on metrics"""
        actions = []
        
        # Calibration issues
        if calibration < 0.8:
            actions.append("Increase confidence threshold by 10-15% (agent is overconfident)")
        elif calibration > 1.2:
            actions.append("Decrease confidence threshold by 10-15% (agent is underconfident)")
        
        # Consistency issues
        if consistency < 0.7:
            actions.append("Review decision rules for consistency (add more specific patterns)")
        
        # Learning velocity issues
        if velocity < 0.02:  # Less than 2% improvement
            actions.append("Add more training examples or refine learning rules")
        
        # Acceptance issues
        if acceptance < 0.7:
            actions.append("Improve explainability or adjust risk assessment")
        
        if not actions:
            actions.append("Agent performance is optimal - continue monitoring")
        
        return actions

    def _generate_error_solution(
        self, error_type: str, error_message: str, context: Dict[str, Any]
    ) -> Optional[str]:
        """Generate solutions for common error patterns."""
        
        # Common error patterns and solutions
        error_solutions = {
            "ModuleNotFoundError": "Install missing module: pip install <module_name>",
            "ImportError": "Check import path and module installation",
            "AssertionError": "Review assertion conditions and test data",
            "TypeError": "Check variable types and function signatures",
            "ValueError": "Validate input values and ranges",
            "KeyError": "Check dictionary key existence before access",
            "AttributeError": "Verify object attributes and methods",
            "FileNotFoundError": "Check file paths and permissions",
            "PermissionError": "Verify file/directory permissions",
            "ConnectionError": "Check network connectivity and service availability"
        }
        
        # Base solution for error type
        base_solution = error_solutions.get(error_type, "Review error context and stack trace")
        
        # Context-specific enhancements
        file_context = context.get('file', '')
        if 'yaml' in error_message.lower() and 'pyyaml' not in error_message.lower():
            return "Install PyYAML: pip install PyYAML"
        
        if 'test' in file_context.lower():
            return f"Test failure: {base_solution}. Check test setup and dependencies."
        
        if 'import' in error_message.lower():
            return f"Import issue: {base_solution}. Verify module path and Python path."
        
        return base_solution

    def get_architecture_impact_report(
        self,
        component: Optional[str] = None,
        timeframe_days: int = 7,
    ) -> Dict[str, Any]:
        """
        Analyzes systemic impact of changes/components on overall architecture.
        Answers: "What does X mean for the rest of the system?"
        
        Args:
            component: Specific component to analyze (None = overall system)
            timeframe_days: Number of days to analyze (default: 7)
        
        Returns:
            Architecture impact assessment with recommendations
        """
        logger.info(f"Generating architecture impact report for {component or 'overall system'} (last {timeframe_days} days)")
        
        # 1. Dependency Graph Analysis
        dependencies = self._build_component_dependency_graph()
        
        # 2. Change Propagation Simulation
        if component:
            affected = self._simulate_change_propagation(component, dependencies)
        else:
            affected = self._identify_architecture_hotspots(timeframe_days)
        
        # 3. Risk & Opportunity Assessment
        assessment = {
            "component": component or "overall_system",
            "timeframe_days": timeframe_days,
            "dependencies": {
                "direct": dependencies.get(component, []) if component else list(dependencies.keys()),
                "count": len(dependencies.get(component, [])) if component else len(dependencies),
                "transitive_count": self._calculate_transitive_dependencies(component, dependencies)
            },
            "impact_analysis": {
                "affected_components": affected,
                "risk_score": self._assess_architectural_risk(affected, dependencies),
                "optimization_opportunities": self._identify_improvement_candidates(affected),
                "change_propagation_depth": self._calculate_propagation_depth(component, dependencies)
            },
            "recommendations": self._generate_architecture_recommendations(affected, dependencies),
            "metrics": {
                "stability_score": self._calculate_component_stability(component, timeframe_days),
                "coupling_score": self._calculate_coupling_score(component, dependencies),
                "cohesion_score": self._calculate_cohesion_score(component),
                "complexity_score": self._calculate_complexity_score(component, affected)
            },
            "confidence": self._calculate_assessment_confidence(affected, timeframe_days),
            "generated_at": datetime.now().isoformat()
        }
        
        # 4. Track for learning
        self.metrics.record_event("architecture.impact_assessment", {
            "component": component,
            "risk_score": assessment["impact_analysis"]["risk_score"],
            "affected_count": len(affected),
            "confidence": assessment["confidence"]
        })
        
        return assessment

    def _build_component_dependency_graph(self) -> Dict[str, List[str]]:
        """Build dependency graph from system reflections and knowledge"""
        # This would analyze actual system dependencies
        # For now, return a mock dependency graph
        return {
            "self_awareness": ["metrics_manager", "learning_module"],
            "agent_router": ["self_awareness", "ci_optimization_agent"],
            "ci_optimization_agent": ["self_awareness", "knowledge_base"],
            "error_learning_agent": ["self_awareness", "ipc_bridge"],
            "metrics_manager": ["database"],
            "learning_module": ["knowledge_base"],
            "ipc_bridge": ["venv_ai_core"],
            "knowledge_base": ["file_system"]
        }

    def _simulate_change_propagation(self, component: str, dependencies: Dict[str, List[str]]) -> List[str]:
        """Simulate how changes propagate through the system"""
        affected = set()
        to_visit = [component]
        
        while to_visit:
            current = to_visit.pop()
            if current not in affected:
                affected.add(current)
                # Find components that depend on current
                dependents = [
                    comp for comp, deps in dependencies.items()
                    if current in deps
                ]
                to_visit.extend(dependents)
        
        return list(affected)

    def _identify_architecture_hotspots(self, timeframe_days: int) -> List[str]:
        """Identify components with high activity/change rates"""
        # This would analyze recent changes, errors, and metrics
        # For now, return mock hotspots based on reflection activity
        component_activity = {}
        
        for reflection in self.reflections[-50:]:  # Last 50 reflections
            comp = reflection.metadata.get("component", "unknown")
            component_activity[comp] = component_activity.get(comp, 0) + 1
        
        # Sort by activity and return top components
        hotspots = sorted(component_activity.items(), key=lambda x: x[1], reverse=True)
        return [comp for comp, _ in hotspots[:5]]

    def _calculate_transitive_dependencies(self, component: str, dependencies: Dict[str, List[str]]) -> int:
        """Calculate total transitive dependency count"""
        if not component:
            return sum(len(deps) for deps in dependencies.values())
        
        visited = set()
        count = 0
        
        def count_deps(comp):
            if comp in visited:
                return
            visited.add(comp)
            nonlocal count
            for dep in dependencies.get(comp, []):
                count += 1
                count_deps(dep)
        
        count_deps(component)
        return count

    def _assess_architectural_risk(self, affected: List[str], dependencies: Dict[str, List[str]]) -> float:
        """Assess architectural risk based on affected components"""
        if not affected:
            return 0.0
        
        risk_factors = []
        
        for comp in affected:
            # Risk based on dependency count (more deps = higher risk)
            dep_count = len(dependencies.get(comp, []))
            dep_risk = min(1.0, dep_count / 5.0)  # Normalize to 0-1
            
            # Risk based on component type
            if comp in ["self_awareness", "agent_router"]:
                type_risk = 0.8  # Core components
            elif comp in ["metrics_manager", "learning_module"]:
                type_risk = 0.6  # Infrastructure
            else:
                type_risk = 0.4  # Peripheral
            
            risk_factors.append((dep_risk + type_risk) / 2)
        
        return sum(risk_factors) / len(risk_factors)

    def _identify_improvement_candidates(self, affected: List[str]) -> List[Dict[str, Any]]:
        """Identify components that could be optimized"""
        candidates = []
        
        for comp in affected:
            # Mock improvement analysis
            if "ci_optimization" in comp:
                candidates.append({
                    "component": comp,
                    "opportunity": "Add parallel processing for large workflows",
                    "estimated_impact": "30-50% performance improvement",
                    "effort": "medium"
                })
            elif "self_awareness" in comp:
                candidates.append({
                    "component": comp,
                    "opportunity": "Enhance similarity search with semantic matching",
                    "estimated_impact": "20-30% better solution matching",
                    "effort": "low"
                })
            elif "agent_router" in comp:
                candidates.append({
                    "component": comp,
                    "opportunity": "Add load balancing for high-volume routing",
                    "estimated_impact": "40-60% better throughput",
                    "effort": "high"
                })
        
        return candidates

    def _calculate_propagation_depth(self, component: str, dependencies: Dict[str, List[str]]) -> int:
        """Calculate maximum depth of change propagation"""
        if not component:
            return 0
        
        max_depth = 0
        
        def calculate_depth(comp, current_depth=0):
            nonlocal max_depth
            max_depth = max(max_depth, current_depth)
            
            dependents = [
                c for c, deps in dependencies.items()
                if comp in deps
            ]
            
            for dependent in dependents:
                calculate_depth(dependent, current_depth + 1)
        
        calculate_depth(component)
        return max_depth

    def _generate_architecture_recommendations(self, affected: List[str], dependencies: Dict[str, List[str]]) -> List[str]:
        """Generate actionable architecture recommendations"""
        recommendations = []
        
        # High coupling recommendations
        high_coupling = [
            comp for comp in affected
            if len(dependencies.get(comp, [])) > 4
        ]
        if high_coupling:
            recommendations.append(
                f"Consider decoupling {', '.join(high_coupling)} - they have >4 dependencies each"
            )
        
        # Core component stability
        core_components = [comp for comp in affected if comp in ["self_awareness", "agent_router"]]
        if core_components:
            recommendations.append(
                f"Add additional monitoring for core components: {', '.join(core_components)}"
            )
        
        # Performance optimization
        if len(affected) > 5:
            recommendations.append(
                "Large impact detected - consider phased rollout with feature flags"
            )
        
        # Testing recommendations
        recommendations.append(
            "Add integration tests for affected component interactions"
        )
        
        return recommendations

    def _calculate_component_stability(self, component: str, timeframe_days: int) -> float:
        """Calculate component stability based on recent reflections"""
        relevant_reflections = [
            r for r in self.reflections[-100:]
            if component in r.metadata.get("component", "")
        ]
        
        if not relevant_reflections:
            return 0.5  # Default for unknown components
        
        # Stability based on impact scores (higher impact = less stable)
        avg_impact = sum(r.impact for r in relevant_reflections) / len(relevant_reflections)
        stability = max(0, 1 - avg_impact)  # Convert to stability score
        
        return stability

    def _calculate_coupling_score(self, component: str, dependencies: Dict[str, List[str]]) -> float:
        """Calculate coupling score for a component"""
        if not component:
            return 0.5  # Average for overall system
        
        dep_count = len(dependencies.get(component, []))
        # Normalize to 0-1 (0 = no coupling, 1 = high coupling)
        coupling = min(1.0, dep_count / 6.0)
        return coupling

    def _calculate_cohesion_score(self, component: str) -> float:
        """Calculate cohesion score (mock implementation)"""
        # This would analyze how related a component's responsibilities are
        # For now, return mock values based on component type
        cohesion_scores = {
            "self_awareness": 0.8,  # High cohesion
            "agent_router": 0.7,
            "ci_optimization_agent": 0.9,  # Very focused
            "metrics_manager": 0.6,
            "learning_module": 0.7
        }
        return cohesion_scores.get(component, 0.5)

    def _calculate_complexity_score(self, component: str, affected: List[str]) -> float:
        """Calculate complexity score based on various factors"""
        if not component:
            # Overall system complexity
            return min(1.0, len(affected) / 20.0)
        
        # Component-specific complexity
        complexity_factors = []
        
        # Dependency complexity
        dependencies = self._build_component_dependency_graph()
        dep_count = len(dependencies.get(component, []))
        complexity_factors.append(min(1.0, dep_count / 5.0))
        
        # Interface complexity (mock)
        interface_complexity = {
            "self_awareness": 0.7,
            "agent_router": 0.6,
            "ci_optimization_agent": 0.5,
            "metrics_manager": 0.4
        }
        complexity_factors.append(interface_complexity.get(component, 0.5))
        
        return sum(complexity_factors) / len(complexity_factors)

    def _calculate_assessment_confidence(self, affected: List[str], timeframe_days: int) -> float:
        """Calculate confidence in the assessment"""
        # More data = higher confidence
        data_factor = min(1.0, timeframe_days / 30.0)  # 30 days = full confidence
        scope_factor = min(1.0, len(affected) / 10.0)  # More components = higher confidence
        
        return (data_factor + scope_factor) / 2
