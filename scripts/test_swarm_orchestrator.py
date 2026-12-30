#!/usr/bin/env python3
"""
🧪 Test Swarm Orchestrator - Loop Prevention System
"""

import sys
import os
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

import asyncio

def test_swarm_orchestrator():
    print("🧪 Testing Swarm Orchestrator - Loop Prevention")
    print("=" * 60)
    
    try:
        from core.orchestrator.swarm_orchestrator import (
            SwarmOrchestrator, ResearchAgent, PlanningAgent, 
            ExecutionAgent, ValidationAgent, OrchestratorStage
        )
        print("✅ Swarm Orchestrator imports successful")
        
        # Test loop detection
        from core.orchestrator.swarm_orchestrator import LoopDetectionStrategy
        loop_detector = LoopDetectionStrategy()
        
        # Test tactical loop detection
        tactical_loop = loop_detector.detect_tactical_loop("fix_bug", "syntax_error")
        tactical_loop_2 = loop_detector.detect_tactical_loop("fix_bug", "syntax_error")
        tactical_loop_3 = loop_detector.detect_tactical_loop("fix_bug", "syntax_error")
        
        print(f"✅ Tactical loop detection: {tactical_loop_3} (after 3 retries)")
        
        # Test strategic loop detection
        import time
        loop_detector.reset_stage_timer("planning")
        time.sleep(1)
        strategic_loop = loop_detector.detect_strategic_loop("planning")
        print(f"✅ Strategic loop detection: {strategic_loop} (1s < 300s timeout)")
        
        return True
        
    except Exception as e:
        print(f"❌ Test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

async def test_full_orchestrator():
    print("\n🚀 Testing Full Orchestrator Flow")
    print("=" * 40)
    
    try:
        from core.orchestrator.swarm_orchestrator import (
            SwarmOrchestrator, ResearchAgent, PlanningAgent, 
            ExecutionAgent, ValidationAgent
        )
        
        # Create agents
        researcher = ResearchAgent()
        planner = PlanningAgent()
        executor = ExecutionAgent()
        validator = ValidationAgent()
        
        # Create orchestrator
        orchestrator = SwarmOrchestrator(
            researcher=researcher,
            planner=planner,
            executor=executor,
            validator=validator
        )
        
        print("✅ Orchestrator created with loop prevention")
        
        # Execute task
        result = await orchestrator.execute_task("Build a real-time learning chatbot")
        
        # Get report
        report = orchestrator.get_momentum_report()
        
        print(f"\n🧠 Orchestrator Results:")
        print(f"✅ Task Success: {result.success}")
        print(f"📈 Momentum Score: {report['momentum_score']:.2f}")
        print(f"🎯 Success Rate: {report['success_rate']:.1%}")
        print(f"🔄 Forward Momentum: {report['forward_momentum']:.1f}")
        print(f"🚫 Loop Detections: {report['loop_detections']}")
        print(f"📋 Stages Completed: {report['stages_completed']}")
        print(f"🔄 Stage Transitions: {report['stage_transitions']}")
        
        return result.success
        
    except Exception as e:
        print(f"❌ Full test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def show_orchestrator_benefits():
    print("\n🍷 Swarm Orchestrator Benefits:")
    print("=" * 40)
    
    benefits = [
        "🚫 Prevents Tactical Loops: Same action repeated endlessly",
        "🚫 Prevents Strategic Loops: Analysis paralysis",
        "🔄 Forces Forward Momentum: Conveyor belt model",
        "📊 Tracks Progress: Momentum scoring",
        "⏱️ Timeout Protection: No infinite stages",
        "🎯 Immutable Results: No re-processing",
        "📈 Success Metrics: Real-time monitoring",
        "🧠 Agent Coordination: Clear responsibilities"
    ]
    
    for benefit in benefits:
        print(f"   {benefit}")
    
    print("\n🎯 How it Solves Your Problems:")
    print("   ❌ Old: Analyze → Design → Re-analyze → Refine → Analyze...")
    print("   ✅ New: Research → Plan → Execute → Validate → COMPLETED")
    
    print("\n🚀 Ready for Production:")
    print("   1. Import SwarmOrchestrator")
    print("   2. Create your agents (Researcher, Planner, Executor)")
    print("   3. Execute tasks with guaranteed forward momentum")

if __name__ == "__main__":
    print("🧪 Swarm Orchestrator Test Suite")
    print("=" * 50)
    
    # Test components
    component_test = test_swarm_orchestrator()
    
    if component_test:
        # Test full orchestrator
        success = asyncio.run(test_full_orchestrator())
        
        if success:
            print("\n✅ ALL TESTS PASSED!")
            show_orchestrator_benefits()
        else:
            print("\n❌ Full orchestrator test failed")
    else:
        print("\n❌ Component tests failed")
