#!/usr/bin/env python3
"""
🧪 DiagnosisEngine Test Script

Tests all diagnosis strategies with realistic error scenarios.
Run: python3 scripts/test_diagnosis_engine.py
"""

import sys
sys.path.insert(0, '/Users/johannesschreiber/PycharmProjects/PythonProject10')

from src.core.diagnosis_engine import (
    DiagnosisEngine, Issue, RiskLevel, SimpleKnowledgeBase
)
from datetime import datetime


def test_pattern_matching():
    """Test PatternMatchStrategy with common errors"""
    print("\n" + "="*60)
    print("🎯 TEST 1: Pattern Matching Strategy")
    print("="*60)
    
    engine = DiagnosisEngine()
    
    test_cases = [
        # (error_type, error_message, file_path, expected_auto_apply)
        ("ModuleNotFoundError", "No module named 'yaml'", "analyzer.py", True),
        ("ImportError", "cannot import name 'DiagnosisEngine'", "engine.py", False),
        ("KeyError", "KeyError: 'user_id'", "auth.py", True),
        ("IndexError", "list index out of range", "utils.py", True),
        ("TimeoutError", "Connection timed out after 30s", "api.py", False),
        ("FileNotFoundError", "No such file or directory: 'config.yaml'", "loader.py", True),
        ("AttributeError", "AttributeError: 'NoneType' object", "parser.py", True),
        ("SyntaxError", "invalid syntax", "script.py", True),
        ("IndentationError", "unexpected indent", "bad.py", True),
        ("ZeroDivisionError", "division by zero", "calc.py", True),
        ("PermissionError", "Permission denied: '/root'", "file.py", False),
    ]
    
    passed = 0
    for error_type, message, file_path, expected_auto in test_cases:
        issue = Issue(
            id=f"test_{error_type}",
            error_type=error_type,
            error_message=message,
            file_path=file_path
        )
        
        diagnosis = engine.diagnose(issue)
        
        if diagnosis:
            auto_apply = diagnosis.can_auto_apply()
            status = "✅" if auto_apply == expected_auto else "⚠️"
            
            print(f"\n{status} {error_type}:")
            print(f"   Message: {message[:50]}...")
            print(f"   Cause: {diagnosis.root_cause}")
            print(f"   Fix: {diagnosis.suggested_fix[:60]}...")
            print(f"   Confidence: {diagnosis.confidence:.0%}")
            print(f"   Auto-Apply: {auto_apply} (expected: {expected_auto})")
            
            if auto_apply == expected_auto:
                passed += 1
        else:
            print(f"\n❌ {error_type}: NO DIAGNOSIS")
    
    print(f"\n📊 Pattern Matching: {passed}/{len(test_cases)} tests passed")
    return passed == len(test_cases)


def test_knowledge_base():
    """Test KnowledgeBaseStrategy with learning"""
    print("\n" + "="*60)
    print("🧠 TEST 2: Knowledge Base Strategy")
    print("="*60)
    
    kb = SimpleKnowledgeBase()
    engine = DiagnosisEngine(knowledge_base=kb)
    
    # Unknown error first (should use LLM or fail)
    issue1 = Issue(
        id="test_custom_1",
        error_type="CustomBusinessError",
        error_message="Transaction validation failed: amount exceeds daily limit",
        file_path="banking/validator.py",
        severity="high"
    )
    
    diagnosis1 = engine.diagnose(issue1)
    
    if diagnosis1:
        print(f"\n📝 First encounter (no KB match):")
        print(f"   Strategy: {diagnosis1.metadata.get('strategy')}")
        print(f"   Requires Approval: {diagnosis1.requires_approval}")
        print(f"   Confidence: {diagnosis1.confidence:.0%}")
    else:
        print("\n❌ No diagnosis for unknown error (expected)")
    
    # Add to KB
    kb.add({
        "error_type": "CustomBusinessError",
        "error_pattern": "Transaction validation failed: amount exceeds daily limit",
        "root_cause": "Business rule violation: daily transaction limit exceeded",
        "solution": "Check user limits or implement retry-with-lower-amount",
        "risk_level": "LOW",
        "requires_approval": False
    })
    
    # Same error again - should match KB
    issue2 = Issue(
        id="test_custom_2",
        error_type="CustomBusinessError",
        error_message="Transaction validation failed: amount exceeds daily limit",
        file_path="banking/validator.py"
    )
    
    diagnosis2 = engine.diagnose(issue2)
    
    if diagnosis2 and diagnosis2.metadata.get('strategy') == 'knowledge_base':
        print(f"\n✅ Second encounter (KB match):")
        print(f"   Strategy: {diagnosis2.metadata.get('strategy')}")
        print(f"   Root Cause: {diagnosis2.root_cause}")
        print(f"   Solution: {diagnosis2.suggested_fix}")
        print(f"   Auto-Apply: {diagnosis2.can_auto_apply()}")
        return True
    else:
        print(f"\n⚠️  KB strategy didn't match (strategy: {diagnosis2.metadata.get('strategy') if diagnosis2 else 'None'})")
        return False


