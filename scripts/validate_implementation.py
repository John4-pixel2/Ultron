#!/usr/bin/env python3
"""
Unit-Proof Validation: Testing core functionality
Beweis: Alle implementierten Features funktionieren technisch korrekt
"""

import json
import sys
import time
from pathlib import Path
from typing import Dict, Any, List
from dataclasses import dataclass

# Add src to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

# Mock dependencies for testing
class MockMetricsManager:
    def __init__(self):
        self.metrics = {}
        self.events = []
    
    def register_metric(self, name, description, metric_type):
        self.metrics[name] = {"description": description, "type": metric_type, "value": 0}
    
    def record_gauge(self, name, value):
        if name in self.metrics:
            self.metrics[name]["value"] = value
    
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

# Import the actual classes we're testing
try:
    from core.self_awareness import SelfAwareness
    from scripts.experimental_runner import ExperimentalRunner, SuccessCriteria
except ImportError as e:
    print(f"❌ Import error: {e}")
    sys.exit(1)

def test_confidence_calibration():
    """Beweis: Calibration-Metriken sind aussagekräftig"""
    print("🧠 Testing Confidence Calibration...")
    
    # Setup
    metrics = MockMetricsManager()
    learning = MockLearningModule()
    sa = SelfAwareness(metrics, learning)
    
    # Simuliere über-optimistischen Agent
    metrics.record_gauge("ci_agent.confidence", 0.9)  # Erwartet: 90% Erfolg
    metrics.record_event("ci_agent.success", {"result": False})  # Tatsächlich: Fail
    
    # Füge einige Reflections hinzu für die Analyse
    from core.self_awareness import SelfReflection
    from datetime import datetime
    
    # High confidence failures (overconfident)
    for i in range(5):
        reflection = SelfReflection(
            insight=f"Failed prediction {i}",
            impact=0.2,  # Low impact = failure
            confidence=0.9,  # High confidence
            metadata={"agent": "ci_agent"}
        )
        sa.reflections.append(reflection)
    
    # Get confidence report
    report = sa.get_agent_confidence_report("ci_agent", days=7)
    
    # Beweis-Kriterien
    calibration = report["metrics"]["confidence_calibration"]
    recommendations = report["actions"]
    
    assert calibration < 1.0, f"Calibration should detect overconfidence, got {calibration}"
    print(f"✅ Calibration detected overconfidence: {calibration:.2f}")
    
    assert any("adjust_thresholds" in rec for rec in recommendations), "Should recommend threshold adjustment"
    print("✅ Recommendations include threshold adjustment")
    
    assert report["assessment"]["calibration_status"] == "needs_adjustment", "Should flag as needs adjustment"
    print("✅ Calibration status correctly identified")
    
    print("✅ Confidence Calibration Test PASSED")
    return True

def test_architecture_impact_detection():
    """Beweis: Impact-Report findet reale Abhängigkeiten"""
    print("🏗️ Testing Architecture Impact Detection...")
    
    # Setup
    metrics = MockMetricsManager()
    learning = MockLearningModule()
    sa = SelfAwareness(metrics, learning)
    
    # Get architecture impact report for a component
    report = sa.get_architecture_impact_report(component="self_awareness", timeframe_days=7)
    
    # Beweis-Kriterien
    dependencies = report["dependencies"]
    impact_analysis = report["impact_analysis"]
    
    assert dependencies["count"] > 0, "Should detect dependencies"
    print(f"✅ Detected {dependencies['count']} dependencies")
    
    assert len(impact_analysis["affected_components"]) > 0, "Should identify affected components"
    print(f"✅ Identified {len(impact_analysis['affected_components'])} affected components")
    
    assert impact_analysis["risk_score"] > 0, "Should calculate realistic risk score"
    print(f"✅ Realistic risk assessment: {impact_analysis['risk_score']:.2f}")
    
    assert len(report["recommendations"]) > 0, "Should generate recommendations"
    print(f"✅ Generated {len(report['recommendations'])} recommendations")
    
    # Check for specific expected dependencies
    direct_deps = dependencies["direct"]
    assert any("metrics" in dep.lower() or "learning" in dep.lower() for dep in direct_deps), "Should detect metrics/learning deps"
    print("✅ Detected expected dependencies (metrics, learning)")
    
    print("✅ Architecture Impact Detection Test PASSED")
    return True

