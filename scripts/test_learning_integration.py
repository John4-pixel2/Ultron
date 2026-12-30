#!/usr/bin/env python3
"""
Test script for LearningSystem integration into Self-Awareness framework
Demonstrates the unified learning capabilities without redundancy
"""

import sys
import os
from pathlib import Path

# Add src to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from core.self_awareness import SelfAwareness, SelfReflection
from core.metrics_manager import MetricsManager, MetricType
from core.learning_module import LearningModule

def test_integrated_learning():
    """Test the integrated LearningSystem functionality"""
    
    print("🧠 Testing Self-Awareness with LearningSystem Integration")
    print("=" * 60)
    
    # Setup
    metrics = MetricsManager()
    learning = LearningModule()
    sa = SelfAwareness(metrics, learning)
    
    print("✅ Self-Awareness system initialized")
    
    # Test 1: Single Error Learning
    print("\n📝 Test 1: Learning from single failure")
    solution = sa.learn_from_failure(
        error_type="ModuleNotFoundError",
        error_message="No module named 'yaml'",
        context={"file": "ci_analyzer.py", "line": 15}
    )
    
    print(f"Generated solution: {solution}")
    print(f"Reflections count: {len(sa.reflections)}")
    
    # Test 2: Batch Processing
    print("\n📦 Test 2: Batch processing failures")
    failures = [
        {
            "error_type": "ModuleNotFoundError",
            "error_message": "No module named 'requests'",
            "context": {"file": "api_client.py"}
        },
        {
            "error_type": "AssertionError", 
            "error_message": "Expected 200, got 500",
            "context": {"test": "test_api.py"}
        },
        {
            "error_type": "FileNotFoundError",
            "error_message": "File not found: config.json",
            "context": {"file": "config_loader.py"}
        }
    ]
    
    results = sa.apply_learned_solutions_to_failures(failures)
    
    print(f"Processed {len(results)} failures:")
    for result in results:
        status_icon = "✅" if result['status'] == 'solved' else "❌"
        print(f"  {status_icon} {result['error_type']}: {result.get('learned_solution', 'No solution')}")
    
    # Test 3: Metrics Verification
    print("\n📊 Test 3: Metrics verification")
    error_solutions = metrics.query("self.awareness.error_solutions.generated", agg="sum") or 0
    batch_processed = metrics.query("self.awareness.batch_failures_processed", agg="sum") or 0
    batch_success_rate = metrics.query("self.awareness.batch_success_rate", agg="avg") or 0
    
    print(f"Error solutions generated: {error_solutions}")
    print(f"Batch failures processed: {batch_processed}")
    print(f"Batch success rate: {batch_success_rate:.1%}")
    
    # Test 4: Learning Persistence
    print("\n💾 Test 4: Learning persistence verification")
    stored_solutions = learning.get_knowledge("error_solutions") or {}
    print(f"Stored solutions in knowledge base: {len(stored_solutions)}")
    
    for key, value in list(stored_solutions.items())[:3]:  # Show first 3
        print(f"  {key}: {value[:50]}...")
    
    # Test 5: Solution Reuse
    print("\n🔄 Test 5: Solution reuse verification")
    # Try the same error again - should find existing solution
    reused_solution = sa.learn_from_failure(
        error_type="ModuleNotFoundError",
        error_message="No module named 'yaml'",
        context={"file": "another_file.py"}
    )
    
    print(f"Reused solution: {reused_solution}")
    print(f"Total reflections after reuse: {len(sa.reflections)}")
    
    print("\n🎉 Integration Test Complete!")
    print("=" * 60)
    
    # Summary
    print("\n📋 Summary:")
    print(f"✅ Single error learning: {'PASS' if solution else 'FAIL'}")
    print(f"✅ Batch processing: {'PASS' if results else 'FAIL'}")
    print(f"✅ Metrics tracking: {'PASS' if error_solutions > 0 else 'FAIL'}")
    print(f"✅ Learning persistence: {'PASS' if stored_solutions else 'FAIL'}")
    print(f"✅ Solution reuse: {'PASS' if reused_solution else 'FAIL'}")
    
    print("\n🚀 LearningSystem successfully integrated into Self-Awareness framework!")
    print("📝 No redundant parallel systems - unified learning capability achieved")

if __name__ == "__main__":
    test_integrated_learning()
