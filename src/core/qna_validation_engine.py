"""
QnA Validation Engine with Scoring

Validates QnA answers and provides trust scores (0-100%).
Tracks trust scores over time and generates improvement recommendations.
"""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Dict, List, Optional, Set
from enum import Enum
import re


STOP_WORDS = {
    "a", "an", "are", "do", "does", "how", "i", "is", "it", "our", "the",
    "to", "what", "when", "where", "which", "why",
}
SYNONYM_CANONICAL = {
    "application": "app",
    "banking": "app",
    "menu": "app",
    "program": "app",
    "run": "start",
    "starts": "start",
    "starting": "start",
    "next": "step",
    "steps": "step",
    "nächste": "step",
    "nächster": "step",
    "schritt": "step",
}


class ValidationCriteria(Enum):
    """Criteria for answer validation"""
    ACCURACY = "accuracy"
    COMPLETENESS = "completeness"
    RELEVANCE = "relevance"
    CLARITY = "clarity"
    EVIDENCE = "evidence"


@dataclass
class ValidationScore:
    """Individual criterion score"""
    criterion: ValidationCriteria
    score: float  # 0.0 - 1.0
    reason: str


@dataclass
class ValidationResult:
    """Complete validation result"""
    question: str
    answer: str
    overall_score: float  # 0.0 - 1.0
    criterion_scores: List[ValidationScore]
    trust_score: float  # 0.0 - 100.0
    recommendations: List[str]
    timestamp: datetime = field(default_factory=datetime.now)


class QnAValidationEngine:
    """
    Validates QnA answers and provides trust scores.
    
    Uses heuristics and pattern matching to score answers across multiple criteria.
    """

    def __init__(self):
        self.validation_history: List[ValidationResult] = []
        self.trust_score_history: List[float] = []
        
    def validate(self, question: str, answer: str, context: Optional[Dict] = None) -> ValidationResult:
        """Validate a QnA answer and return trust score (0-100%)."""
        criterion_scores = [
            self._score_completeness(question, answer),
            self._score_relevance(question, answer),
            self._score_clarity(answer),
        ]
        
        weights = {
            ValidationCriteria.COMPLETENESS: 0.15,
            ValidationCriteria.RELEVANCE: 0.70,
            ValidationCriteria.CLARITY: 0.15,
        }
        overall_score = sum(
            score.score * weights[score.criterion]
            for score in criterion_scores
        )
        trust_score = self._calculate_trust_score(overall_score)
        recommendations = self._generate_recommendations(criterion_scores)
        
        result = ValidationResult(
            question=question,
            answer=answer,
            overall_score=overall_score,
            criterion_scores=criterion_scores,
            trust_score=trust_score,
            recommendations=recommendations
        )
        
        self.validation_history.append(result)
        self.trust_score_history.append(trust_score)
        return result
    
    def _score_completeness(self, question: str, answer: str) -> ValidationScore:
        """Score based on answer length relative to question complexity."""
        question_words = len(question.split())
        answer_words = len(answer.split())
        
        ratio = min(1.0, answer_words / max(question_words * 2, 10))
        score = 0.5 + (ratio * 0.5)
        return ValidationScore(
            criterion=ValidationCriteria.COMPLETENESS,
            score=score,
            reason=f"Answer length ratio: {ratio:.2f}"
        )
    
    def _score_relevance(self, question: str, answer: str) -> ValidationScore:
        """Score based on keyword overlap between question and answer."""
        question_words = self._normalize_words(question)
        answer_words = self._normalize_words(answer)
        
        overlap = len(question_words & answer_words)
        score = min(1.0, overlap / max(len(question_words), 1))
        return ValidationScore(
            criterion=ValidationCriteria.RELEVANCE,
            score=score,
            reason=f"Keyword overlap: {overlap}/{len(question_words)}"
        )

    @staticmethod
    def _normalize_words(text: str) -> Set[str]:
        """Normalize words for robust keyword overlap."""
        words = {
            word.lower()
            for word in re.findall(r"[a-zA-Z0-9]+", text)
            if len(word) > 2
        }
        meaningful = {
            SYNONYM_CANONICAL.get(word, word)
            for word in words
            if word not in STOP_WORDS
        }
        return meaningful
    
    def _score_clarity(self, answer: str) -> ValidationScore:
        """Score based on sentence structure and readability."""
        sentences = answer.count('.') + answer.count('!') + answer.count('?')
        words = len(answer.split())
        
        if sentences == 0:
            return ValidationScore(ValidationCriteria.CLARITY, 0.3, "No sentence structure")
        
        avg_sentence_length = words / sentences
        score = 1.0 if 10 <= avg_sentence_length <= 25 else 0.6
        return ValidationScore(
            criterion=ValidationCriteria.CLARITY,
            score=score,
            reason=f"Avg sentence length: {avg_sentence_length:.1f}"
        )
    
    def _calculate_trust_score(self, overall_score: float) -> float:
        """Calculate trust score (0-100) with historical smoothing."""
        base_score = overall_score * 100
        
        if not self.trust_score_history:
            return base_score
        
        # Exponential moving average
        alpha = 0.3
        last_score = self.trust_score_history[-1]
        trust_score = alpha * base_score + (1 - alpha) * last_score
        return trust_score
    
    def _generate_recommendations(self, criterion_scores: List[ValidationScore]) -> List[str]:
        """Generate improvement recommendations based on low scores."""
        recommendations = []
        for score in criterion_scores:
            if score.score < 0.5:
                if score.criterion == ValidationCriteria.COMPLETENESS:
                    recommendations.append("Provide more detailed answers")
                elif score.criterion == ValidationCriteria.RELEVANCE:
                    recommendations.append("Address the question more directly")
                elif score.criterion == ValidationCriteria.CLARITY:
                    recommendations.append("Improve sentence structure")
        return recommendations
    
    def get_trust_report(self) -> Dict:
        """Get trust score statistics."""
        if not self.trust_score_history:
            return {"message": "No validation history"}
        
        return {
            "average_trust_score": sum(self.trust_score_history) / len(self.trust_score_history),
            "total_validations": len(self.trust_score_history),
            "latest_trust_score": self.trust_score_history[-1],
            "trend": "improving" if len(self.trust_score_history) > 1 and self.trust_score_history[-1] > self.trust_score_history[-2] else "stable"
        }
