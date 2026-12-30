#!/usr/bin/env python3
"""
Experimental Runner with Rollback Mechanism
Safely experiment with new features while maintaining system stability
"""

import json
import logging
import shutil
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@dataclass
class ExperimentResult:
    """Result of an experiment execution"""
    success: bool
    result: Any = None
    reason: str = ""
    execution_time: float = 0.0
    rollback_performed: bool = False
    snapshot_before: Optional[Dict] = None
    snapshot_after: Optional[Dict] = None

@dataclass
class SuccessCriteria:
    """Success criteria for experiment validation"""
    metrics: Dict[str, Any] = field(default_factory=dict)
    conditions: List[str] = field(default_factory=list)
    thresholds: Dict[str, Any] = field(default_factory=dict)

class ExperimentalRunner:
    """
    Run experiments with automatic rollback and learning.
    
    Features:
    - System state snapshots before/after
    - Automatic rollback on failure
    - Success criteria validation
    - Learning from failures
    - Isolated execution environment
    """
    
    def __init__(self, project_root: Path):
        self.project_root = Path(project_root)
        self.experiment_log = []
        self.snapshots_dir = project_root / ".experiments" / "snapshots"
        self.snapshots_dir.mkdir(parents=True, exist_ok=True)
        self.results_dir = project_root / ".experiments" / "results"
        self.results_dir.mkdir(parents=True, exist_ok=True)
    
    def run_experiment(
        self,
        experiment_name: str,
        test_function: Callable,
        success_criteria: SuccessCriteria,
        rollback_on_failure: bool = True,
        timeout_seconds: int = 300,
    ) -> ExperimentResult:
        """
        Run an experiment with automatic rollback and learning.
        
        Args:
            experiment_name: Name of the experiment
            test_function: Function to execute
            success_criteria: Criteria to validate success
            rollback_on_failure: Whether to rollback on failure
            timeout_seconds: Maximum execution time
        
        Returns:
            ExperimentResult with success/failure details
        """
        logger.info(f"🧪 Starting experiment: {experiment_name}")
        start_time = datetime.now()
        
        # 1. Pre-Experiment: Snapshot current state
        snapshot_before = self._capture_system_state()
        
        try:
            # 2. Execute experiment with timeout
            import signal
            
            def timeout_handler(signum, frame):
                raise TimeoutError(f"Experiment timed out after {timeout_seconds} seconds")
            
            signal.signal(signal.SIGALRM, timeout_handler)
            signal.alarm(timeout_seconds)
            
            try:
                result = test_function()
                signal.alarm(0)  # Cancel timeout
            except TimeoutError as e:
                logger.error(f"⏰ Experiment timeout: {e}")
                if rollback_on_failure:
                    self._restore_system_state(snapshot_before)
                return ExperimentResult(
                    success=False,
                    reason=f"Timeout: {e}",
                    rollback_performed=rollback_on_failure,
                    snapshot_before=snapshot_before,
                    execution_time=(datetime.now() - start_time).total_seconds()
                )
            
            # 3. Capture post-experiment state
            snapshot_after = self._capture_system_state()
            
            # 4. Validate against success criteria
            validation = self._validate_success(result, success_criteria)
            
            if validation.passed:
                # 4a. Success: Promote to knowledge base
                self._promote_experiment_success(experiment_name, result, success_criteria, validation)
                
                logger.info(f"✅ Experiment succeeded: {experiment_name}")
                return ExperimentResult(
                    success=True,
                    result=result,
                    execution_time=(datetime.now() - start_time).total_seconds(),
                    snapshot_before=snapshot_before,
                    snapshot_after=snapshot_after
                )
            else:
                # 4b. Failure: Rollback + learn
                if rollback_on_failure:
                    logger.warning(f"🔄 Rolling back experiment: {experiment_name}")
                    self._restore_system_state(snapshot_before)
                
                # 5. Learn from failure
                self._learn_from_experiment_failure(
                    experiment_name, result, success_criteria, validation.reason
                )
                
                logger.warning(f"❌ Experiment failed: {experiment_name} - {validation.reason}")
                return ExperimentResult(
                    success=False,
                    result=result,
                    reason=validation.reason,
                    rollback_performed=rollback_on_failure,
                    snapshot_before=snapshot_before,
                    snapshot_after=snapshot_after,
                    execution_time=(datetime.now() - start_time).total_seconds()
                )
                
        except Exception as e:
            signal.alarm(0)  # Cancel timeout
            logger.error(f"🔥 Experiment error: {e}")
            
            # 6. Emergency rollback
            if rollback_on_failure:
                logger.error(f"🚨 Emergency rollback for: {experiment_name}")
                self._restore_system_state(snapshot_before)
            
            # 7. Learn from error
            self._learn_from_experiment_error(experiment_name, e, snapshot_before)
            
            return ExperimentResult(
                success=False,
                reason=f"Experiment error: {e}",
                rollback_performed=rollback_on_failure,
                snapshot_before=snapshot_before,
                execution_time=(datetime.now() - start_time).total_seconds()
            )
    
    def _capture_system_state(self) -> Dict[str, Any]:
        """Capture current system state for rollback"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        snapshot_id = f"snapshot_{timestamp}"
        
        snapshot = {
            "id": snapshot_id,
            "timestamp": timestamp,
            "files": {},
            "config": {},
            "environment": {}
        }
        
        # Capture important files
        important_files = [
            "src/core/self_awareness.py",
            "src/core/agent_router.py",
            ".aqual/config.yaml",
            "data/knowledge.json"
        ]
        
        for file_path in important_files:
            full_path = self.project_root / file_path
            if full_path.exists():
                try:
                    with open(full_path, 'r', encoding='utf-8') as f:
                        content = f.read()
                        snapshot["files"][file_path] = {
                            "content": content,
                            "size": len(content),
                            "mtime": full_path.stat().st_mtime
                        }
                except Exception as e:
                    logger.warning(f"Could not snapshot {file_path}: {e}")
        
        # Capture configuration
        config_files = [
            ".aqual/config.yaml",
            ".env.development"
        ]
        
        for config_file in config_files:
            config_path = self.project_root / config_file
            if config_path.exists():
                try:
                    with open(config_path, 'r') as f:
                        snapshot["config"][config_file] = f.read()
                except Exception as e:
                    logger.warning(f"Could not snapshot config {config_file}: {e}")
        
        # Save snapshot to disk
        snapshot_file = self.snapshots_dir / f"{snapshot_id}.json"
        try:
            with open(snapshot_file, 'w') as f:
                json.dump(snapshot, f, indent=2)
            logger.info(f"📸 Created snapshot: {snapshot_id}")
        except Exception as e:
            logger.error(f"Failed to save snapshot: {e}")
        
        return snapshot
    
    def _restore_system_state(self, snapshot: Dict[str, Any]):
        """Restore system state from snapshot"""
        if not snapshot:
            logger.warning("No snapshot provided for rollback")
            return
        
        snapshot_id = snapshot.get("id", "unknown")
        logger.info(f"🔄 Restoring from snapshot: {snapshot_id}")
        
        # Restore files
        for file_path, file_data in snapshot.get("files", {}).items():
            full_path = self.project_root / file_path
            try:
                # Create backup before restore
                if full_path.exists():
                    backup_path = full_path.with_suffix(f".backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}")
                    shutil.copy2(full_path, backup_path)
                
                # Restore file content
                full_path.parent.mkdir(parents=True, exist_ok=True)
                with open(full_path, 'w', encoding='utf-8') as f:
                    f.write(file_data["content"])
                
                logger.info(f"📄 Restored file: {file_path}")
            except Exception as e:
                logger.error(f"Failed to restore {file_path}: {e}")
        
        # Restore configuration
        for config_file, config_data in snapshot.get("config", {}).items():
            config_path = self.project_root / config_file
            try:
                config_path.parent.mkdir(parents=True, exist_ok=True)
                with open(config_path, 'w') as f:
                    f.write(config_data)
                logger.info(f"⚙️ Restored config: {config_file}")
            except Exception as e:
                logger.error(f"Failed to restore config {config_file}: {e}")
    
    def _validate_success(self, result: Any, criteria: SuccessCriteria) -> 'ValidationResult':
        """Validate experiment result against success criteria"""
        
        class ValidationResult:
            def __init__(self, passed: bool, reason: str = ""):
                self.passed = passed
                self.reason = reason
        
        # Check metric thresholds
        for metric, threshold in criteria.thresholds.items():
            if isinstance(threshold, dict):
                # Range threshold (e.g., {"min": 30, "max": 50})
                if "min" in threshold and result.get(metric, 0) < threshold["min"]:
                    return ValidationResult(False, f"{metric} below minimum {threshold['min']}")
                if "max" in threshold and result.get(metric, 0) > threshold["max"]:
                    return ValidationResult(False, f"{metric} above maximum {threshold['max']}")
            elif isinstance(threshold, (int, float)):
                # Single value threshold
                if result.get(metric, 0) < threshold:
                    return ValidationResult(False, f"{metric} below threshold {threshold}")
            elif str(threshold).startswith(">"):
                # Greater than threshold
                expected_value = float(str(threshold)[1:])
                if result.get(metric, 0) <= expected_value:
                    return ValidationResult(False, f"{metric} not greater than {expected_value}")
            elif str(threshold).startswith("<"):
                # Less than threshold
                expected_value = float(str(threshold)[1:])
                if result.get(metric, 0) >= expected_value:
                    return ValidationResult(False, f"{metric} not less than {expected_value}")
        
        # Check conditions
        for condition in criteria.conditions:
            if not self._evaluate_condition(result, condition):
                return ValidationResult(False, f"Condition failed: {condition}")
        
        return ValidationResult(True, "All criteria passed")
    
    def _evaluate_condition(self, result: Any, condition: str) -> bool:
        """Evaluate a condition string against the result"""
        # Simple condition evaluation (could be enhanced with a proper expression parser)
        try:
            # Replace common placeholders
            condition = condition.replace("result", str(result))
            
            # Simple evaluations
            if "==" in condition:
                parts = condition.split("==")
                return parts[0].strip() == parts[1].strip().strip('"\'')
            elif ">" in condition:
                parts = condition.split(">")
                return float(parts[0].strip()) > float(parts[1].strip())
            elif "<" in condition:
                parts = condition.split("<")
                return float(parts[0].strip()) < float(parts[1].strip())
            
            return True
        except:
            logger.warning(f"Could not evaluate condition: {condition}")
            return False
    
    def _promote_experiment_success(self, experiment_name: str, result: Any, criteria: SuccessCriteria, validation):
        """Promote successful experiment to production/knowledge base"""
        
        # Save to knowledge base
        knowledge_entry = {
            "experiment_name": experiment_name,
            "result": result,
            "success_criteria": criteria.__dict__,
            "validation": validation.__dict__,
            "promoted_at": datetime.now().isoformat(),
            "status": "validated"
        }
        
        knowledge_file = self.results_dir / f"experiment_success_{experiment_name}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        try:
            with open(knowledge_file, 'w') as f:
                json.dump(knowledge_entry, f, indent=2)
            logger.info(f"🏆 Promoted experiment to knowledge base: {experiment_name}")
        except Exception as e:
            logger.error(f"Failed to save knowledge entry: {e}")
    
    def _learn_from_experiment_failure(self, experiment_name: str, result: Any, criteria: SuccessCriteria, failure_reason: str):
        """Learn from experiment failure"""
        
        failure_entry = {
            "experiment_name": experiment_name,
            "result": result,
            "success_criteria": criteria.__dict__,
            "failure_reason": failure_reason,
            "failed_at": datetime.now().isoformat(),
            "status": "failed",
            "learnings": self._generate_failure_learnings(result, criteria, failure_reason)
        }
        
        failure_file = self.results_dir / f"experiment_failure_{experiment_name}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        try:
            with open(failure_file, 'w') as f:
                json.dump(failure_entry, f, indent=2)
            logger.info(f"📚 Learned from experiment failure: {experiment_name}")
        except Exception as e:
            logger.error(f"Failed to save failure entry: {e}")
    
    def _learn_from_experiment_error(self, experiment_name: str, error: Exception, snapshot: Dict[str, Any]):
        """Learn from experiment error"""
        
        error_entry = {
            "experiment_name": experiment_name,
            "error_type": type(error).__name__,
            "error_message": str(error),
            "snapshot_id": snapshot.get("id", "unknown"),
            "error_at": datetime.now().isoformat(),
            "status": "error",
            "learnings": self._generate_error_learnings(error, snapshot)
        }
        
        error_file = self.results_dir / f"experiment_error_{experiment_name}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        try:
            with open(error_file, 'w') as f:
                json.dump(error_entry, f, indent=2)
            logger.info(f"📚 Learned from experiment error: {experiment_name}")
        except Exception as e:
            logger.error(f"Failed to save error entry: {e}")
    
    def _generate_failure_learnings(self, result: Any, criteria: SuccessCriteria, failure_reason: str) -> List[str]:
        """Generate learnings from experiment failure"""
        learnings = []
        
        if "threshold" in failure_reason.lower():
            learnings.append("Adjust success criteria thresholds - they may be too strict")
        
        if "condition" in failure_reason.lower():
            learnings.append("Review condition logic - may not match expected behavior")
        
        if "timeout" in failure_reason.lower():
            learnings.append("Optimize experiment performance or increase timeout")
        
        # Analyze result vs criteria
        for metric, threshold in criteria.thresholds.items():
            result_value = result.get(metric, 0)
            if isinstance(threshold, dict) and "min" in threshold:
                if result_value < threshold["min"]:
                    learnings.append(f"Metric {metric} consistently below threshold - consider different approach")
        
        return learnings
    
    def _generate_error_learnings(self, error: Exception, snapshot: Dict[str, Any]) -> List[str]:
        """Generate learnings from experiment error"""
        learnings = []
        
        error_type = type(error).__name__
        
        if "ImportError" in error_type:
            learnings.append("Check dependencies before running experiment")
        elif "PermissionError" in error_type:
            learnings.append("Verify file permissions and access rights")
        elif "TimeoutError" in error_type:
            learnings.append("Optimize experiment or increase timeout duration")
        elif "ValueError" in error_type or "TypeError" in error_type:
            learnings.append("Validate input parameters and data types")
        else:
            learnings.append(f"Add error handling for {error_type}")
        
        return learnings
    
    def get_experiment_history(self, limit: int = 10) -> List[Dict[str, Any]]:
        """Get history of experiments"""
        history = []
        
        # Load result files
        for result_file in self.results_dir.glob("experiment_*.json"):
            if len(history) >= limit:
                break
            
            try:
                with open(result_file, 'r') as f:
                    entry = json.load(f)
                    entry["file"] = result_file.name
                    history.append(entry)
            except Exception as e:
                logger.warning(f"Could not load result file {result_file}: {e}")
        
        # Sort by timestamp
        history.sort(key=lambda x: x.get("failed_at", x.get("promoted_at", "")), reverse=True)
        return history
    
    def cleanup_old_snapshots(self, days_to_keep: int = 7):
        """Clean up old snapshots to save disk space"""
        cutoff_time = datetime.now().timestamp() - (days_to_keep * 24 * 3600)
        
        for snapshot_file in self.snapshots_dir.glob("snapshot_*.json"):
            if snapshot_file.stat().st_mtime < cutoff_time:
                try:
                    snapshot_file.unlink()
                    logger.info(f"🗑️ Cleaned up old snapshot: {snapshot_file.name}")
                except Exception as e:
                    logger.warning(f"Could not delete snapshot {snapshot_file}: {e}")

# Example usage and test functions
def example_ci_optimization_experiment():
    """Example: Test new CI optimization strategy"""
    print("Testing Go-loop memory optimization...")
    
    # Simulate CI optimization
    memory_before = 4000  # MB
    memory_after = 2500   # MB
    build_time_before = 120  # seconds
    build_time_after = 135   # seconds
    test_pass_rate = 0.95  # 95%
    
    return {
        "memory_reduction_pct": (memory_before - memory_after) / memory_before * 100,
        "build_time_increase_pct": (build_time_after - build_time_before) / build_time_before * 100,
        "test_pass_rate": test_pass_rate
    }

def example_agent_confidence_experiment():
    """Example: Test new confidence threshold"""
    print("Testing new confidence threshold...")
    
    # Simulate agent performance
    results = {
        "accuracy": 0.92,
        "precision": 0.88,
        "recall": 0.90,
        "false_positive_rate": 0.08
    }
    
    return results

def test_experimental_runner():
    """Test the experimental runner"""
    print("🧪 Testing Experimental Runner")
    print("=" * 50)
    
    runner = ExperimentalRunner(Path("."))
    
    # Test 1: Successful experiment
    print("\n✅ Test 1: Successful CI optimization")
    success_criteria = SuccessCriteria(
        thresholds={
            "memory_reduction_pct": "> 30",
            "build_time_increase_pct": "< 10"
        },
        conditions=["result['test_pass_rate'] > 0.9"]
    )
    
    result1 = runner.run_experiment(
        experiment_name="go_loop_memory_optimization",
        test_function=example_ci_optimization_experiment,
        success_criteria=success_criteria,
        rollback_on_failure=True
    )
    
    print(f"Result: {result1.success}")
    print(f"Reason: {result1.reason}")
    print(f"Execution time: {result1.execution_time:.2f}s")
    
    # Test 2: Failed experiment (with rollback)
    print("\n❌ Test 2: Failed confidence threshold")
    failure_criteria = SuccessCriteria(
        thresholds={
            "accuracy": "> 0.95",  # Too high
            "precision": "> 0.90"
        }
    )
    
    result2 = runner.run_experiment(
        experiment_name="high_confidence_threshold",
        test_function=example_agent_confidence_experiment,
        success_criteria=failure_criteria,
        rollback_on_failure=True
    )
    
    print(f"Result: {result2.success}")
    print(f"Reason: {result2.reason}")
    print(f"Rollback performed: {result2.rollback_performed}")
    
    # Test 3: Get experiment history
    print("\n📚 Experiment History:")
    history = runner.get_experiment_history(limit=5)
    for entry in history:
        status = entry.get("status", "unknown")
        name = entry.get("experiment_name", "unknown")
        print(f"  {status.upper()}: {name}")
    
    # Test 4: Cleanup old snapshots
    print("\n🗑️ Cleanup old snapshots:")
    runner.cleanup_old_snapshots(days_to_keep=1)
    
    print("\n🎉 Experimental Runner test complete!")

if __name__ == "__main__":
    test_experimental_runner()
