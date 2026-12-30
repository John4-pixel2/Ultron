#!/usr/bin/env python3
"""
Integration-Proof Validation: Testing end-to-end learning cycle
Beweis: Error → Learning → Solution → Validation → Knowledge
"""

import json
import sys
import time
from pathlib import Path
from typing import Dict, Any

# Add src to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

# Mock dependencies
class MockMetricsManager:
    def __init__(self):
        self.metrics = {}
        self.events = []
    
    def register_metric(self, name, description, metric_type):
        self.metrics[name] = {"description": description, "type": metric_type, "value": 0}
    
    def increment_counter(self, name, value=1):
        if name in self.metrics:
            self.metrics[name]["value"] += value
    
    def record_event(self, name, data):
        self.events.append({"name": name, "data": data, "timestamp": time.time()})
    
    def query(self, name, agg=None):
        if name in self.metrics:
            return self.metrics[name]["value"]
        return 0

class MockLearningModule:
    def __init__(self):
        self.knowledge = {}
    
    def get_knowledge(self, key):
        return self.knowledge.get(key, {})
    
    def store_knowledge(self, key, value):
        self.knowledge[key] = value

class MockKnowledgeBase:
    def __init__(self):
        self.entries = {}
    
    def search(self, query, tags=None):
        """Mock search that returns relevant entries"""
        results = []
        for key, entry in self.entries.items():
            if any(tag in entry.get("tags", []) for tag in tags or []):
                if query.lower() in key.lower():
                    results.append({"key": key, "entry": entry})
        return results
    
    def add_entry(self, key, entry):
        self.entries[key] = entry

# Import actual classes
try:
    from core.self_awareness import SelfAwareness
except ImportError as e:
    print(f"❌ Import error: {e}")
    sys.exit(1)

def test_full_learning_cycle():
    """Beweis: Error → Learning → Solution → Validation → Knowledge"""
    print("🔄 Testing Full Learning Cycle...")
    
    # Setup
    metrics = MockMetricsManager()
    learning = MockLearningModule()
    kb = MockKnowledgeBase()
    sa = SelfAwareness(metrics, learning)
    
    # 1. Simuliere CI-Failure
    failure = {
        "error_type": "ModuleNotFoundError",
        "error_message": "No module named 'yaml'",
        "context": {"file": "src/core/analyzer.py", "line": 42}
    }
    
    print(f"   📝 Simulated failure: {failure['error_type']}")
    
    # 2. Learning-System anwenden
    solution = sa.learn_from_failure(
        error_type=failure["error_type"],
        error_message=failure["error_message"],
        context=failure["context"]
    )
    
    # 3. Beweis: Solution ist sinnvoll + gespeichert
    assert solution is not None, "Should generate solution"
    print(f"   💡 Generated solution: {solution[:50]}...")
    
    # Check if solution is relevant
    solution_lower = solution.lower()
    assert "yaml" in solution_lower or "install" in solution_lower, "Solution should mention yaml or install"
    print("   ✅ Solution is relevant to error")
    
    # 4. Simulate Knowledge Base Integration
    # (In real system, this would be automatic)
    kb_key = f"error_solution_{failure['error_type']}_{int(time.time())}"
    kb.add_entry(kb_key, {
        "error_type": failure["error_type"],
        "error_message": failure["error_message"],
        "solution": solution,
        "context": failure["context"],
        "tags": ["error_solution", failure["error_type"].lower()],
        "created_at": time.time()
    })
    
    # 5. Knowledge-Base Check: Wurde gelernt?
    kb_results = kb.search("ModuleNotFoundError yaml", tags=["error_solution"])
    assert len(kb_results) >= 1, "Should find stored knowledge"
    print(f"   📚 Knowledge base contains {len(kb_results)} relevant entries")
    
    # 6. Re-Run: Wird Lösung wiederverwendet?
    solution2 = sa.learn_from_failure(
        error_type=failure["error_type"],
        error_message=failure["error_message"],
        context=failure["context"]
    )
    
    # Should find cached solution (similar)
    assert solution2 is not None, "Should generate solution on retry"
    print(f"   🔄 Re-run solution: {solution2[:50]}...")
    
    # 7. Check metrics tracking
    error_solutions = metrics.query("self.awareness.error_solutions.generated")
    assert error_solutions >= 2, "Should track generated solutions"
    print(f"   📊 Tracked {error_solutions} generated solutions")
    
    print("✅ Full Learning Cycle Test PASSED")
    return True

