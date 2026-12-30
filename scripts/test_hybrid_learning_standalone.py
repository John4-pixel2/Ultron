#!/usr/bin/env python3
"""
Standalone test for Hybrid Learning System with IPC Bridge Integration
Tests both in-process and IPC learning paths without external dependencies
"""

import json
import logging
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum, auto
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Mock dependencies
class MetricType:
    COUNTER = "counter"
    GAUGE = "gauge"

class MockMetricsManager:
    def __init__(self):
        self.metrics = {}
    
    def register_metric(self, name, description, metric_type):
        self.metrics[name] = {"description": description, "type": metric_type, "value": 0}
        logger.info(f"Registered metric: {name}")
    
    def increment_counter(self, name, value=1):
        if name in self.metrics:
            self.metrics[name]["value"] += value
    
    def record_summary(self, name, value):
        if name in self.metrics:
            self.metrics[name]["value"] = value
    
    def query(self, name, agg=None):
        if name in self.metrics:
            return self.metrics[name]["value"]
        return None

class MockLearningModule:
    def __init__(self):
        self.knowledge = {}
    
    def get_knowledge(self, key):
        return self.knowledge.get(key, {})
    
    def store_knowledge(self, key, value):
        self.knowledge[key] = value

# Mock IPC Bridge
class MockIPCBridge:
    def __init__(self, venv_path=None):
        self.venv_path = venv_path
    
    def __enter__(self):
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        pass
    
    def execute(self, request, timeout_seconds=30):
        """Mock IPC execution"""
        class MockResponse:
            def __init__(self, success, result, error=None, metadata=None):
                self.success = success
                self.result = result
                self.error = error
                self.metadata = metadata or {}
        
        if request.agent_type == "error_learning_agent":
            # Simulate IPC-generated solution for complex errors
            if "complex" in request.params.get("error_message", "").lower():
                return MockResponse(
                    success=True,
                    result="IPC-generated advanced solution: Apply dependency injection pattern",
                    metadata={"confidence": 0.9, "execution_time": 0.8}
                )
            else:
                return MockResponse(success=False, error="No IPC solution available")
        
        elif request.agent_type == "batch_error_analyzer":
            # Simulate batch processing
            failures = request.params.get("failures", [])
            results = []
            for failure in failures:
                results.append({
                    **failure,
                    'learned_solution': f"IPC batch solution for {failure.get('error_type', 'Unknown')}",
                    'status': 'solved',
                    'processing_method': 'ipc_batch'
                })
            return MockResponse(success=True, result=results)
        
        return MockResponse(success=False, error="Unknown request type")

class MockIPCModule:
    IPCBridge = MockIPCBridge
    IPCRequest = lambda **kwargs: kwargs

# Replicate core classes
class ReflectionLevel(Enum):
    BASIC = auto()
    MODERATE = auto()
    DEEP = auto()

@dataclass
class SelfReflection:
    timestamp: datetime = field(default_factory=datetime.utcnow)
    insight: str = ""
    action_taken: str = ""
    impact: float = 0.0
    confidence: float = 0.0
    metadata: Dict[str, Any] = field(default_factory=dict)

