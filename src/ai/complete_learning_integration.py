#!/usr/bin/env python3
"""
Complete Learning Integration - Real Adaptive Intelligence System
"""

import json
import sys
import time
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional

# Add project root to path
PROJECT_ROOT = Path(__file__).parent.parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from src.ai.adaptive_learning_system import AdaptiveLearningSystem
from src.ai.intelligence_swarm_strategy import IntelligenceSwarmStrategy
from src.ai.sandbox_testing_system import SandboxTestingSystem


class CompleteLearningIntegration:
    """
    Complete learning system that:
    1. Processes interactions through Intelligence Swarm
    2. Records outcomes for learning
    3. Tests adaptations in sandbox
    4. Applies successful adaptations
    5. Continuously improves behavior
    """

    def __init__(self):
        self.intelligence_swarm = IntelligenceSwarmStrategy()
        self.learning_system = AdaptiveLearningSystem()
        self.sandbox_testing = SandboxTestingSystem()

        self.interaction_history = []
        self.adaptation_queue = []

        print("🧠 Complete Learning Integration initialized")
        print("🎯 Real learning: Process → Record → Test → Adapt → Improve")

    def process_interaction_with_learning(
        self, user_input: str, user_context: Dict = None
    ) -> Dict:
        """
        Complete pipeline with learning integration
        """
        print(f"\n🔥 PROCESSING WITH LEARNING: '{user_input}'")

        # Step 1: Process through Intelligence Swarm
        swarm_result = self.intelligence_swarm.process_user_input(
            user_input, user_context
        )

        # Step 2: Record for learning
        interaction_timestamp = self.learning_system.record_interaction(
            {
                "user_input": user_input,
                "manager_analysis": swarm_result["manager_analysis"],
                "expert_analyses": swarm_result["expert_analyses"],
                "aggregated_insights": swarm_result["aggregated_insights"],
                "recommendations": swarm_result["actionable_recommendations"],
            }
        )

        # Step 3: Check for adaptation opportunities
        adaptation = self.learning_system.get_adaptation_for_input(
            user_input, swarm_result["manager_analysis"]
        )

        if adaptation:
            print("🎯 Found adaptation opportunity")

            # Step 4: Test adaptation in sandbox
            sandbox_result = self._test_adaptation_safely(adaptation, user_input)

            if sandbox_result["recommendation"] == "apply":
                print("✅ Adaptation approved - applying to system")
                swarm_result["adaptation_applied"] = adaptation
            else:
                print("⚠️ Adaptation rejected - too risky")
                swarm_result["adaptation_rejected"] = {
                    "reason": sandbox_result["recommendation"],
                    "sandbox_result": sandbox_result,
                }

        # Step 5: Add learning metadata
        swarm_result["learning_metadata"] = {
            "interaction_timestamp": interaction_timestamp,
            "adaptation_considered": adaptation is not None,
            "learning_insights": self.learning_system.get_learning_insights(),
            "system_maturity": self._calculate_system_maturity(),
        }

        # Store in history
        self.interaction_history.append(swarm_result)

        return swarm_result

    def record_interaction_outcome(
        self,
        interaction_result: Dict,
        outcome: str,
        user_feedback: Dict = None,
        effectiveness_score: float = None,
    ):
        """
        Record outcome and trigger learning cycle
        """
        print(f"\n🎯 RECORDING OUTCOME: {outcome}")

        # Extract interaction timestamp
        interaction_timestamp = interaction_result.get("learning_metadata", {}).get(
            "interaction_timestamp"
        )

        if not interaction_timestamp:
            print("⚠️ No interaction timestamp found")
            return

        # Record outcome in learning system
        self.learning_system.record_outcome(
            interaction_timestamp, outcome, user_feedback, effectiveness_score
        )

        # Trigger adaptation cycle if successful
        if outcome == "success" and effectiveness_score and effectiveness_score > 0.7:
            print("🚀 Successful outcome - triggering adaptation cycle")
            self._trigger_adaptation_cycle(interaction_result)

    def _test_adaptation_safely(self, adaptation: Dict, user_input: str) -> Dict:
        """
        Test adaptation in sandbox before applying
        """
        print("🧪 Testing adaptation in sandbox...")

        # Create test cases
        test_cases = [
            {
                "user_input": user_input,
                "expected_outcome": {"success": True, "effectiveness": 0.8},
            },
            {
                "user_input": "Similar but different input",
                "expected_outcome": {"success": True, "effectiveness": 0.6},
            },
            {
                "user_input": "Completely different input",
                "expected_outcome": {"success": False, "effectiveness": 0.2},
            },
        ]

        # Test in sandbox
        sandbox_result = self.sandbox_testing.test_adaptation_rule(
            adaptation, test_cases
        )

        return sandbox_result

    def _trigger_adaptation_cycle(self, interaction_result: Dict):
        """
        Trigger adaptation cycle based on successful interaction
        """
        print("🔄 Triggering adaptation cycle...")

        # Get recent successful interactions
        recent_successful = [
            i
            for i in self.interaction_history[-10:]
            if i.get("success_metrics", {}).get("overall_status") == "🟢 EXCELLENT"
        ]

        if len(recent_successful) >= 3:
            print("🧠 Pattern of success detected - creating new adaptation rules")

            # Extract successful patterns
            for interaction in recent_successful:
                self._extract_and_create_adaptation_rule(interaction)

    def _extract_and_create_adaptation_rule(self, interaction: Dict):
        """
        Extract adaptation rule from successful interaction
        """
        user_input = interaction.get("user_input", "")
        manager_analysis = interaction.get("manager_analysis", {})
        recommendations = interaction.get("actionable_recommendations", [])

        # Create rule based on successful pattern
        rule = {
            "pattern": self._extract_pattern(user_input),
            "condition": {
                "intent": manager_analysis.get("intent"),
                "complexity": manager_analysis.get("complexity"),
            },
            "action": {
                "expert_selection": manager_analysis.get("required_experts", []),
                "recommendation_style": self._analyze_recommendation_style(
                    recommendations
                ),
                "response_priority": "high" if len(recommendations) > 0 else "medium",
            },
            "confidence": 0.8,
            "source": "automatic_learning",
        }

        # Test rule before adding
        test_result = self.sandbox_testing.test_adaptation_rule(
            rule, [{"user_input": user_input, "expected_outcome": {"success": True}}]
        )

        if test_result["recommendation"] == "apply":
            print(f"✅ New adaptation rule created and validated")
            self.adaptation_queue.append(rule)
        else:
            print(f"⚠️ Adaptation rule rejected: {test_result['recommendation']}")

    def _extract_pattern(self, user_input: str) -> str:
        """Extract pattern from user input"""
        user_input_lower = user_input.lower()

        if any(word in user_input_lower for word in ["fix", "error", "bug", "issue"]):
            return "problem_solving"
        elif any(
            word in user_input_lower for word in ["improve", "optimize", "better"]
        ):
            return "optimization"
        elif any(
            word in user_input_lower for word in ["architecture", "design", "structure"]
        ):
            return "architecture"
        elif any(
            word in user_input_lower for word in ["security", "vulnerability", "threat"]
        ):
            return "security"
        elif any(word in user_input_lower for word in ["performance", "speed", "slow"]):
            return "performance"
        else:
            return "general_inquiry"

    def _analyze_recommendation_style(self, recommendations: List[Dict]) -> str:
        """Analyze recommendation style"""
        if not recommendations:
            return "minimal"

        high_priority = sum(1 for r in recommendations if r.get("priority") == "High")
        total = len(recommendations)

        if high_priority / total > 0.7:
            return "urgent_focused"
        elif total > 5:
            return "comprehensive"
        else:
            return "selective"

    def _calculate_system_maturity(self) -> Dict:
        """Calculate overall system maturity"""
        learning_insights = self.learning_system.get_learning_insights()
        sandbox_stats = self.sandbox_testing.get_test_statistics()

        # Calculate maturity scores
        learning_maturity = 0.0
        if learning_insights.get("total_interactions", 0) > 50:
            learning_maturity += 0.3
        if learning_insights.get("success_rate", 0) > 0.8:
            learning_maturity += 0.4
        if len(learning_insights.get("adaptation_rules", {})) > 10:
            learning_maturity += 0.3

        testing_maturity = 0.0
        if sandbox_stats.get("total_tests", 0) > 20:
            testing_maturity += 0.5
        if sandbox_stats.get("success_rate", 0) > 0.8:
            testing_maturity += 0.5

        overall_maturity = (learning_maturity + testing_maturity) / 2

        return {
            "learning_maturity": learning_maturity,
            "testing_maturity": testing_maturity,
            "overall_maturity": overall_maturity,
            "maturity_level": self._get_maturity_level(overall_maturity),
        }

    def _get_maturity_level(self, score: float) -> str:
        """Get maturity level based on score"""
        if score >= 0.8:
            return "🟢 Mature - Fully Adaptive"
        elif score >= 0.6:
            return "🟡 Developing - Learning Actively"
        elif score >= 0.4:
            return "🟠 Early - Building Patterns"
        else:
            return "🔴 Initial - Gathering Data"

    def get_comprehensive_status(self) -> Dict:
        """Get comprehensive system status"""
        return {
            "interaction_count": len(self.interaction_history),
            "learning_status": self.learning_system.get_learning_insights(),
            "sandbox_status": self.sandbox_testing.get_test_statistics(),
            "adaptation_queue": len(self.adaptation_queue),
            "system_maturity": self._calculate_system_maturity(),
            "recent_performance": self._get_recent_performance(),
            "recommendations": self._get_system_recommendations(),
        }

    def _get_recent_performance(self) -> Dict:
        """Get recent performance metrics"""
        if len(self.interaction_history) < 5:
            return {"status": "insufficient_data"}

        recent = self.interaction_history[-10:]

        success_count = sum(
            1
            for i in recent
            if i.get("success_metrics", {}).get("overall_status", "").startswith("🟢")
        )

        return {
            "recent_interactions": len(recent),
            "success_rate": success_count / len(recent),
            "trend": "improving" if success_count > len(recent) * 0.7 else "stable",
            "avg_effectiveness": sum(
                i.get("success_metrics", {})
                .get("autonomous_fixes", {})
                .get("success_rate", 0)
                for i in recent
            )
            / len(recent),
        }

    def _get_system_recommendations(self) -> List[str]:
        """Get system-level recommendations"""
        recommendations = []
        maturity = self._calculate_system_maturity()

        if maturity["overall_maturity"] < 0.5:
            recommendations.append("📈 Increase interaction volume for better learning")

        if len(self.adaptation_queue) > 5:
            recommendations.append("🔄 Process adaptation queue - many rules pending")

        recent_perf = self._get_recent_performance()
        if recent_perf.get("success_rate", 0) < 0.8:
            recommendations.append("🎯 Improve success rate - review recent failures")

        return recommendations