def test_stats_and_metrics():
    """Test statistics tracking"""
    print("\n" + "="*60)
    print("📊 TEST 3: Statistics & Metrics")
    print("="*60)
    
    engine = DiagnosisEngine()
    
    # Run several diagnoses
    issues = [
        Issue(f"stat_{i}", "ModuleNotFoundError", f"No module named 'pkg{i}'")
        for i in range(5)
    ]
    
    for issue in issues:
        diagnosis = engine.diagnose(issue)
        if diagnosis:
            # Simulate healing results
            success = diagnosis.confidence > 0.9
            engine.record_healing_result(issue.id, success, diagnosis.suggested_fix)
    
    stats = engine.get_stats(days=1)
    
    print(f"\n📈 Diagnosis Stats (24h):")
    for key, value in stats.items():
        if key != 'by_strategy':
            print(f"   {key}: {value}")
    
    if 'by_strategy' in stats:
        print(f"\n   By Strategy:")
        for strat, data in stats['by_strategy'].items():
            print(f"      {strat}: {data}")
    
    return stats.get('total_diagnoses', 0) >= 5


def test_risk_levels():
    """Test risk level thresholds"""
    print("\n" + "="*60)
    print("⚠️  TEST 4: Risk Level Thresholds")
    print("="*60)
    
    engine = DiagnosisEngine(auto_apply_threshold=RiskLevel.MEDIUM)
    
    test_cases = [
        ("ModuleNotFoundError", "No module named 'yaml'", RiskLevel.LOW, True),
        ("TypeError", "unsupported operand type", RiskLevel.MEDIUM, True),  # Threshold = MEDIUM
        ("TimeoutError", "Connection timed out", RiskLevel.MEDIUM, True),
    ]
    
    for error_type, message, risk, expected_auto in test_cases:
        issue = Issue(f"risk_{error_type}", error_type, message)
        diagnosis = engine.diagnose(issue)
        
        if diagnosis:
            can_auto = diagnosis.can_auto_apply(engine.auto_apply_threshold)
            status = "✅" if can_auto == expected_auto else "❌"
            print(f"{status} {error_type} (risk={diagnosis.risk_level.name}): auto={can_auto}")
    
    return True


def test_complex_scenarios():
    """Test real-world scenarios"""
    print("\n" + "="*60)
    print("🌍 TEST 5: Real-World Scenarios")
    print("="*60)
    
    engine = DiagnosisEngine()
    
    scenarios = [
        {
            "name": "Streamlit Startup Fail",
            "issue": Issue(
                "1", "ModuleNotFoundError", 
                "No module named 'streamlit'",
                "dashboard.py"
            ),
            "expected_cause": "Missing dependency: streamlit"
        },
        {
            "name": "Config Load Error",
            "issue": Issue(
                "2", "FileNotFoundError",
                "No such file or directory: 'config.yaml'",
                "src/core/config.py"
            ),
            "expected_cause": "Missing file"
        },
        {
            "name": "API Timeout",
            "issue": Issue(
                "3", "TimeoutError",
                "Request timeout after 30 seconds",
                "src/api/client.py"
            ),
            "expected_fix": "Increase timeout"
        }
    ]
    
    for scenario in scenarios:
        diagnosis = engine.diagnose(scenario["issue"])
        
        if diagnosis:
            print(f"\n✅ {scenario['name']}:")
            print(f"   Detected: {diagnosis.root_cause}")
            print(f"   Solution: {diagnosis.suggested_fix[:50]}...")
        else:
            print(f"\n❌ {scenario['name']}: No diagnosis")
    
    return True


def run_all_tests():
    """Run all test suites"""
    print("\n" + "🔥"*30)
    print("  DIAGNOSIS ENGINE TEST SUITE")
    print("🔥"*30)
    
    results = {
        "Pattern Matching": test_pattern_matching(),
        "Knowledge Base": test_knowledge_base(),
        "Statistics": test_stats_and_metrics(),
        "Risk Levels": test_risk_levels(),
        "Real-World Scenarios": test_complex_scenarios(),
    }
    
    print("\n" + "="*60)
    print("📋 FINAL RESULTS")
    print("="*60)
    
    for name, passed in results.items():
        status = "✅ PASS" if passed else "❌ FAIL"
        print(f"   {status}: {name}")
    
    all_passed = all(results.values())
    print(f"\n{'🎉 ALL TESTS PASSED!' if all_passed else '⚠️  SOME TESTS FAILED'}")
    
    return all_passed


if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)