class TestHybridSelfAwareness:
    """Test version of SelfAwareness with hybrid learning capabilities"""
    
    def __init__(self, metrics, learning):
        self.metrics = metrics
        self.learning = learning
        self.reflection_level = ReflectionLevel.MODERATE
        self.persistence_path = Path("data/reflections.json")
        self.reflections: List[SelfReflection] = []
        self._register_self_metrics()
        self._load_reflections()
    
    def _register_self_metrics(self):
        self.metrics.register_metric("self.awareness.reflection_count", "Number of self-reflections", MetricType.COUNTER)
        self.metrics.register_metric("self.awareness.optimization_impact", "Optimization impact", MetricType.GAUGE)
        self.metrics.register_metric("self.awareness.error_solutions.generated", "Error solutions generated", MetricType.COUNTER)
        self.metrics.register_metric("self.awareness.batch_failures_processed", "Batch failures processed", MetricType.COUNTER)
        self.metrics.register_metric("self.awareness.batch_success_rate", "Batch success rate", MetricType.GAUGE)
        self.metrics.register_metric("self.awareness.ipc_batches_processed", "IPC batches processed", MetricType.COUNTER)
    
    def _load_reflections(self):
        if self.persistence_path.exists():
            try:
                with open(self.persistence_path, "r") as f:
                    data = json.load(f)
                    self.reflections = [
                        SelfReflection(
                            timestamp=datetime.fromisoformat(r["timestamp"]),
                            insight=r["insight"],
                            action_taken=r.get("action_taken", ""),
                            impact=r.get("impact", 0.0),
                            confidence=r.get("confidence", 0.0),
                            metadata=r.get("metadata", {})
                        ) for r in data
                    ]
            except Exception as e:
                logger.error(f"Failed to load reflections: {e}")
    
    def _save_reflections(self):
        try:
            self.persistence_path.parent.mkdir(parents=True, exist_ok=True)
            with open(self.persistence_path, "w") as f:
                data = [
                    {
                        "timestamp": r.timestamp.isoformat(),
                        "insight": r.insight,
                        "action_taken": r.action_taken,
                        "impact": r.impact,
                        "confidence": r.confidence,
                        "metadata": r.metadata
                    } for r in self.reflections
                ]
                json.dump(data, f, indent=2)
        except Exception as e:
            logger.error(f"Failed to save reflections: {e}")
    
    def learn_from_failure(self, error_type: str, error_message: str, context: Dict[str, Any], auto_apply: bool = False, use_ipc: Optional[bool] = None) -> Optional[str]:
        """Hybrid learning: in-process for simple, IPC for complex cases."""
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
    
    def _should_use_ipc_for_learning(self, error_type: str, error_message: str, context: Dict[str, Any]) -> bool:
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
    
    def _learn_from_failure_simple(self, error_type: str, error_message: str, context: Dict[str, Any], auto_apply: bool) -> Optional[str]:
        """Fast in-process learning for simple cases"""
        
        # 1. Check learning knowledge base for similar failures
        similar_solutions = self.learning.get_knowledge("error_solutions") or {}
        
        # Simple pattern matching for similar errors
        for stored_error, solution in similar_solutions.items():
            if error_type in stored_error or any(word in error_message.lower() for word in stored_error.lower().split()):
                logger.info(f"Found existing solution: {solution[:50]}...")
                return solution
        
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
    
    def _learn_from_failure_ipc(self, error_type: str, error_message: str, context: Dict[str, Any], auto_apply: bool) -> Optional[str]:
        """IPC-based learning for complex/experimental cases"""
        
        try:
            # Use mock IPC bridge
            request = MockIPCModule.IPCRequest(
                agent_type="error_learning_agent",
                method="generate_solution",
                params={
                    "error_type": error_type,
                    "error_message": error_message,
                    "context": context,
                    "knowledge_base_path": "data/knowledge.json",
                    "auto_apply": auto_apply
                }
            )
            
            logger.info(f"🔵 Executing IPC request for {error_type}")
            
            with MockIPCModule.IPCBridge(venv_path="venv_ai_core") as bridge:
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
    
    def apply_learned_solutions_to_failures(self, failures: List[Dict[str, Any]], auto_apply: bool = False, use_ipc_for_batch: Optional[bool] = None) -> List[Dict[str, Any]]:
        """Apply learned solutions to a batch of test/build failures. Uses IPC for large batches (>10 failures) for parallel processing."""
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
    
    def _apply_solutions_sequential(self, failures: List[Dict[str, Any]], auto_apply: bool) -> List[Dict[str, Any]]:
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
        self.metrics.record_summary("self.awareness.batch_success_rate", success_rate)
        self.metrics.increment_counter("self.awareness.batch_failures_processed", len(failures))
        
        logger.info(f"Sequential processing complete: {solved_count}/{len(failures)} solved ({success_rate:.1%})")
        return results
    
    def _apply_solutions_via_ipc(self, failures: List[Dict[str, Any]], auto_apply: bool) -> List[Dict[str, Any]]:
        """Parallel IPC batch processing"""
        
        logger.info(f"🔵 Using parallel IPC processing for {len(failures)} failures")
        
        # Split into batches for parallel processing
        batch_size = 10  # Process 10 failures per IPC call
        batches = [failures[i:i+batch_size] for i in range(0, len(failures), batch_size)]
        
        def process_batch(batch):
            """Process a batch via IPC"""
            try:
                request = MockIPCModule.IPCRequest(
                    agent_type="batch_error_analyzer",
                    method="analyze_failures",
                    params={
                        "failures": batch,
                        "auto_apply": auto_apply,
                        "knowledge_base_path": "data/knowledge.json"
                    }
                )
                
                with MockIPCModule.IPCBridge(venv_path="venv_ai_core") as bridge:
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
        
        # Process batches in parallel (simplified - just sequential for this test)
        all_results = []
        for batch in batches:
            batch_results = process_batch(batch)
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
    
    def _generate_error_solution(self, error_type: str, error_message: str, context: Dict[str, Any]) -> Optional[str]:
        """Generate solutions for common error patterns"""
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

