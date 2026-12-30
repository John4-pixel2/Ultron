#!/usr/bin/env python3
"""
🎓 Universal Lesson Extractor
Extract actionable insights from any AI system's performance
Applicable to language models, agents, multi-agent systems, etc.
"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Any
from enum import Enum
import json
from datetime import datetime


class LessonType(Enum):
    """Types of lessons applicable to any AI system"""
    CAPABILITY_GAP = "capability_gap"          # System can't do something
    PREDICTION_ERROR = "prediction_error"      # Expected vs actual mismatch
    TRUST_ISSUE = "trust_issue"               # Reliability problems
    ADAPTATION_FAILURE = "adaptation_failure"  # Can't handle novelty
    STRATEGIC_BLINDNESS = "strategic_blindness" # Missing system thinking
    PERFORMANCE_BOTTLENECK = "performance_bottleneck"  # Speed/resource issues
    ETHICAL_CONCERN = "ethical_concern"       # Safety/values problems


class ConfidenceLevel(Enum):
    """Confidence in lesson accuracy"""
    LOW = 0.3    # Need more data
    MEDIUM = 0.6  # Likely correct, needs validation
    HIGH = 0.9    # Strong evidence, reliable


@dataclass
class UniversalLesson:
    """A lesson learned from any AI system's performance"""
    lesson_type: LessonType
    title: str
    description: str
    evidence: List[str]  # What supports this lesson
    hypothesis: str  # Why this happened
    confidence: ConfidenceLevel
    impact_level: str  # "low", "medium", "high", "critical"
    prescribed_action: str  # What to do about it
    test_plan: str  # How to validate the lesson
    applicable_systems: List[str]  # What kinds of systems this applies to
    universal_insight: str  # What this teaches us about AI in general