def test_experimental_rollback():
    """Beweis: Rollback funktioniert bei Failure"""
    print("🧪 Testing Experimental Rollback...")
    
    # Setup
    runner = ExperimentalRunner(Path("."))
    
    # Experiment, das garantiert scheitert
    def failing_function():
        raise ZeroDivisionError("Division by zero in experiment")
    
    result = runner.run_experiment(
        experiment_name="guaranteed_failure",
        test_function=failing_function,
        success_criteria=SuccessCriteria(thresholds={"must_succeed": True}),
        rollback_on_failure=True
    )
    
    # Beweis-Kriterien
    assert result.success is False, "Should detect failure"
    print("✅ Detected experiment failure")
    
    assert result.rollback_performed is True, "Should perform rollback"
    print("✅ Performed automatic rollback")
    
    assert "ZeroDivisionError" in str(result.reason) or "ZeroDivisionError" in str(result.reason), "Should capture error type"
    print("✅ Captured error information")
    
    assert result.execution_time > 0, "Should measure execution time"
    print(f"✅ Measured execution time: {result.execution_time:.3f}s")
    
    # Check that snapshot was created
    assert result.snapshot_before is not None, "Should create before snapshot"
    assert result.snapshot_before.get("id") is not None, "Snapshot should have ID"
    print("✅ Created system snapshot before experiment")
    
    print("✅ Experimental Rollback Test PASSED")
    return True

def test_hybrid_learning_decision_logic():
    """Beweis: Hybrid Learning wählt richtigen Pfad"""
    print("🔀 Testing Hybrid Learning Decision Logic...")
    
    # Setup
    metrics = MockMetricsManager()
    learning = MockLearningModule()
    sa = SelfAwareness(metrics, learning)
    
    # Test Case 1: Simple error → In-Process
    should_use_ipc = sa._should_use_ipc_for_learning(
        error_type="KeyError",
        error_message="missing key",
        context={"timeout_tolerance": 1}  # Fast need
    )
    
    assert should_use_ipc is False, "Simple error should use in-process"
    print("✅ Simple error routed to in-process")
    
    # Test Case 2: Complex error → IPC
    should_use_ipc = sa._should_use_ipc_for_learning(
        error_type="ComplexError",
        error_message="x" * 600,  # Long message
        context={"requires_code_generation": True}
    )
    
    assert should_use_ipc is True, "Complex error should use IPC"
    print("✅ Complex error routed to IPC")
    
    # Test Case 3: High risk → IPC
    should_use_ipc = sa._should_use_ipc_for_learning(
        error_type="SecurityError",
        error_message="authentication failure",
        context={"risk_level": "high"}
    )
    
    assert should_use_ipc is True, "High risk error should use IPC"
    print("✅ High risk error routed to IPC")
    
    print("✅ Hybrid Learning Decision Logic Test PASSED")
    return True

def run_all_unit_tests():
    """Führe alle Unit-Proof Tests durch"""
    print("🔍 Starting Unit-Proof Validation")
    print("=" * 50)
    
    tests = [
        ("Confidence Calibration", test_confidence_calibration),
        ("Architecture Impact Detection", test_architecture_impact_detection),
        ("Experimental Rollback", test_experimental_rollback),
        ("Hybrid Learning Decision Logic", test_hybrid_learning_decision_logic),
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
    
    print(f"\n{'='*50}")
    print(f"📊 Unit-Proof Results: {passed}/{total} tests passed")
    print(f"   Success Rate: {(passed/total)*100:.1f}%")
    
    if passed == total:
        print("🎉 All Unit-Proof tests PASSED!")
        return True
    else:
        print("⚠️ Some Unit-Proof tests FAILED!")
        return False

if __name__ == "__main__":
    success = run_all_unit_tests()
    sys.exit(0 if success else 1)