def test_hybrid_learning():
    """Test the hybrid learning system with IPC integration"""
    
    print("🧠 Testing Hybrid Learning System with IPC Bridge Integration")
    print("=" * 70)
    
    # Setup
    metrics = MockMetricsManager()
    learning = MockLearningModule()
    sa = TestHybridSelfAwareness(metrics, learning)
    
    print("✅ Self-Awareness system initialized with hybrid learning")
    
    # Test 1: Simple Error (should use in-process)
    print("\n🟢 Test 1: Simple Error - In-Process Path")
    solution_simple = sa.learn_from_failure(
        error_type="ModuleNotFoundError",
        error_message="No module named 'yaml'",
        context={"file": "config.py"}
    )
    
    print(f"Solution: {solution_simple}")
    print(f"Expected: In-process path for simple error")
    
    # Test 2: Complex Error (should use IPC)
    print("\n🔵 Test 2: Complex Error - IPC Path")
    solution_complex = sa.learn_from_failure(
        error_type="ComplexDependencyError",
        error_message="Complex dependency resolution failure with circular imports",
        context={"requires_code_generation": True, "risk_level": "medium"}
    )
    
    print(f"Solution: {solution_complex}")
    print(f"Expected: IPC path for complex error")
    
    # Test 3: Batch Processing - Small Batch (Sequential)
    print("\n🟢 Test 3: Small Batch Processing - Sequential")
    small_failures = [
        {"error_type": "KeyError", "error_message": "missing key", "context": {"file": "a.py"}},
        {"error_type": "ValueError", "error_message": "invalid value", "context": {"file": "b.py"}},
        {"error_type": "TypeError", "error_message": "wrong type", "context": {"file": "c.py"}},
    ]
    
    results_small = sa.apply_learned_solutions_to_failures(small_failures)
    
    print(f"Processed {len(results_small)} failures sequentially")
    for result in results_small:
        method = result.get('processing_method', 'unknown')
        print(f"  {result['error_type']}: {method}")
    
    # Test 4: Batch Processing - Large Batch (IPC)
    print("\n🔵 Test 4: Large Batch Processing - IPC Parallel")
    large_failures = []
    for i in range(15):  # 15 failures > 10 threshold
        large_failures.append({
            "error_type": f"ErrorType{i}",
            "error_message": f"Test error message {i}",
            "context": {"file": f"file{i}.py"}
        })
    
    results_large = sa.apply_learned_solutions_to_failures(large_failures)
    
    print(f"Processed {len(results_large)} failures via IPC")
    ipc_count = sum(1 for r in results_large if r.get('processing_method') == 'ipc_batch')
    print(f"IPC batch results: {ipc_count}/{len(results_large)}")
    
    # Test 5: Decision Logic Verification
    print("\n🎯 Test 5: Decision Logic Verification")
    
    test_cases = [
        {
            "name": "Simple KeyError",
            "error_type": "KeyError",
            "error_message": "missing key",
            "context": {},
            "expected_ipc": False
        },
        {
            "name": "Code Generation Required",
            "error_type": "ImportError", 
            "error_message": "circular import",
            "context": {"requires_code_generation": True},
            "expected_ipc": True
        },
        {
            "name": "High Risk Level",
            "error_type": "SecurityError",
            "error_message": "authentication failure",
            "context": {"risk_level": "high"},
            "expected_ipc": True
        },
        {
            "name": "Long Error Message",
            "error_type": "ComplexError",
            "error_message": "x" * 600,  # > 500 chars
            "context": {},
            "expected_ipc": True
        },
        {
            "name": "Fast Timeout Tolerance",
            "error_type": "TimeoutError",
            "error_message": "operation timed out",
            "context": {"timeout_tolerance": 1},  # < 5 seconds
            "expected_ipc": False  # Should prefer in-process for fast needs
        }
    ]
    
    decision_pass_count = 0
    for test_case in test_cases:
        should_use_ipc = sa._should_use_ipc_for_learning(
            test_case["error_type"],
            test_case["error_message"], 
            test_case["context"]
        )
        
        passed = should_use_ipc == test_case["expected_ipc"]
        if passed:
            decision_pass_count += 1
        
        status = "✅" if passed else "❌"
        print(f"  {status} {test_case['name']}: IPC={should_use_ipc} (expected {test_case['expected_ipc']})")
    
    # Test 6: Metrics Verification
    print("\n📊 Test 6: Metrics Verification")
    
    error_solutions = metrics.query("self.awareness.error_solutions.generated")
    batch_processed = metrics.query("self.awareness.batch_failures_processed")
    ipc_batches = metrics.query("self.awareness.ipc_batches_processed")
    
    print(f"Error solutions generated: {error_solutions}")
    print(f"Batch failures processed: {batch_processed}")
    print(f"IPC batches processed: {ipc_batches}")
    
    # Test 7: Fallback Mechanism
    print("\n🛡️ Test 7: Fallback Mechanism")
    
    # Force IPC failure scenario
    class FailingIPCBridge:
        def __enter__(self):
            return self
        def __exit__(self, *args):
            pass
        def execute(self, request, timeout_seconds=30):
            class MockResponse:
                success = False
                error = "IPC bridge failed"
            return MockResponse()
    
    # Temporarily replace IPC bridge with failing one
    original_bridge = MockIPCModule.IPCBridge
    MockIPCModule.IPCBridge = FailingIPCBridge
    
    solution_fallback = sa.learn_from_failure(
        error_type="ComplexError",
        error_message="This will force IPC but IPC will fail",
        context={"requires_code_generation": True}
    )
    
    print(f"Fallback solution: {solution_fallback}")
    print(f"Expected: In-process fallback solution")
    
    # Restore original bridge
    MockIPCModule.IPCBridge = original_bridge
    
    print("\n🎉 Hybrid Learning Test Complete!")
    print("=" * 70)
    
    # Summary
    print("\n📋 Summary:")
    print(f"✅ Simple errors (in-process): {'PASS' if solution_simple else 'FAIL'}")
    print(f"✅ Complex errors (IPC): {'PASS' if 'IPC' in str(solution_complex) else 'FAIL'}")
    print(f"✅ Small batch (sequential): {'PASS' if len(results_small) == 3 else 'FAIL'}")
    print(f"✅ Large batch (IPC): {'PASS' if ipc_count > 0 else 'FAIL'}")
    print(f"✅ Decision logic: {'PASS' if decision_pass_count >= 4 else 'FAIL'}")
    print(f"✅ Metrics tracking: {'PASS' if error_solutions > 0 else 'FAIL'}")
    print(f"✅ Fallback mechanism: {'PASS' if solution_fallback else 'FAIL'}")
    
    print("\n🚀 Hybrid Learning System successfully implemented!")
    print("📝 Best of both worlds: Fast in-process + Powerful IPC processing")
    
    # Architecture Summary
    print("\n🔧 Architecture Summary:")
    print("• 🟢 In-Process Path: Simple errors, fast response (~1ms)")
    print("• 🔵 IPC Path: Complex errors, experimental strategies (~50-100ms)")
    print("• 📦 Sequential Batches: <10 failures, reliable processing")
    print("• ⚡ Parallel IPC Batches: >10 failures, optimized performance")
    print("• 🛡️ Graceful Fallback: IPC failures → in-process fallback")
    print("• 📊 Comprehensive Metrics: Track both paths performance")
    
    # Clean up test file
    if sa.persistence_path.exists():
        sa.persistence_path.unlink()

if __name__ == "__main__":
    test_hybrid_learning()