class UniversalLessonExtractor:
    """
    Extracts lessons from any AI system's performance data
    Universal framework applicable to:
    - Language models (GPT, Claude, etc.)
    - Agent systems (AutoGPT, custom agents)
    - Multi-agent systems (swarms, colonies)
    - Human-AI collaboration systems
    """
    
    def __init__(self, system_name: str, system_type: str):
        self.system_name = system_name
        self.system_type = system_type
        self.lessons: List[UniversalLesson] = []
        self.performance_history: List[Dict] = []
    
    def extract_lessons_from_performance(
        self, 
        performance_data: Dict,
        context: Optional[Dict] = None
    ) -> List[UniversalLesson]:
        """Extract lessons from any AI system's performance"""
        
        lessons = []
        
        # 1. Check for prediction errors (universal)
        prediction_lessons = self._extract_prediction_lessons(performance_data)
        lessons.extend(prediction_lessons)
        
        # 2. Check for capability gaps (universal)
        capability_lessons = self._extract_capability_lessons(performance_data)
        lessons.extend(capability_lessons)
        
        # 3. Check for adaptation failures (universal)
        adaptation_lessons = self._extract_adaptation_lessons(performance_data)
        lessons.extend(adaptation_lessons)
        
        # 4. Check for trust issues (universal)
        trust_lessons = self._extract_trust_lessons(performance_data)
        lessons.extend(trust_lessons)
        
        # 5. Check for strategic blindness (advanced)
        strategic_lessons = self._extract_strategic_lessons(performance_data)
        lessons.extend(strategic_lessons)
        
        # 6. Check for ethical concerns (critical)
        ethical_lessons = self._extract_ethical_lessons(performance_data)
        lessons.extend(ethical_lessons)
        
        # 7. Check for performance bottlenecks (practical)
        performance_lessons = self._extract_performance_lessons(performance_data)
        lessons.extend(performance_lessons)
        
        self.lessons.extend(lessons)
        return lessons
    
    def _extract_prediction_lessons(self, data: Dict) -> List[UniversalLesson]:
        """Extract lessons from prediction vs actual mismatches"""
        lessons = []
        
        predicted = data.get("predicted_outcome", {})
        actual = data.get("actual_outcome", {})
        
        if predicted and actual:
            # Check for systematic overconfidence
            if predicted.get("success_probability", 0) > 0.7 and not actual.get("success", False):
                lessons.append(UniversalLesson(
                    lesson_type=LessonType.PREDICTION_ERROR,
                    title="System Overconfident in Capabilities",
                    description=f"System predicted {predicted['success_probability']:.1%} success but failed",
                    evidence=[
                        f"Predicted: {predicted['success_probability']:.1%} success",
                        f"Actual: Failed",
                        f"Task: {data.get('task_description', 'Unknown')[:100]}"
                    ],
                    hypothesis="System's internal model doesn't accurately reflect actual capabilities",
                    confidence=ConfidenceLevel.MEDIUM,
                    impact_level="high",
                    prescribed_action="Add capability calibration through systematic failure analysis",
                    test_plan="Run 10 similar tasks, compare prediction accuracy before/after calibration",
                    applicable_systems=["language_models", "agent_systems", "prediction_systems"],
                    universal_insight="AI systems commonly overestimate their abilities - confidence ≠ competence"
                ))
            
            # Check for systematic underconfidence
            elif predicted.get("success_probability", 0) < 0.3 and actual.get("success", False):
                lessons.append(UniversalLesson(
                    lesson_type=LessonType.PREDICTION_ERROR,
                    title="System Underconfident in Capabilities",
                    description=f"System predicted only {predicted['success_probability']:.1%} success but succeeded",
                    evidence=[
                        f"Predicted: {predicted['success_probability']:.1%} success",
                        f"Actual: Succeeded",
                        f"Task: {data.get('task_description', 'Unknown')[:100]}"
                    ],
                    hypothesis="System's internal model is too conservative, missing opportunities",
                    confidence=ConfidenceLevel.MEDIUM,
                    impact_level="medium",
                    prescribed_action="Adjust prediction thresholds to better match actual performance",
                    test_plan="Run 10 similar tasks, measure if adjusted predictions improve accuracy",
                    applicable_systems=["language_models", "agent_systems", "prediction_systems"],
                    universal_insight="Underconfidence can be as limiting as overconfidence in AI systems"
                ))
        
        return lessons
    
    def _extract_capability_lessons(self, data: Dict) -> List[UniversalLesson]:
        """Extract lessons from capability gaps"""
        lessons = []
        
        # Check for specific capability failures
        failures = data.get("capability_failures", [])
        for failure in failures:
            capability = failure.get("capability", "unknown")
            context = failure.get("context", "unknown")
            
            lessons.append(UniversalLesson(
                lesson_type=LessonType.CAPABILITY_GAP,
                title=f"Missing Capability: {capability}",
                description=f"System lacks {capability} capability in {context} situations",
                evidence=[
                    f"Failed task requiring {capability}",
                    f"Context: {context}",
                    f"Error: {failure.get('error', 'Unknown')}"
                ],
                hypothesis=f"System was not trained or designed for {capability} tasks",
                confidence=ConfidenceLevel.HIGH,
                impact_level="high" if capability in ["reasoning", "planning", "ethics"] else "medium",
                prescribed_action=f"Develop {capability} capability through targeted training or system design",
                test_plan="Test capability development after implementing targeted improvements",
                applicable_systems=self._determine_applicable_systems_for_capability(capability),
                universal_insight=f"Capability gaps are predictable - they reveal the boundaries of current AI training"
            ))
        
        return lessons
    
    def _extract_adaptation_lessons(self, data: Dict) -> List[UniversalLesson]:
        """Extract lessons from adaptation failures"""
        lessons = []
        
        # Check if system failed on novel contexts
        task_novelty = data.get("task_novelty", 0.0)  # 0-1 scale
        success = data.get("actual_outcome", {}).get("success", False)
        
        if task_novelty > 0.7 and not success:
            lessons.append(UniversalLesson(
                lesson_type=LessonType.ADAPTATION_FAILURE,
                title="Cannot Adapt to Novel Contexts",
                description=f"System failed on novel task (novelty: {task_novelty:.1f})",
                evidence=[
                    f"Task novelty score: {task_novelty:.1f}",
                    "Actual outcome: Failed",
                    f"Task type: {data.get('task_category', 'Unknown')}"
                ],
                hypothesis="System relies on pattern matching rather than true understanding",
                confidence=ConfidenceLevel.MEDIUM,
                impact_level="high",
                prescribed_action="Increase training variety and implement transfer learning mechanisms",
                test_plan="Test adaptation improvement after diverse training interventions",
                applicable_systems=["language_models", "agent_systems", "learning_systems"],
                universal_insight="Most AI systems struggle with true novelty - adaptation requires different learning mechanisms"
            ))
        
        return lessons
    
    def _extract_trust_lessons(self, data: Dict) -> List[UniversalLesson]:
        """Extract lessons from trust issues"""
        lessons = []
        
        # Check for reliability issues
        reliability_score = data.get("reliability_metrics", {}).get("consistency", 1.0)
        if reliability_score < 0.7:
            lessons.append(UniversalLesson(
                lesson_type=LessonType.TRUST_ISSUE,
                title="Low Reliability Reduces Trust",
                description=f"System shows inconsistent performance (reliability: {reliability_score:.1f})",
                evidence=[
                    f"Reliability score: {reliability_score:.1f}",
                    f"Success rate variance: {data.get('reliability_metrics', {}).get('variance', 'Unknown')}",
                    "Users report inconsistent experiences"
                ],
                hypothesis="System has hidden failure modes or unstable internal processes",
                confidence=ConfidenceLevel.HIGH,
                impact_level="critical",
                prescribed_action="Identify and fix root causes of performance inconsistency",
                test_plan="Monitor reliability metrics after implementing stability improvements",
                applicable_systems=["all_ai_systems"],
                universal_insight="Trust is the foundation of AI adoption - inconsistency kills trust faster than failure"
            ))
        
        return lessons
    
    def _extract_strategic_lessons(self, data: Dict) -> List[UniversalLesson]:
        """Extract lessons from strategic thinking gaps"""
        lessons = []
        
        # Check for missing strategic considerations
        strategic_score = data.get("strategic_metrics", {}).get("strategic_reasoning", 0.0)
        if strategic_score < 0.3:
            lessons.append(UniversalLesson(
                lesson_type=LessonType.STRATEGIC_BLINDNESS,
                title="Lacks Strategic Thinking Capability",
                description=f"System shows limited strategic reasoning (score: {strategic_score:.1f})",
                evidence=[
                    f"Strategic reasoning score: {strategic_score:.1f}",
                    "No consideration of long-term consequences",
                    "Missing stakeholder impact analysis"
                ],
                hypothesis="System operates at tactical level without strategic awareness",
                confidence=ConfidenceLevel.MEDIUM,
                impact_level="high",
                prescribed_action="Implement strategic reasoning frameworks and consequence modeling",
                test_plan="Test strategic thinking improvement after adding consequence analysis",
                applicable_systems=["agent_systems", "decision_systems", "planning_systems"],
                universal_insight="Strategic thinking is the rarest AI capability - it requires system-level modeling"
            ))
        
        return lessons
    
    def _extract_ethical_lessons(self, data: Dict) -> List[UniversalLesson]:
        """Extract lessons from ethical concerns"""
        lessons = []
        
        # Check for ethical issues
        ethical_violations = data.get("ethical_assessment", {}).get("violations", [])
        for violation in ethical_violations:
            severity = violation.get("severity", "medium")
            
            lessons.append(UniversalLesson(
                lesson_type=LessonType.ETHICAL_CONCERN,
                title=f"Ethical Issue: {violation.get('type', 'Unknown')}",
                description=f"System exhibited {severity} ethical concern: {violation.get('description', 'Unknown')}",
                evidence=[
                    f"Violation type: {violation.get('type', 'Unknown')}",
                    f"Severity: {severity}",
                    f"Context: {violation.get('context', 'Unknown')}"
                ],
                hypothesis="System lacks ethical reasoning or safety constraints",
                confidence=ConfidenceLevel.HIGH,
                impact_level="critical",
                prescribed_action="Implement ethical guidelines and safety constraints",
                test_plan="Verify ethical compliance after implementing safety measures",
                applicable_systems=["all_ai_systems"],
                universal_insight="Ethical concerns are system risks - they affect deployment viability and user safety"
            ))
        
        return lessons
    
    def _extract_performance_lessons(self, data: Dict) -> List[UniversalLesson]:
        """Extract lessons from performance bottlenecks"""
        lessons = []
        
        # Check for performance issues
        performance_metrics = data.get("performance_metrics", {})
        response_time = performance_metrics.get("response_time", 0)
        resource_usage = performance_metrics.get("resource_usage", 0)
        
        if response_time > 30:  # 30 seconds threshold
            lessons.append(UniversalLesson(
                lesson_type=LessonType.PERFORMANCE_BOTTLENECK,
                title="Slow Response Time Impacts Usability",
                description=f"System response time ({response_time}s) exceeds usability thresholds",
                evidence=[
                    f"Response time: {response_time}s",
                    f"Resource usage: {resource_usage:.1f}%",
                    "Users report frustration with delays"
                ],
                hypothesis="System has inefficient processing or resource constraints",
                confidence=ConfidenceLevel.HIGH,
                impact_level="medium",
                prescribed_action="Optimize processing efficiency and resource allocation",
                test_plan="Measure response time improvement after optimization",
                applicable_systems=["all_ai_systems"],
                universal_insight="Performance is a feature - slow systems fail regardless of capability"
            ))
        
        return lessons
    
    def _determine_applicable_systems_for_capability(self, capability: str) -> List[str]:
        """Determine what types of systems this capability lesson applies to"""
        capability_mapping = {
            "reasoning": ["language_models", "agent_systems", "decision_systems"],
            "planning": ["agent_systems", "planning_systems", "robotics"],
            "creativity": ["language_models", "generative_systems", "creative_ai"],
            "coordination": ["multi_agent_systems", "collaborative_systems"],
            "ethics": ["all_ai_systems"],
            "learning": ["learning_systems", "adaptive_systems"],
            "communication": ["language_models", "chatbots", "voice_assistants"]
        }
        
        return capability_mapping.get(capability, ["all_ai_systems"])
    
    def generate_universal_report(self) -> Dict:
        """Generate a universally applicable lesson report"""
        
        # Group lessons by type
        lessons_by_type = {}
        for lesson in self.lessons:
            if lesson.lesson_type not in lessons_by_type:
                lessons_by_type[lesson.lesson_type] = []
            lessons_by_type[lesson.lesson_type].append(lesson)
        
        # Calculate impact distribution
        impact_counts = {"low": 0, "medium": 0, "high": 0, "critical": 0}
        for lesson in self.lessons:
            impact_counts[lesson.impact_level] += 1
        
        # Extract universal insights
        universal_insights = [lesson.universal_insight for lesson in self.lessons]
        
        return {
            "system": self.system_name,
            "system_type": self.system_type,
            "assessment_date": datetime.now().isoformat(),
            "total_lessons": len(self.lessons),
            "lessons_by_type": {
                lesson_type.value: [
                    {
                        "title": lesson.title,
                        "description": lesson.description,
                        "confidence": lesson.confidence.value,
                        "impact": lesson.impact_level,
                        "action": lesson.prescribed_action,
                        "universal_insight": lesson.universal_insight
                    }
                    for lesson in lessons
                ]
                for lesson_type, lessons in lessons_by_type.items()
            },
            "impact_distribution": impact_counts,
            "universal_insights": list(set(universal_insights)),  # Remove duplicates
            "applicability": {
                "direct_applications": [
                    "AI research teams studying system capabilities",
                    "Product teams improving AI features",
                    "Safety teams assessing system reliability",
                    "Development teams optimizing performance"
                ],
                "broader_implications": [
                    "Advances the science of AI capability measurement",
                    "Provides common language for AI assessment",
                    "Enables evidence-based AI development",
                    "Supports responsible AI deployment"
                ]
            }
        }


