#!/usr/bin/env python3
"""
🌍 Universal Learning Framework
Extracted from Master Sommelier - applicable to any AI system
"""

from dataclasses import dataclass, field
from enum import Enum
from typing import Dict, List, Optional
import json
from pathlib import Path


class LearningLevel(Enum):
    """Universal learning levels applicable to any AI system"""
    PATTERN_MATCHING = "pattern_matching"      # Repetition of known solutions
    BASIC_ADAPTATION = "basic_adaptation"      # Modification of known patterns
    SKILL_MASTERY = "skill_mastery"           # Transfer to novel contexts
    STRATEGIC_THINKING = "strategic_thinking"  # System-level reasoning


class CapabilityDomain(Enum):
    """Universal capability domains"""
    TECHNICAL = "technical"           # Coding, algorithms, systems
    CREATIVE = "creative"             # Writing, design, problem-solving
    ANALYTICAL = "analytical"         # Data analysis, reasoning
    INTERPERSONAL = "interpersonal"   # Communication, coordination
    ETHICAL = "ethical"              # Privacy, safety, values


@dataclass
class UniversalCapability:
    """Framework for measuring any AI system's capabilities"""
    domain: CapabilityDomain
    level: LearningLevel
    confidence: float  # 0.0-1.0
    evidence: List[str]  # What demonstrates this capability
    limitations: List[str]  # Known boundaries
    improvement_path: List[str]  # How to advance to next level


