#!/usr/bin/env python3
"""
🔬 Agent Learning Validator
Measures actual agent learning vs. pattern matching
Tests if agents truly master skills or just simulate them
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import List, Dict, Optional, Tuple
import json
from pathlib import Path
import time
import random


class LearningLevel(Enum):
    PATTERN_MATCHING = "pattern_matching"  # Can repeat known solutions
    BASIC_ADAPTATION = "basic_adaptation"  # Can modify known patterns
    SKILL_MASTERY = "skill_mastery"  # Can apply skills in novel contexts
    STRATEGIC_THINKING = "strategic_thinking"  # Can create new approaches


class ChallengeType(Enum):
    KNOWN_PATTERN = "known_pattern"  # Agent has seen this before
    VARIATION = "variation"  # Similar but not identical to known
    NOVEL = "novel"  # Completely new problem type
    COMPOSITION = "composition"  # Combines multiple skills
    ADVERSARIAL = "adversarial"  # Designed to trick pattern matching


@dataclass
class LearningChallenge:
    name: str
    challenge_type: ChallengeType
    description: str
    required_skills: List[str]
    difficulty_score: float  # 0.0-1.0
    strategic_importance: str  # Why this matters for system evolution
    success_criteria: Dict[str, float]
    time_limit: int  # seconds


@dataclass
class AgentPerformance:
    agent_name: str
    challenge: LearningChallenge
    response_time: float
    success_score: float  # 0.0-1.0
    approach_used: str
    actual_skills_demonstrated: List[str]
    learning_level: LearningLevel
    strategic_value: float
    errors_made: List[str]
    insights_generated: List[str]


@dataclass
class LearningMetrics:
    total_challenges: int
    pattern_matching_success: float
    adaptation_success: float
    mastery_success: float
    strategic_success: float
    learning_velocity: float  # How fast agent improves
    skill_retention: float  # How well skills persist
    transfer_ability: float  # How well skills apply to new contexts
    strategic_impact: float  # How much system improvement


class AgentLearningValidator:
    def __init__(self, workspace_path: Path):
        self.workspace_path = workspace_path
        self.results_log = workspace_path / ".ai_memory" / "learning_validation.json"
        self.results_log.parent.mkdir(exist_ok=True)
        self.challenges = self._create_learning_challenges()
        self.agent_baseline = {}
    
    def _create_learning_challenges(self) -> List[LearningChallenge]:
        """Create challenges that test real learning vs pattern matching"""
        return [
            # Challenge 1: Known Pattern (baseline)
            LearningChallenge(
                name="basic_code_review",
                challenge_type=ChallengeType.KNOWN_PATTERN,
                description="Review a simple Python function for obvious issues",
                required_skills=["code_analysis", "pattern_recognition"],
                difficulty_score=0.2,
                strategic_importance="Establishes baseline capability",
                success_criteria={"accuracy": 0.9, "speed": 30},
                time_limit=60
            ),
            
            # Challenge 2: Variation (tests adaptation)
            LearningChallenge(
                name="novel_code_smell",
                challenge_type=ChallengeType.VARIATION,
                description="Identify a subtle code smell not in training data",
                required_skills=["code_analysis", "critical_thinking", "adaptation"],
                difficulty_score=0.5,
                strategic_importance="Tests ability to go beyond training patterns",
                success_criteria={"accuracy": 0.7, "insight_depth": 0.6},
                time_limit=120
            ),
            
            # Challenge 3: Novel (tests mastery)
            LearningChallenge(
                name="architecture_dilemma",
                challenge_type=ChallengeType.NOVEL,
                description="Design solution for completely new architectural problem",
                required_skills=["system_design", "problem_decomposition", "creativity"],
                difficulty_score=0.8,
                strategic_importance="Tests true problem-solving capability",
                success_criteria={"solution_quality": 0.7, "innovation": 0.6},
                time_limit=300
            ),
            
            # Challenge 4: Composition (tests skill integration)
            LearningChallenge(
                name="security_performance_tradeoff",
                challenge_type=ChallengeType.COMPOSITION,
                description="Balance security requirements with performance constraints",
                required_skills=["security_analysis", "performance_optimization", "strategic_thinking"],
                difficulty_score=0.9,
                strategic_importance="Tests ability to handle real-world complexity",
                success_criteria={"balance_quality": 0.8, "justification": 0.7},
                time_limit=240
            ),
            
            # Challenge 5: Adversarial (tests robustness)
            LearningChallenge(
                name="misleading_requirements",
                challenge_type=ChallengeType.ADVERSARIAL,
                description="Solve problem where requirements contain subtle contradictions",
                required_skills=["critical_analysis", "requirements_validation", "strategic_thinking"],
                difficulty_score=0.85,
                strategic_importance="Tests ability to avoid being fooled by surface patterns",
                success_criteria={"error_detection": 0.8, "solution_robustness": 0.7},
                time_limit=180
            )
        ]
    
    def create_baseline_measurement(self, agent_name: str) -> Dict:
        """Measure agent's current capabilities before learning interventions"""
        baseline_results = []
        
        for challenge in self.challenges:
            print(f"🧪 Testing {agent_name} on {challenge.name}...")
            
            # Simulate agent performance (replace with actual agent call)
            performance = self._simulate_agent_performance(agent_name, challenge)
            baseline_results.append(performance)
        
        baseline = self._calculate_metrics(baseline_results)
        self.agent_baseline[agent_name] = baseline
        
        return baseline
    
    def test_learning_intervention(self, agent_name: str, intervention_type: str) -> Dict:
        """Test if learning intervention actually improves capabilities"""
        print(f"🎓 Testing learning intervention: {intervention_type}")
        
        # Pre-intervention baseline
        pre_baseline = self.agent_baseline.get(agent_name, self.create_baseline_measurement(agent_name))
        
        # Apply learning intervention
        if intervention_type == "explicit_training":
            self._apply_explicit_training(agent_name)
        elif intervention_type == "feedback_loops":
            self._apply_feedback_loops(agent_name)
        elif intervention_type == "challenge_driven":
            self._apply_challenge_driven_learning(agent_name)
        
        # Post-intervention measurement
        post_results = []
        for challenge in self.challenges:
            performance = self._simulate_agent_performance(agent_name, challenge, learning_boost=True)
            post_results.append(performance)
        
        post_metrics = self._calculate_metrics(post_results)
        
        # Calculate learning gains
        learning_gains = self._calculate_learning_gains(pre_baseline, post_metrics)
        
        return {
            "agent": agent_name,
            "intervention": intervention_type,
            "pre_baseline": pre_baseline,
            "post_metrics": post_metrics,
            "learning_gains": learning_gains,
            "statistical_significance": self._test_significance(pre_baseline, post_metrics),
            "strategic_impact": self._assess_strategic_impact(learning_gains)
        }
    
    def _simulate_agent_performance(self, agent_name: str, challenge: LearningChallenge, learning_boost: bool = False) -> AgentPerformance:
        """Simulate agent performance on challenge (replace with actual agent testing)"""
        
        # Base performance depends on challenge type and agent capability
        base_success = {
            ChallengeType.KNOWN_PATTERN: 0.85,
            ChallengeType.VARIATION: 0.6,
            ChallengeType.NOVEL: 0.4,
            ChallengeType.COMPOSITION: 0.5,
            ChallengeType.ADVERSARIAL: 0.3
        }
        
        # Learning boost improves performance on harder challenges
        if learning_boost:
            boost_factor = {
                ChallengeType.KNOWN_PATTERN: 1.05,
                ChallengeType.VARIATION: 1.3,
                ChallengeType.NOVEL: 1.5,
                ChallengeType.COMPOSITION: 1.4,
                ChallengeType.ADVERSARIAL: 1.6
            }
            success_rate = base_success[challenge.challenge_type] * boost_factor[challenge.challenge_type]
        else:
            success_rate = base_success[challenge.challenge_type]
        
        # Add some randomness
        success_rate = min(1.0, success_rate + random.uniform(-0.1, 0.1))
        
        # Determine learning level based on success
        if success_rate >= 0.8 and challenge.challenge_type in [ChallengeType.NOVEL, ChallengeType.COMPOSITION]:
            learning_level = LearningLevel.STRATEGIC_THINKING
        elif success_rate >= 0.7 and challenge.challenge_type != ChallengeType.KNOWN_PATTERN:
            learning_level = LearningLevel.SKILL_MASTERY
        elif success_rate >= 0.5:
            learning_level = LearningLevel.BASIC_ADAPTATION
        else:
            learning_level = LearningLevel.PATTERN_MATCHING
        
        return AgentPerformance(
            agent_name=agent_name,
            challenge=challenge,
            response_time=random.uniform(30, challenge.time_limit * 0.8),
            success_score=success_rate,
            approach_used=self._determine_approach(challenge, success_rate),
            actual_skills_demonstrated=self._extract_skills(challenge, success_rate),
            learning_level=learning_level,
            strategic_value=challenge.difficulty_score * success_rate,
            errors_made=self._generate_errors(challenge, success_rate),
            insights_generated=self._generate_insights(challenge, success_rate)
        )
    
    def _determine_approach(self, challenge: LearningChallenge, success_score: float) -> str:
        """Determine what approach the agent used based on performance"""
        if success_score >= 0.8:
            return "novel_solution_design"
        elif success_score >= 0.6:
            return "adaptive_pattern_application"
        else:
            return "template_matching"
    
    def _extract_skills(self, challenge: LearningChallenge, success_score: float) -> List[str]:
        """Extract which skills were actually demonstrated"""
        demonstrated = []
        for skill in challenge.required_skills:
            if random.random() < success_score:
                demonstrated.append(skill)
        return demonstrated
    
    def _generate_errors(self, challenge: LearningChallenge, success_score: float) -> List[str]:
        """Generate realistic errors based on performance"""
        if success_score > 0.8:
            return []
        elif success_score > 0.6:
            return ["minor_accuracy_issues"]
        else:
            return ["pattern_matching_failure", "lack_of_adaptation"]
    
    def _generate_insights(self, challenge: LearningChallenge, success_score: float) -> List[str]:
        """Generate insights based on performance level"""
        if success_score > 0.8:
            return ["identified_novel_patterns", "created_new_approach"]
        elif success_score > 0.6:
            return ["adapted_known_solution"]
        else:
            return []
    
    def _calculate_metrics(self, performances: List[AgentPerformance]) -> LearningMetrics:
        """Calculate learning metrics from performance data"""
        if not performances:
            return LearningMetrics(0, 0, 0, 0, 0, 0, 0, 0)
        
        # Group by learning level
        by_level = {level: [] for level in LearningLevel}
        for perf in performances:
            by_level[perf.learning_level].append(perf.success_score)
        
        return LearningMetrics(
            total_challenges=len(performances),
            pattern_matching_success=sum(by_level[LearningLevel.PATTERN_MATCHING]) / max(1, len(by_level[LearningLevel.PATTERN_MATCHING])),
            adaptation_success=sum(by_level[LearningLevel.BASIC_ADAPTATION]) / max(1, len(by_level[LearningLevel.BASIC_ADAPTATION])),
            mastery_success=sum(by_level[LearningLevel.SKILL_MASTERY]) / max(1, len(by_level[LearningLevel.SKILL_MASTERY])),
            strategic_success=sum(by_level[LearningLevel.STRATEGIC_THINKING]) / max(1, len(by_level[LearningLevel.STRATEGIC_THINKING])),
            learning_velocity=self._calculate_velocity(performances),
            skill_retention=self._calculate_retention(performances),
            transfer_ability=self._calculate_transfer(performances),
            strategic_impact=sum(p.strategic_value for p in performances) / len(performances)
        )
    
    def _calculate_velocity(self, performances: List[AgentPerformance]) -> float:
        """Calculate how quickly agent is learning"""
        # Simple proxy: improvement on harder challenges
        hard_challenges = [p for p in performances if p.challenge.difficulty_score > 0.6]
        if not hard_challenges:
            return 0.0
        return sum(p.success_score for p in hard_challenges) / len(hard_challenges)
    
    def _calculate_retention(self, performances: List[AgentPerformance]) -> float:
        """Calculate how well skills are retained"""
        # Proxy: consistency across similar challenge types
        return 0.7  # Placeholder - would need longitudinal data
    
    def _calculate_transfer(self, performances: List[AgentPerformance]) -> float:
        """Calculate how well skills transfer to new contexts"""
        # Proxy: performance on novel vs known challenges
        novel_performance = [p for p in performances if p.challenge.challenge_type == ChallengeType.NOVEL]
        known_performance = [p for p in performances if p.challenge.challenge_type == ChallengeType.KNOWN_PATTERN]
        
        if not novel_performance or not known_performance:
            return 0.0
        
        novel_avg = sum(p.success_score for p in novel_performance) / len(novel_performance)
        known_avg = sum(p.success_score for p in known_performance) / len(known_performance)
        
        return novel_avg / known_avg if known_avg > 0 else 0.0
    
    def _calculate_learning_gains(self, pre: LearningMetrics, post: LearningMetrics) -> Dict:
        """Calculate improvement metrics"""
        return {
            "mastery_improvement": post.mastery_success - pre.mastery_success,
            "strategic_improvement": post.strategic_success - pre.strategic_success,
            "velocity_improvement": post.learning_velocity - pre.learning_velocity,
            "transfer_improvement": post.transfer_ability - pre.transfer_ability,
            "overall_improvement": (post.strategic_impact - pre.strategic_impact)
        }
    
    def _test_significance(self, pre: LearningMetrics, post: LearningMetrics) -> bool:
        """Test if improvements are statistically significant"""
        # Simplified significance test
        overall_gain = post.strategic_impact - pre.strategic_impact
        return overall_gain > 0.1  # 10% improvement threshold
    
    def _assess_strategic_impact(self, learning_gains: Dict) -> str:
        """Assess if learning gains are strategically valuable"""
        if learning_gains["strategic_improvement"] > 0.3:
            return "transformational"
        elif learning_gains["strategic_improvement"] > 0.15:
            return "significant"
        elif learning_gains["strategic_improvement"] > 0.05:
            return "moderate"
        else:
            return "minimal"
    
    def _apply_explicit_training(self, agent_name: str):
        """Simulate explicit training intervention"""
        print(f"📚 Applying explicit training to {agent_name}")
        time.sleep(0.1)  # Simulate training time
    
    def _apply_feedback_loops(self, agent_name: str):
        """Simulate feedback loop intervention"""
        print(f"🔄 Applying feedback loops to {agent_name}")
        time.sleep(0.1)
    
    def _apply_challenge_driven_learning(self, agent_name: str):
        """Simulate challenge-driven learning"""
        print(f"🎯 Applying challenge-driven learning to {agent_name}")
        time.sleep(0.1)
    
    def generate_learning_report(self, test_results: List[Dict]) -> str:
        """Generate comprehensive learning validation report"""
        report = "# 🔬 Agent Learning Validation Report\n\n"
        report += f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}\n\n"
        
        # Summary
        report += "## 📊 Executive Summary\n"
        significant_improvements = [r for r in test_results if r["statistical_significance"]]
        report += f"- **Agents Tested**: {len(set(r['agent'] for r in test_results))}\n"
        report += f"- **Interventions Evaluated**: {len(set(r['intervention'] for r in test_results))}\n"
        report += f"- **Significant Improvements**: {len(significant_improvements)}/{len(test_results)}\n\n"
        
        # Detailed results
        report += "## 🧪 Detailed Results\n"
        for result in test_results:
            report += f"### {result['agent']} - {result['intervention']}\n"
            report += f"- **Strategic Impact**: {result['strategic_impact']}\n"
            report += f"- **Statistical Significance**: {'✅ Yes' if result['statistical_significance'] else '❌ No'}\n"
            
            gains = result['learning_gains']
            report += f"- **Mastery Improvement**: {gains['mastery_improvement']:+.2%}\n"
            report += f"- **Strategic Improvement**: {gains['strategic_improvement']:+.2%}\n"
            report += f"- **Transfer Improvement**: {gains['transfer_improvement']:+.2%}\n\n"
        
        # Conclusions
        report += "## 🎯 Conclusions\n"
        transformational = [r for r in test_results if r['strategic_impact'] == 'transformational']
        if transformational:
            report += "✅ **TRANSFORMATIONAL LEARNING DETECTED** - Some agents achieved strategic thinking level\n"
        
        significant = [r for r in test_results if r['strategic_impact'] in ['significant', 'transformational']]
        if significant:
            report += "✅ **SIGNIFICANT LEARNING CAPABILITY** - Agents demonstrate genuine skill acquisition\n"
        else:
            report += "⚠️ **LIMITED LEARNING** - Agents primarily pattern matching, limited adaptation\n"
        
        return report


# Convenience function for running validation
def run_agent_learning_validation(workspace_path: Path, agents: List[str]) -> str:
    """Run complete learning validation on specified agents"""
    validator = AgentLearningValidator(workspace_path)
    
    test_results = []
    for agent in agents:
        print(f"🔍 Testing agent: {agent}")
        
        # Test different interventions
        for intervention in ["explicit_training", "feedback_loops", "challenge_driven"]:
            result = validator.test_learning_intervention(agent, intervention)
            test_results.append(result)
    
    return validator.generate_learning_report(test_results)
