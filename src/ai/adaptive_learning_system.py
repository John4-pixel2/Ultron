#!/usr/bin/env python3
"""
Adaptive Learning System - Real Learning from Interactions and Outcomes
"""

import hashlib
import json
import time
from collections import defaultdict
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple


@dataclass
class LearningInteraction:
    """Single learning interaction with outcomes"""

    timestamp: str
    user_input: str
    manager_analysis: Dict
    expert_analyses: List[Dict]
    aggregated_insights: Dict
    recommendations: List[Dict]
    user_feedback: Optional[Dict] = None
    outcome: Optional[str] = None  # 'success', 'partial', 'failure'
    effectiveness_score: Optional[float] = None
    adaptation_applied: Optional[Dict] = None


@dataclass
class AdaptationRule:
    """Learned adaptation rule"""

    rule_id: str
    pattern: str
    condition: Dict
    action: Dict
    confidence: float
    success_count: int = 0
    failure_count: int = 0
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())
    last_applied: Optional[str] = None


class AdaptiveLearningSystem:
    """
    Real learning system that adapts based on interactions and outcomes
    """

    def __init__(self, learning_data_file: str = "data/adaptive_learning.json"):
        self.learning_data_file = learning_data_file
        self.interactions: List[LearningInteraction] = []
        self.adaptation_rules: Dict[str, AdaptationRule] = {}
        self.pattern_performance = defaultdict(list)
        self.sandbox_results = []

        self.load_learning_data()
        print("🧠 Adaptive Learning System initialized")
        print("🎯 Ready to learn from interactions and adapt behavior")

    def load_learning_data(self):
        """Load existing learning data"""
        if Path(self.learning_data_file).exists():
            try:
                with open(self.learning_data_file, "r") as f:
                    data = json.load(f)

                    # Load interactions
                    for int_data in data.get("interactions", []):
                        interaction = LearningInteraction(**int_data)
                        self.interactions.append(interaction)

                    # Load adaptation rules
                    for rule_data in data.get("adaptation_rules", {}).values():
                        rule = AdaptationRule(**rule_data)
                        self.adaptation_rules[rule.rule_id] = rule

                    # Load pattern performance
                    self.pattern_performance = defaultdict(
                        list, data.get("pattern_performance", {})
                    )

                    print(
                        f"📚 Loaded {len(self.interactions)} interactions and {len(self.adaptation_rules)} adaptation rules"
                    )

            except Exception as e:
                print(f"⚠️ Error loading learning data: {e}")

    def save_learning_data(self):
        """Save learning data"""
        Path("data").mkdir(exist_ok=True)

        data = {
            "interactions": [
                {
                    "timestamp": i.timestamp,
                    "user_input": i.user_input,
                    "manager_analysis": i.manager_analysis,
                    "expert_analyses": i.expert_analyses,
                    "aggregated_insights": i.aggregated_insights,
                    "recommendations": i.recommendations,
                    "user_feedback": i.user_feedback,
                    "outcome": i.outcome,
                    "effectiveness_score": i.effectiveness_score,
                    "adaptation_applied": i.adaptation_applied,
                }
                for i in self.interactions
            ],
            "adaptation_rules": {
                rule_id: {
                    "rule_id": rule.rule_id,
                    "pattern": rule.pattern,
                    "condition": rule.condition,
                    "action": rule.action,
                    "confidence": rule.confidence,
                    "success_count": rule.success_count,
                    "failure_count": rule.failure_count,
                    "created_at": rule.created_at,
                    "last_applied": rule.last_applied,
                }
                for rule_id, rule in self.adaptation_rules.items()
            },
            "pattern_performance": dict(self.pattern_performance),
            "last_updated": datetime.now().isoformat(),
        }

        with open(self.learning_data_file, "w") as f:
            json.dump(data, f, indent=2)

    def record_interaction(self, interaction_data: Dict) -> str:
        """Record a new interaction for learning"""
        interaction = LearningInteraction(
            timestamp=datetime.now().isoformat(),
            user_input=interaction_data["user_input"],
            manager_analysis=interaction_data["manager_analysis"],
            expert_analyses=interaction_data["expert_analyses"],
            aggregated_insights=interaction_data["aggregated_insights"],
            recommendations=interaction_data["recommendations"],
        )

        self.interactions.append(interaction)
        self.save_learning_data()

        print(f"📝 Recorded interaction: {interaction.user_input[:50]}...")
        return interaction.timestamp

    def record_outcome(
        self,
        interaction_timestamp: str,
        outcome: str,
        feedback: Dict = None,
        effectiveness_score: float = None,
    ):
        """Record outcome of an interaction"""
        # Find the interaction
        interaction = next(
            (i for i in self.interactions if i.timestamp == interaction_timestamp), None
        )
        if not interaction:
            print(f"⚠️ Interaction not found: {interaction_timestamp}")
            return

        interaction.outcome = outcome
        interaction.user_feedback = feedback
        interaction.effectiveness_score = effectiveness_score

        # Update pattern performance
        pattern = self._extract_pattern(interaction.user_input)
        self.pattern_performance[pattern].append(
            {
                "timestamp": interaction.timestamp,
                "outcome": outcome,
                "score": effectiveness_score or 0.0,
            }
        )

        # Learn from this outcome
        self._learn_from_outcome(interaction)

        self.save_learning_data()
        print(f"🎯 Recorded outcome: {outcome} (score: {effectiveness_score:.2f})")

    def _extract_pattern(self, user_input: str) -> str:
        """Extract pattern from user input"""
        user_input_lower = user_input.lower()

        # Pattern extraction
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

    def _learn_from_outcome(self, interaction: LearningInteraction):
        """Learn from interaction outcome"""
        if interaction.outcome != "success":
            return  # Only learn from successes initially

        # Extract successful patterns
        pattern = self._extract_pattern(interaction.user_input)

        # Create adaptation rule based on successful interaction
        rule_id = hashlib.md5(
            f"{pattern}_{interaction.timestamp}".encode()
        ).hexdigest()[:8]

        adaptation_rule = AdaptationRule(
            rule_id=rule_id,
            pattern=pattern,
            condition={
                "intent": interaction.manager_analysis.get("intent"),
                "complexity": interaction.manager_analysis.get("complexity"),
                "required_experts": [
                    e.value if hasattr(e, "value") else str(e)
                    for e in interaction.manager_analysis.get("required_experts", [])
                ],
            },
            action={
                "expert_selection": interaction.manager_analysis.get(
                    "required_experts", []
                ),
                "recommendation_priority": (
                    "high" if interaction.effectiveness_score > 0.8 else "medium"
                ),
                "response_style": self._extract_response_style(
                    interaction.recommendations
                ),
            },
            confidence=interaction.effectiveness_score or 0.5,
            success_count=1,
        )

        self.adaptation_rules[rule_id] = adaptation_rule
        print(f"🧠 Created adaptation rule: {rule_id} for pattern: {pattern}")

    def _extract_response_style(self, recommendations: List[Dict]) -> str:
        """Extract response style from recommendations"""
        if not recommendations:
            return "general"

        # Analyze recommendation characteristics
        total_recommendations = len(recommendations)
        high_priority = sum(1 for r in recommendations if r.get("priority") == "High")

        if high_priority > total_recommendations / 2:
            return "urgent_action"
        elif total_recommendations > 5:
            return "comprehensive"
        else:
            return "focused"

    def get_adaptation_for_input(
        self, user_input: str, manager_analysis: Dict
    ) -> Optional[Dict]:
        """Get adaptation for current input based on learning"""
        pattern = self._extract_pattern(user_input)

        # Find matching adaptation rules
        matching_rules = []
        for rule in self.adaptation_rules.values():
            if rule.pattern == pattern:
                # Check condition match
                if self._condition_matches(rule.condition, manager_analysis):
                    matching_rules.append(rule)

        if not matching_rules:
            return None

        # Select best rule (highest confidence with good success rate)
        best_rule = max(
            matching_rules,
            key=lambda r: r.confidence
            * (r.success_count / max(1, r.success_count + r.failure_count)),
        )

        # Update rule usage
        best_rule.last_applied = datetime.now().isoformat()

        print(
            f"🎯 Applied adaptation rule: {best_rule.rule_id} (confidence: {best_rule.confidence:.2f})"
        )

        return best_rule.action

    def _condition_matches(self, condition: Dict, manager_analysis: Dict) -> bool:
        """Check if condition matches current analysis"""
        # Simple matching - can be enhanced
        if condition.get("intent") and condition["intent"] != manager_analysis.get(
            "intent"
        ):
            return False

        if condition.get("complexity") and condition[
            "complexity"
        ] != manager_analysis.get("complexity"):
            return False

        return True

    def test_in_sandbox(
        self, adaptation_rule: AdaptationRule, test_cases: List[Dict]
    ) -> Dict:
        """Test adaptation rule in sandbox before applying"""
        print(f"🧪 Testing adaptation rule {adaptation_rule.rule_id} in sandbox...")

        test_results = {
            "rule_id": adaptation_rule.rule_id,
            "test_cases": [],
            "success_rate": 0.0,
            "avg_effectiveness": 0.0,
            "recommendation": "apply" if adaptation_rule.confidence > 0.7 else "reject",
        }

        for i, test_case in enumerate(test_cases):
            # Simulate applying rule to test case
            simulated_result = self._simulate_rule_application(
                adaptation_rule, test_case
            )

            test_results["test_cases"].append(
                {
                    "case_id": i,
                    "input": test_case,
                    "simulated_result": simulated_result,
                    "success": simulated_result.get("success", False),
                    "effectiveness": simulated_result.get("effectiveness", 0.0),
                }
            )

        # Calculate metrics
        if test_results["test_cases"]:
            successes = sum(1 for tc in test_results["test_cases"] if tc["success"])
            test_results["success_rate"] = successes / len(test_results["test_cases"])

            avg_effectiveness = sum(
                tc["effectiveness"] for tc in test_results["test_cases"]
            ) / len(test_results["test_cases"])
            test_results["avg_effectiveness"] = avg_effectiveness

        # Store sandbox result
        self.sandbox_results.append(test_results)

        print(f"🧪 Sandbox test: {test_results['success_rate']:.1%} success rate")

        return test_results

    def _simulate_rule_application(self, rule: AdaptationRule, test_case: Dict) -> Dict:
        """Simulate applying adaptation rule to test case"""
        # Simple simulation based on rule confidence and pattern match
        pattern_match = (
            self._extract_pattern(test_case.get("user_input", "")) == rule.pattern
        )

        if not pattern_match:
            return {"success": False, "effectiveness": 0.0}

        # Simulate effectiveness based on rule confidence
        base_effectiveness = rule.confidence

        # Add some randomness for simulation
        import random

        simulated_effectiveness = base_effectiveness + (random.random() - 0.5) * 0.2
        simulated_effectiveness = max(0.0, min(1.0, simulated_effectiveness))

        return {
            "success": simulated_effectiveness > 0.6,
            "effectiveness": simulated_effectiveness,
        }

    def get_learning_insights(self) -> Dict:
        """Get comprehensive learning insights"""
        total_interactions = len(self.interactions)
        successful_interactions = len(
            [i for i in self.interactions if i.outcome == "success"]
        )

        if total_interactions == 0:
            return {"status": "no_data"}

        success_rate = successful_interactions / total_interactions

        # Pattern performance
        pattern_stats = {}
        for pattern, outcomes in self.pattern_performance.items():
            if outcomes:
                successful = sum(1 for o in outcomes if o["outcome"] == "success")
                pattern_stats[pattern] = {
                    "total": len(outcomes),
                    "success_rate": successful / len(outcomes),
                    "avg_score": sum(o["score"] for o in outcomes) / len(outcomes),
                }

        # Rule effectiveness
        rule_stats = {}
        for rule_id, rule in self.adaptation_rules.items():
            total = rule.success_count + rule.failure_count
            rule_stats[rule_id] = {
                "pattern": rule.pattern,
                "confidence": rule.confidence,
                "success_rate": rule.success_count / max(1, total),
                "usage_count": total,
            }

        return {
            "total_interactions": total_interactions,
            "success_rate": success_rate,
            "pattern_performance": pattern_stats,
            "adaptation_rules": rule_stats,
            "learning_maturity": self._calculate_learning_maturity(),
            "recommendations": self._generate_learning_recommendations(),
        }

    def _calculate_learning_maturity(self) -> str:
        """Calculate learning system maturity"""
        total_interactions = len(self.interactions)
        adaptation_rules = len(self.adaptation_rules)

        if total_interactions < 10:
            return "🟡 Early Learning - Gathering data"
        elif adaptation_rules < 5:
            return "🟠 Developing - Building patterns"
        elif adaptation_rules < 20:
            return "🟢 Maturing - Establishing rules"
        else:
            return "🔵 Mature - Adaptive behavior established"

    def _generate_learning_recommendations(self) -> List[str]:
        """Generate recommendations for improving learning"""
        recommendations = []

        total_interactions = len(self.interactions)
        if total_interactions < 20:
            recommendations.append("📈 Increase interaction volume for better learning")

        successful_interactions = len(
            [i for i in self.interactions if i.outcome == "success"]
        )
        if successful_interactions / max(1, total_interactions) < 0.7:
            recommendations.append(
                "🎯 Improve success rate for better adaptation rules"
            )

        if len(self.adaptation_rules) < 10:
            recommendations.append(
                "🧠 More adaptation rules needed for robust behavior"
            )

        return recommendations


