"""
Task Complexity Classification System
Classifies tasks by complexity to select appropriate LLM models
"""

import re
from typing import Dict, List, Optional
from enum import Enum
from dataclasses import dataclass


class TaskComplexity(Enum):
    """Task complexity levels"""
    SIMPLE = "simple"
    MEDIUM = "medium"
    COMPLEX = "complex"
    CRITICAL = "critical"


@dataclass
class TaskClassification:
    """Result of task classification"""
    complexity: TaskComplexity
    confidence: float  # 0.0-1.0
    reasoning: str
    suggested_model: str
    max_tokens: int
    temperature: float


class TaskComplexityClassifier:
    """Classifies tasks by complexity"""
    
    def __init__(self):
        # Complexity indicators
        self.simple_indicators = [
            r'\b(hello|hi|greeting|introduction)\b',
            r'\b(simple|basic|easy|quick)\b',
            r'\b(summarize|brief|short)\b',
            r'\b(one sentence|two sentences)\b',
            r'\b(what is|define|explain briefly)\b'
        ]
        
        self.medium_indicators = [
            r'\b(explain|describe|discuss)\b',
            r'\b(how does|how to)\b',
            r'\b(compare|contrast)\b',
            r'\b(analyze|examine)\b',
            r'\b(step by step|process)\b'
        ]
        
        self.complex_indicators = [
            r'\b(design|architecture|system)\b',
            r'\b(implement|develop|create)\b',
            r'\b(optimize|improve|enhance)\b',
            r'\b(integrate|connect|combine)\b',
            r'\b(strategy|plan|roadmap)\b'
        ]
        
        self.critical_indicators = [
            r'\b(critical|urgent|emergency)\b',
            r'\b(security|vulnerability|exploit)\b',
            r'\b(production|deploy|release)\b',
            r'\b(decision|approve|reject)\b',
            r'\b(high stakes|important|crucial)\b'
        ]
        
        # Length indicators
        self.length_thresholds = {
            TaskComplexity.SIMPLE: 100,
            TaskComplexity.MEDIUM: 300,
            TaskComplexity.COMPLEX: 600,
            TaskComplexity.CRITICAL: 1000
        }
    
    def classify_task(self, task_description: str, context: Optional[Dict] = None) -> TaskClassification:
        """Classify a task by complexity"""
        
        # Calculate scores for each complexity level
        scores = {
            TaskComplexity.SIMPLE: self._calculate_score(task_description, self.simple_indicators),
            TaskComplexity.MEDIUM: self._calculate_score(task_description, self.medium_indicators),
            TaskComplexity.COMPLEX: self._calculate_score(task_description, self.complex_indicators),
            TaskComplexity.CRITICAL: self._calculate_score(task_description, self.critical_indicators)
        }
        
        # Adjust scores based on length
        task_length = len(task_description)
        for complexity, threshold in self.length_thresholds.items():
            if task_length > threshold:
                scores[complexity] += 0.2
        
        # Adjust based on context
        if context:
            if context.get('importance') == 'high':
                scores[TaskComplexity.CRITICAL] += 0.3
            if context.get('urgency') == 'high':
                scores[TaskComplexity.CRITICAL] += 0.2
            if context.get('task_type') in ['reasoning', 'strategy']:
                scores[TaskComplexity.COMPLEX] += 0.3
        
        # Find highest score
        max_complexity = max(scores, key=scores.get)
        max_score = scores[max_complexity]
        
        # Calculate confidence
        total_score = sum(scores.values())
        confidence = max_score / total_score if total_score > 0 else 0.5
        
        # Get model suggestion
        model_suggestion = self._get_model_suggestion(max_complexity)
        
        # Get parameters
        params = self._get_parameters(max_complexity)
        
        # Generate reasoning
        reasoning = self._generate_reasoning(max_complexity, scores, task_length)
        
        return TaskClassification(
            complexity=max_complexity,
            confidence=confidence,
            reasoning=reasoning,
            suggested_model=model_suggestion,
            max_tokens=params['max_tokens'],
            temperature=params['temperature']
        )
    
    def _calculate_score(self, text: str, patterns: List[str]) -> float:
        """Calculate match score for patterns"""
        score = 0.0
        for pattern in patterns:
            if re.search(pattern, text, re.IGNORECASE):
                score += 1.0
        return score
    
    def _get_model_suggestion(self, complexity: TaskComplexity) -> str:
        """Get suggested model for complexity level"""
        model_mapping = {
            TaskComplexity.SIMPLE: "qwen/qwen3-coder:free",
            TaskComplexity.MEDIUM: "auto",
            TaskComplexity.COMPLEX: "Qwen/Qwen3-Coder-Next",
            TaskComplexity.CRITICAL: "openai/gpt-oss-120b:free"
        }
        return model_mapping.get(complexity, "auto")
    
    def _get_parameters(self, complexity: TaskComplexity) -> Dict:
        """Get generation parameters for complexity level"""
        params = {
            TaskComplexity.SIMPLE: {"max_tokens": 500, "temperature": 0.3},
            TaskComplexity.MEDIUM: {"max_tokens": 1000, "temperature": 0.5},
            TaskComplexity.COMPLEX: {"max_tokens": 2000, "temperature": 0.7},
            TaskComplexity.CRITICAL: {"max_tokens": 3000, "temperature": 0.5}
        }
        return params.get(complexity, {"max_tokens": 1000, "temperature": 0.5})
    
    def _generate_reasoning(self, complexity: TaskComplexity, scores: Dict, task_length: int) -> str:
        """Generate reasoning for classification"""
        reasons = []
        
        # Add score-based reasoning
        for comp, score in scores.items():
            if score > 0:
                reasons.append(f"{comp.value}: {score:.1f}")
        
        # Add length reasoning
        if task_length > 600:
            reasons.append("long task description")
        elif task_length < 100:
            reasons.append("short task description")
        
        return f"Classified as {complexity.value} based on: {', '.join(reasons)}"


# Singleton instance
_classifier_instance = None

def get_task_classifier() -> TaskComplexityClassifier:
    """Get singleton instance of task classifier"""
    global _classifier_instance
    if _classifier_instance is None:
        _classifier_instance = TaskComplexityClassifier()
    return _classifier_instance


def classify_task(task_description: str, context: Optional[Dict] = None) -> TaskClassification:
    """Convenience function to classify a task"""
    classifier = get_task_classifier()
    return classifier.classify_task(task_description, context)