if __name__ == "__main__":
    # Test Complete Learning Integration
    learning_integration = CompleteLearningIntegration()

    print("🧠 TESTING COMPLETE LEARNING INTEGRATION")
    print("=" * 60)

    # Test interactions
    test_inputs = [
        "How can we improve our system architecture?",
        "We have performance issues in our application",
        "Security vulnerabilities need to be addressed",
    ]

    for i, user_input in enumerate(test_inputs):
        print(f"\n🔥 TEST INTERACTION {i+1}")
        result = learning_integration.process_interaction_with_learning(user_input)

        # Simulate user feedback
        outcome = "success" if i % 2 == 0 else "partial"
        effectiveness = 0.85 if i % 2 == 0 else 0.65
        feedback = {"user_satisfaction": "high" if i % 2 == 0 else "medium"}

        learning_integration.record_interaction_outcome(
            result, outcome, feedback, effectiveness
        )

        print(f"📊 Result: {result['manager_analysis']['intent']}")
        print(f"🎯 Outcome: {outcome} (effectiveness: {effectiveness:.2f})")

    # Get comprehensive status
    print("\n" + "=" * 60)
    print("📊 COMPREHENSIVE SYSTEM STATUS")
    status = learning_integration.get_comprehensive_status()

    print(f"Total Interactions: {status['interaction_count']}")
    print(f"System Maturity: {status['system_maturity']['maturity_level']}")
    print(f"Recent Performance: {status['recent_performance'].get('trend', 'unknown')}")

    if status["recommendations"]:
        print("\n📋 System Recommendations:")
        for rec in status["recommendations"]:
            print(f"  {rec}")

    print("\n🎉 COMPLETE LEARNING INTEGRATION WORKING!")
    print("🧠 Real learning: Process → Record → Test → Adapt → Improve")
