#!/usr/bin/env python3
"""
🎯 Confidence Calibration Training Script
Generates realistic training data for better calibration
"""

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from src.core.confidence_calibration import ConfidenceCalibrator, record_task_outcome
import random
from datetime import datetime, timedelta

def generate_realistic_training_data():
    """Generate realistic training scenarios for banking tasks"""
    
    calibrator = ConfidenceCalibrator()
    
    # Realistic banking scenarios with outcomes
    training_scenarios = [
        # Simple tasks (high success rate)
        {
            "request": "Create user account endpoint",
            "raw_confidence": 0.85,
            "actual_success": 0.90,
            "engine": "local",
            "complexity": "low",
            "outcome": "success"
        },
        {
            "request": "Validate user input format",
            "raw_confidence": 0.90,
            "actual_success": 0.95,
            "engine": "local", 
            "complexity": "low",
            "outcome": "success"
        },
        
        # Medium complexity tasks (moderate success rate)
        {
            "request": "Implement JWT authentication",
            "raw_confidence": 0.75,
            "actual_success": 0.70,
            "engine": "verdant",
            "complexity": "medium",
            "outcome": "success"
        },
        {
            "request": "Database migration script",
            "raw_confidence": 0.70,
            "actual_success": 0.60,
            "engine": "local",
            "complexity": "medium", 
            "outcome": "partial"
        },
        
        # Complex tasks (lower success rate)
        {
            "request": "Implement real-time fraud detection",
            "raw_confidence": 0.60,
            "actual_success": 0.40,
            "engine": "verdant",
            "complexity": "high",
            "outcome": "partial"
        },
        {
            "request": "Complete banking system overhaul",
            "raw_confidence": 0.40,
            "actual_success": 0.20,
            "engine": "verdant",
            "complexity": "high",
            "outcome": "failed"
        },
        
        # Security tasks (conservative by nature)
        {
            "request": "Security audit of authentication system",
            "raw_confidence": 0.70,
            "actual_success": 0.65,
            "engine": "local",
            "complexity": "high",
            "outcome": "success"
        },
        {
            "request": "Penetration testing setup",
            "raw_confidence": 0.55,
            "actual_success": 0.45,
            "engine": "verdant",
            "complexity": "high",
            "outcome": "partial"
        }
    ]
    
    print("🎯 Generating realistic training data...")
    
    # Add each scenario to calibrator
    for scenario in training_scenarios:
        calibrator.record_outcome(
            request_pattern=scenario["request"],
            predicted_confidence=scenario["raw_confidence"],
            actual_success=scenario["actual_success"],
            execution_engine=scenario["engine"],
            complexity=scenario["complexity"],
            outcome=scenario["outcome"]
        )
        print(f"✅ Recorded: {scenario['request'][:40]:40} | {scenario['raw_confidence']:.2f} → {scenario['actual_success']:.2f}")
    
    # Add some historical data (simulate past week)
    print("\n📈 Adding historical data...")
    
    for i in range(20):  # 20 historical entries
        # Random but realistic scenarios
        engines = ["local", "verdant", "hybrid"]
        complexities = ["low", "medium", "high"]
        
        scenario = {
            "request": f"Historical task {i+1}",
            "raw_confidence": random.uniform(0.4, 0.9),
            "actual_success": random.uniform(0.3, 0.95),
            "engine": random.choice(engines),
            "complexity": random.choice(complexities),
            "outcome": random.choice(["success", "partial", "failed"])
        }
        
        # Simulate past timestamp
        past_date = datetime.now() - timedelta(days=random.randint(1, 30))
        
        calibrator.record_outcome(
            request_pattern=scenario["request"],
            predicted_confidence=scenario["raw_confidence"],
            actual_success=scenario["actual_success"],
            execution_engine=scenario["engine"],
            complexity=scenario["complexity"],
            outcome=scenario["outcome"]
        )
    
    print(f"📊 Total records: {len(calibrator.calibration_data)}")
    
    # Test improved calibration
    print("\n🎯 Testing improved calibration:")
    test_cases = [
        ("Erstelle User API", 0.8, "verdant", "medium"),
        ("Security Analyse", 0.6, "local", "high"),
        ("Einfache Datenbankabfrage", 0.9, "local", "low"),
        ("Komplexe Banking App", 0.4, "verdant", "high")
    ]
    
    for request, raw_conf, engine, complexity in test_cases:
        calibrated = calibrator.calibrate_confidence(raw_conf, request, engine, complexity)
        print(f"📊 {request[:30]:30} | {raw_conf:.2f} → {calibrated:.2f} ({engine}/{complexity})")
    
    # Show calibration stats
    stats = calibrator.get_calibration_stats()
    print(f"\n📈 Improved Calibration Stats:")
    print(f"  Total Records: {stats['total_records']}")
    print(f"  Avg Deviation: {stats['avg_deviation']:.3f}")
    print(f"  Calibrated Patterns: {stats['calibrated_patterns']}")
    print(f"  Recommendation: {stats['recommendation']}")
    
    # Show improvement potential
    improvement = calibrator.simulate_improvement()
    print(f"\n🚀 Improvement Potential:")
    print(f"  Potential: {improvement.get('improvement_potential', 0):.1%}")
    print(f"  Reason: {improvement.get('reason', 'Unknown')}")

if __name__ == "__main__":
    generate_realistic_training_data()