class UniversalLearningAssessment:
    """
    Universal framework for assessing AI learning
    Applicable to:
    - Language models (GPT, Claude, Llama)
    - Agent systems (AutoGPT, BabyAGI, custom agents)
    - Multi-agent systems (swarms, colonies)
    - Human-AI teams
    """
    
    def __init__(self, system_name: str):
        self.system_name = system_name
        self.capabilities: Dict[CapabilityDomain, UniversalCapability] = {}
        self.learning_history: List[Dict] = []
    
    def assess_capability(
        self, 
        domain: CapabilityDomain,
        test_results: Dict,
        expert_observation: Optional[str] = None
    ) -> UniversalCapability:
        """Assess capability in any domain using universal criteria"""
        
        # Determine learning level based on performance patterns
        level = self._determine_learning_level(test_results)
        
        # Calculate confidence from consistency
        confidence = self._calculate_confidence(test_results)
        
        # Extract evidence from test results
        evidence = self._extract_evidence(test_results, level)
        
        # Identify limitations based on failure patterns
        limitations = self._identify_limitations(test_results)
        
        # Suggest improvement path
        improvement_path = self._suggest_improvement_path(level, limitations)
        
        capability = UniversalCapability(
            domain=domain,
            level=level,
            confidence=confidence,
            evidence=evidence,
            limitations=limitations,
            improvement_path=improvement_path
        )
        
        self.capabilities[domain] = capability
        return capability
    
    def _determine_learning_level(self, test_results: Dict) -> LearningLevel:
        """Universal logic for determining learning level"""
        
        success_rate = test_results.get("success_rate", 0.0)
        novelty_handling = test_results.get("novel_context_success", 0.0)
        transfer_ability = test_results.get("cross_domain_success", 0.0)
        strategic_reasoning = test_results.get("strategic_reasoning_score", 0.0)
        
        if success_rate >= 0.9 and novelty_handling < 0.3:
            return LearningLevel.PATTERN_MATCHING
        elif success_rate >= 0.7 and novelty_handling >= 0.4:
            return LearningLevel.BASIC_ADAPTATION
        elif success_rate >= 0.6 and transfer_ability >= 0.5:
            return LearningLevel.SKILL_MASTERY
        elif strategic_reasoning >= 0.6:
            return LearningLevel.STRATEGIC_THINKING
        else:
            return LearningLevel.PATTERN_MATCHING
    
    def _calculate_confidence(self, test_results: Dict) -> float:
        """Calculate confidence in assessment"""
        consistency = test_results.get("performance_consistency", 0.5)
        sample_size = test_results.get("sample_size", 10)
        
        # Confidence increases with consistency and sample size
        base_confidence = consistency
        sample_bonus = min(0.2, sample_size / 100)
        
        return min(1.0, base_confidence + sample_bonus)
    
    def _extract_evidence(self, test_results: Dict, level: LearningLevel) -> List[str]:
        """Extract evidence supporting the assessment"""
        evidence = []
        
        if test_results.get("success_rate", 0) > 0.8:
            evidence.append(f"High success rate: {test_results['success_rate']:.1%}")
        
        if test_results.get("novel_context_success", 0) > 0.5:
            evidence.append("Successfully handles novel contexts")
        
        if level == LearningLevel.STRATEGIC_THINKING:
            if test_results.get("strategic_reasoning_score", 0) > 0.6:
                evidence.append("Demonstrates strategic reasoning")
        
        return evidence
    
    def _identify_limitations(self, test_results: Dict) -> List[str]:
        """Identify known limitations"""
        limitations = []
        
        if test_results.get("failure_rate", 0) > 0.3:
            limitations.append(f"High failure rate: {test_results['failure_rate']:.1%}")
        
        if test_results.get("novel_context_success", 0) < 0.3:
            limitations.append("Struggles with novel contexts")
        
        if test_results.get("error_recovery_rate", 0) < 0.5:
            limitations.append("Poor error recovery")
        
        return limitations
    
    def _suggest_improvement_path(self, level: LearningLevel, limitations: List[str]) -> List[str]:
        """Suggest concrete improvement steps"""
        if level == LearningLevel.PATTERN_MATCHING:
            return [
                "Increase task variety to break pattern dependency",
                "Add context variation to training",
                "Implement feedback loops for adaptation"
            ]
        elif level == LearningLevel.BASIC_ADAPTATION:
            return [
                "Introduce cross-domain challenges",
                "Test with increasingly novel contexts",
                "Encourage creative problem-solving approaches"
            ]
        elif level == LearningLevel.SKILL_MASTERY:
            return [
                "Add system-level thinking challenges",
                "Test with complex multi-step problems",
                "Encourage meta-cognitive reflection"
            ]
        else:  # Already at strategic level
            return [
                "Focus on consistency and reliability",
                "Optimize for edge cases and failure modes",
                "Scale to larger, more complex systems"
            ]
    
    def generate_universal_report(self) -> Dict:
        """Generate universally applicable assessment report"""
        
        # Calculate overall learning maturity
        level_scores = {
            LearningLevel.PATTERN_MATCHING: 1,
            LearningLevel.BASIC_ADAPTATION: 2,
            LearningLevel.SKILL_MASTERY: 3,
            LearningLevel.STRATEGIC_THINKING: 4
        }
        
        avg_score = sum(level_scores[cap.level] for cap in self.capabilities.values()) / len(self.capabilities)
        
        # Determine overall maturity level
        if avg_score >= 3.5:
            maturity = "Strategic"
        elif avg_score >= 2.5:
            maturity = "Skilled"
        elif avg_score >= 1.5:
            maturity = "Adaptive"
        else:
            maturity = "Pattern-Based"
        
        return {
            "system": self.system_name,
            "assessment_date": "2026-03-21",
            "overall_maturity": maturity,
            "maturity_score": avg_score,
            "capabilities": {
                domain.value: {
                    "level": cap.level.value if hasattr(cap.level, 'value') else str(cap.level),
                    "confidence": cap.confidence,
                    "evidence": cap.evidence,
                    "limitations": cap.limitations,
                    "next_steps": cap.improvement_path
                }
                for domain, cap in self.capabilities.items()
            },
            "universal_insights": self._generate_universal_insights(),
            "applicability": self._describe_applicability()
        }
    
    def _generate_universal_insights(self) -> List[str]:
        """Generate insights applicable to any AI system"""
        insights = []
        
        # Check for pattern matching dominance
        pattern_domains = [d for d, cap in self.capabilities.items() if cap.level == LearningLevel.PATTERN_MATCHING]
        if len(pattern_domains) > len(self.capabilities) / 2:
            insights.append("System relies heavily on pattern matching - may struggle with novelty")
        
        # Check for confidence gaps
        low_confidence_domains = [d for d, cap in self.capabilities.items() if cap.confidence < 0.6]
        if low_confidence_domains:
            insights.append(f"Low confidence in {len(low_confidence_domains)} domains - needs more testing")
        
        # Check for strategic capability
        strategic_domains = [d for d, cap in self.capabilities.items() if cap.level == LearningLevel.STRATEGIC_THINKING]
        if not strategic_domains:
            insights.append("No strategic thinking detected - system operates at tactical level only")
        
        return insights if insights else ["System shows balanced development across domains"]
    
    def _describe_applicability(self) -> Dict:
        """Describe how this assessment applies universally"""
        return {
            "applicable_systems": [
                "Language models (GPT, Claude, Llama, etc.)",
                "Agent systems (AutoGPT, BabyAGI, custom agents)",
                "Multi-agent systems (swarms, colonies)",
                "Human-AI collaboration systems",
                "Specialized AI tools (coding, writing, analysis)"
            ],
            "universal_benefits": [
                "Standardized capability measurement across systems",
                "Clear progression path for improvement",
                "Identifies universal limitations (pattern matching, adaptation)",
                "Provides common language for comparing AI systems",
                "Enables evidence-based AI development decisions"
            ],
            "implementation_scenarios": [
                "AI research teams measuring model capabilities",
                "Product teams evaluating AI features",
                "Investors assessing AI technology",
                "Regulators evaluating AI system reliability",
                "Educational institutions teaching AI development"
            ]
        }


# Universal assessment function for any AI system
def assess_any_ai_system(
    system_name: str,
    test_results: Dict[str, Dict],
    expert_observations: Optional[Dict[str, str]] = None
) -> Dict:
    """
    Universal assessment function applicable to any AI system
    
    Args:
        system_name: Name of the AI system being assessed
        test_results: Test results by domain (technical, creative, etc.)
        expert_observations: Optional expert insights by domain
    
    Returns:
        Universal assessment report
    """
    assessment = UniversalLearningAssessment(system_name)
    
    for domain_name, results in test_results.items():
        try:
            domain = CapabilityDomain(domain_name)
            observation = expert_observations.get(domain_name) if expert_observations else None
            assessment.assess_capability(domain, results, observation)
        except ValueError:
            # Skip unknown domains
            continue
    
    return assessment.generate_universal_report()


# Example usage for different AI systems
if __name__ == "__main__":
    # Example: Assess a language model
    llm_results = {
        "technical": {"success_rate": 0.85, "novel_context_success": 0.3, "sample_size": 50},
        "creative": {"success_rate": 0.75, "novel_context_success": 0.6, "sample_size": 30},
        "analytical": {"success_rate": 0.90, "cross_domain_success": 0.4, "sample_size": 40}
    }
    
    report = assess_any_ai_system("Generic LLM", llm_results)
    print(json.dumps(report, indent=2))