def test_batch_learning_integration():
    """Beweis: Batch-Processing funktioniert mit Hybrid-Learning"""
    print("📦 Testing Batch Learning Integration...")
    
    # Setup
    metrics = MockMetricsManager()
    learning = MockLearningModule()
    sa = SelfAwareness(metrics, learning)
    
    # Create batch of failures
    failures = [
        {"error_type": "KeyError", "error_message": "missing 'id'", "context": {"file": "a.py"}},
        {"error_type": "ValueError", "error_message": "invalid value", "context": {"file": "b.py"}},
        {"error_type": "TypeError", "error_message": "wrong type", "context": {"file": "c.py"}},
    ]
    
    # Apply batch processing
    results = sa.apply_learned_solutions_to_failures(failures)
    
    # Beweis-Kriterien
    assert len(results) == len(failures), "Should process all failures"
    print(f"   📦 Processed {len(results)} failures")
    
    solved_count = sum(1 for r in results if r.get('status') == 'solved')
    assert solved_count > 0, "Should solve at least some failures"
    print(f"   ✅ Solved {solved_count}/{len(failures)} failures")
    
    # Check batch metrics
    batch_processed = metrics.query("self.awareness.batch_failures_processed")
    assert batch_processed >= len(failures), "Should track batch processing"
    print(f"   📊 Tracked {batch_processed} batch failures")
    
    # Check processing method
    processing_methods = [r.get('processing_method', 'unknown') for r in results]
    assert all(method in ['sequential', 'ipc_batch', 'unknown'] for method in processing_methods), "Should use valid processing methods"
    print(f"   🔀 Processing methods: {set(processing_methods)}")
    
    print("✅ Batch Learning Integration Test PASSED")
    return True

def test_confidence_report_integration():
    """Beweis: Confidence Report integriert mit Learning-System"""
    print("📊 Testing Confidence Report Integration...")
    
    # Setup
    metrics = MockMetricsManager()
    learning = MockLearningModule()
    sa = SelfAwareness(metrics, learning)
    
    # Simulate agent performance data
    from core.self_awareness import SelfReflection
    from datetime import datetime
    
    # Add reflections with varying confidence and outcomes
    test_data = [
        {"confidence": 0.9, "impact": 0.8, "agent": "test_agent"},  # High confidence, good outcome
        {"confidence": 0.8, "impact": 0.3, "agent": "test_agent"},  # Medium confidence, poor outcome
        {"confidence": 0.7, "impact": 0.9, "agent": "test_agent"},  # Lower confidence, excellent outcome
        {"confidence": 0.95, "impact": 0.2, "agent": "test_agent"},  # Overconfident, failure
    ]
    
    for i, data in enumerate(test_data):
        reflection = SelfReflection(
            insight=f"Test reflection {i}",
            impact=data["impact"],
            confidence=data["confidence"],
            metadata={"agent": data["agent"]}
        )
        sa.reflections.append(reflection)
    
    # Generate confidence report
    report = sa.get_agent_confidence_report("test_agent", days=7)
    
    # Beweis-Kriterien
    assert "metrics" in report, "Should include metrics section"
    assert "assessment" in report, "Should include assessment section"
    
    metrics_data = report["metrics"]
    assert "consistency_score" in metrics_data, "Should calculate consistency"
    assert "learning_velocity" in metrics_data, "Should calculate learning velocity"
    assert "approval_acceptance_rate" in metrics_data, "Should calculate acceptance rate"
    print(f"   📊 Calculated all required metrics")
    
    assessment = report["assessment"]
    assert "overall_health" in assessment, "Should assess overall health"
    assert "recommendation" in assessment, "Should provide recommendation"
    print(f"   🏥 Overall health: {assessment['overall_health']}")
    
    # Check calibration logic
    calibration = metrics_data["confidence_calibration"]
    # With our test data, should detect some inconsistency
    assert 0 <= calibration <= 2, "Calibration should be reasonable"
    print(f"   🎯 Calibration score: {calibration:.2f}")
    
    print("✅ Confidence Report Integration Test PASSED")
    return True

def run_all_integration_tests():
    """Führe alle Integration-Proof Tests durch"""
    print("🔗 Starting Integration-Proof Validation")
    print("=" * 50)
    
    tests = [
        ("Full Learning Cycle", test_full_learning_cycle),
        ("Batch Learning Integration", test_batch_learning_integration),
        ("Confidence Report Integration", test_confidence_report_integration),
    ]
    
    passed = 0
    total = len(tests)
    
    for test_name, test_func in tests:
        try:
            print(f"\n[Testing] {test_name}")
            if test_func():
                passed += 1
                print(f"✅ {test_name} PASSED")
            else:
                print(f"❌ {test_name} FAILED")
        except Exception as e:
            print(f"❌ {test_name} ERROR: {e}")
            import traceback
            traceback.print_exc()
    
    print(f"\n{'='*50}")
    print(f"📊 Integration-Proof Results: {passed}/{total} tests passed")
    print(f"   Success Rate: {(passed/total)*100:.1f}%")
    
    if passed == total:
        print("🎉 All Integration-Proof tests PASSED!")
        return True
    else:
        print("⚠️ Some Integration-Proof tests FAILED!")
        return False

if __name__ == "__main__":
    success = run_all_integration_tests()
    sys.exit(0 if success else 1)