if __name__ == "__main__":
    # Test Adaptive Learning System
    learning_system = AdaptiveLearningSystem()

    # Simulate some interactions
    test_interactions = [
        {
            "user_input": "How can we improve our system architecture?",
            "manager_analysis": {"intent": "architecture", "complexity": "Medium"},
            "expert_analyses": [{"expert": "Architecture", "confidence": 0.85}],
            "aggregated_insights": {
                "recommendations": ["Add microservices", "Improve API design"]
            },
            "recommendations": [{"action": "Add microservices", "priority": "High"}],
        }
    ]

    # Record interactions
    for interaction in test_interactions:
        timestamp = learning_system.record_interaction(interaction)

        # Simulate outcome
        learning_system.record_outcome(
            timestamp, "success", {"user_satisfaction": "high"}, 0.85
        )

    # Get learning insights
    insights = learning_system.get_learning_insights()

    print("🧠 LEARNING SYSTEM INSIGHTS")
    print("=" * 50)
    print(f"Total Interactions: {insights['total_interactions']}")
    print(f"Success Rate: {insights['success_rate']:.1%}")
    print(f"Learning Maturity: {insights['learning_maturity']}")

    if insights["recommendations"]:
        print("\n📋 Recommendations:")
        for rec in insights["recommendations"]:
            print(f"  {rec}")