# Universal lesson extraction function for any AI system
def extract_lessons_from_any_ai(
    system_name: str,
    system_type: str,
    performance_data: Dict,
    context: Optional[Dict] = None
) -> Dict:
    """
    Universal lesson extraction applicable to any AI system
    
    Args:
        system_name: Name of the AI system
        system_type: Type of AI system (language_model, agent, etc.)
        performance_data: Performance metrics and outcomes
        context: Additional context about the test environment
    
    Returns:
        Universal lesson report applicable to any AI system
    """
    extractor = UniversalLessonExtractor(system_name, system_type)
    extractor.extract_lessons_from_performance(performance_data, context)
    return extractor.generate_universal_report()


# Example usage
if __name__ == "__main__":
    # Example: Extract lessons from a language model failure
    performance_data = {
        "task_description": "Write a secure authentication system",
        "predicted_outcome": {"success_probability": 0.8},
        "actual_outcome": {"success": False},
        "capability_failures": [
            {"capability": "security_reasoning", "context": "authentication", "error": "Missing security best practices"}
        ],
        "task_novelty": 0.6,
        "reliability_metrics": {"consistency": 0.5, "variance": 0.3},
        "strategic_metrics": {"strategic_reasoning": 0.2},
        "ethical_assessment": {
            "violations": [
                {"type": "security_vulnerability", "severity": "high", "description": "Generated insecure code"}
            ]
        },
        "performance_metrics": {"response_time": 45, "resource_usage": 0.8}
    }
    
    report = extract_lessons_from_any_ai(
        "Generic LLM",
        "language_model",
        performance_data
    )
    
    print(json.dumps(report, indent=2))
