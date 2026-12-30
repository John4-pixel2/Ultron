"""
❓ QnA Simulator with Real-Time Validation
Dynamic question generation, trust scoring, and multi-language support (DE/EN)
"""

import asyncio
import json
import logging
import random
from dataclasses import dataclass, asdict
from datetime import datetime
from enum import Enum
from pathlib import Path
from typing import Dict, Any, List, Optional
import sys

PROJECT_ROOT = Path(__file__).parent.parent.parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from src.core.knowledge.centralized_manager import knowledge_manager

logger = logging.getLogger(__name__)


class DifficultyLevel(Enum):
    BASIC = "basic"
    INTERMEDIATE = "intermediate"
    ADVANCED = "advanced"
    EXPERT = "expert"


class QuestionCategory(Enum):
    TECHNICAL = "technical"
    SECURITY = "security"
    ARCHITECTURE = "architecture"
    BEST_PRACTICES = "best_practices"
    TROUBLESHOOTING = "troubleshooting"


@dataclass
class Question:
    id: str
    category: QuestionCategory
    difficulty: DifficultyLevel
    text_en: str
    text_de: str
    context: Dict[str, Any]
    expected_keywords: List[str]
    wrong_indicators: List[str]
    points: int


@dataclass
class Answer:
    question_id: str
    text: str
    language: str
    timestamp: str
    response_time_seconds: float


@dataclass
class ValidationResult:
    answer: Answer
    validation_score: float  # 0-100%
    trust_score: float  # 0-100%
    accuracy_score: float  # 0-100%
    feedback_en: str
    feedback_de: str
    matched_keywords: List[str]
    missing_keywords: List[str]
    red_flags: List[str]
    confidence: float
    details: Dict[str, Any]


class DynamicQuestionGenerator:
    """Generate context-aware questions dynamically"""

    def __init__(self):
        self.question_templates = {
            QuestionCategory.TECHNICAL: {
                DifficultyLevel.BASIC: [
                    ("What is {concept}?", "Was ist {concept}?"),
                    ("How do you implement {concept}?", "Wie implementiert man {concept}?"),
                    ("Explain {concept} in simple terms", "Erkläre {concept} einfach"),
                ],
                DifficultyLevel.INTERMEDIATE: [
                    ("Compare {concept1} and {concept2}", "Vergleiche {concept1} und {concept2}"),
                    ("When should you use {concept}?", "Wann sollte man {concept} verwenden?"),
                    ("What are pros and cons of {concept}?", "Was sind Vor- und Nachteile von {concept}?"),
                ],
                DifficultyLevel.ADVANCED: [
                    ("Design a {concept} system for {scenario}", "Entwerfe ein {concept}-System für {scenario}"),
                    ("Optimize {concept} for {constraint}", "Optimiere {concept} für {constraint}"),
                    ("Debug this {concept} issue: {problem}", "Debugge dieses {concept}-Problem: {problem}"),
                ],
            },
            QuestionCategory.SECURITY: {
                DifficultyLevel.BASIC: [
                    ("What is {vulnerability}?", "Was ist {vulnerability}?"),
                    ("How to prevent {attack}?", "Wie verhindert man {attack}?"),
                ],
                DifficultyLevel.INTERMEDIATE: [
                    ("Implement {security_measure} in {context}", "Implementiere {security_measure} in {context}"),
                    ("Audit {system} for {vulnerability}", "Prüfe {system} auf {vulnerability}"),
                ],
                DifficultyLevel.ADVANCED: [
                    ("Design secure {architecture} with {constraints}", "Entwerfe sichere {architecture} mit {constraints}"),
                ],
            },
        }

        self.concepts = {
            "technical": ["REST API", "WebSocket", "JWT", "OAuth2", "GraphQL", "Microservices"],
            "security": ["SQL Injection", "XSS", "CSRF", "RLS", "Encryption", "Authentication"],
            "architecture": ["Load Balancer", "Cache Layer", "Message Queue", "Service Mesh"],
        }

    def generate_question(
        self, 
        category: QuestionCategory, 
        difficulty: DifficultyLevel,
        context: Optional[Dict[str, Any]] = None
    ) -> Question:
        """Generate dynamic question based on context"""
        
        context = context or {}
        
        templates = self.question_templates.get(category, {}).get(
            difficulty, [("Generic question", "Generische Frage")]
        )
        
        template_en, template_de = random.choice(templates)
        
        concept = random.choice(self.concepts.get(category.value, ["system"]))
        
        text_en = template_en.format(
            concept=concept,
            concept1=concept,
            concept2=random.choice(self.concepts.get(category.value, ["alternative"])),
            scenario="high-traffic production",
            constraint="low latency",
            problem="connection timeout",
            vulnerability="injection attacks",
            attack="DDoS",
            security_measure="Row Level Security",
            system="API gateway",
            architecture="microservice",
            constraints="zero-trust"
        )
        
        text_de = template_de.format(
            concept=concept,
            concept1=concept,
            concept2=random.choice(self.concepts.get(category.value, ["Alternative"])),
            scenario="Hochlast-Produktion",
            constraint="niedrige Latenz",
            problem="Verbindungs-Timeout",
            vulnerability="Injection-Angriffe",
            attack="DDoS",
            security_measure="Row Level Security",
            system="API-Gateway",
            architecture="Microservice",
            constraints="Zero-Trust"
        )
        
        question_id = f"q_{category.value}_{difficulty.value}_{datetime.now().timestamp()}"
        
        expected_keywords = self._generate_expected_keywords(category, difficulty, concept)
        wrong_indicators = self._generate_wrong_indicators(category)
        
        return Question(
            id=question_id,
            category=category,
            difficulty=difficulty,
            text_en=text_en,
            text_de=text_de,
            context=context,
            expected_keywords=expected_keywords,
            wrong_indicators=wrong_indicators,
            points=self._calculate_points(difficulty)
        )

    def _generate_expected_keywords(
        self, category: QuestionCategory, difficulty: DifficultyLevel, concept: str
    ) -> List[str]:
        """Generate expected keywords for answer validation"""
        base_keywords = [concept.lower()]
        
        if category == QuestionCategory.SECURITY:
            base_keywords.extend(["secure", "authentication", "authorization", "encryption"])
        elif category == QuestionCategory.TECHNICAL:
            base_keywords.extend(["implement", "code", "function", "method"])
        
        if difficulty in [DifficultyLevel.ADVANCED, DifficultyLevel.EXPERT]:
            base_keywords.extend(["scalable", "performant", "optimize"])
        
        return base_keywords

    def _generate_wrong_indicators(self, category: QuestionCategory) -> List[str]:
        """Generate indicators of wrong/low-quality answers"""
        base_indicators = ["i don't know", "not sure", "maybe", "probably"]
        
        if category == QuestionCategory.SECURITY:
            base_indicators.extend(["just use md5", "security is not important"])
        
        return base_indicators

    def _calculate_points(self, difficulty: DifficultyLevel) -> int:
        """Calculate points for question difficulty"""
        points_map = {
            DifficultyLevel.BASIC: 10,
            DifficultyLevel.INTERMEDIATE: 25,
            DifficultyLevel.ADVANCED: 50,
            DifficultyLevel.EXPERT: 100,
        }
        return points_map.get(difficulty, 10)


class AnswerValidator:
    """Real-time answer validation with trust scoring"""

    def __init__(self):
        self.validation_history = []

    async def validate(
        self, answer: Answer, question: Question
    ) -> ValidationResult:
        """
        Validate answer with multi-dimensional scoring

        Scores:
          - Validation Score: Overall correctness (0-100%)
          - Trust Score: Confidence in answer quality (0-100%)
          - Accuracy Score: Keyword/content accuracy (0-100%)
        """
        start_time = datetime.now()

        answer_lower = answer.text.lower()

        matched_keywords = self._find_matched_keywords(
            answer_lower, question.expected_keywords
        )
        
        missing_keywords = [
            kw for kw in question.expected_keywords if kw.lower() not in answer_lower
        ]
        
        red_flags = self._find_red_flags(answer_lower, question.wrong_indicators)

        accuracy_score = self._calculate_accuracy_score(
            matched_keywords, question.expected_keywords, answer.text
        )

        trust_score = self._calculate_trust_score(
            accuracy_score, red_flags, answer.response_time_seconds
        )

        validation_score = self._calculate_validation_score(
            accuracy_score, trust_score, question.difficulty
        )

        confidence = self._calculate_confidence(
            len(matched_keywords), len(red_flags), accuracy_score
        )

        feedback_en, feedback_de = self._generate_feedback(
            validation_score, matched_keywords, missing_keywords, red_flags
        )

        result = ValidationResult(
            answer=answer,
            validation_score=validation_score,
            trust_score=trust_score,
            accuracy_score=accuracy_score,
            feedback_en=feedback_en,
            feedback_de=feedback_de,
            matched_keywords=matched_keywords,
            missing_keywords=missing_keywords,
            red_flags=red_flags,
            confidence=confidence,
            details={
                "question_difficulty": question.difficulty.value,
                "category": question.category.value,
                "points_earned": int(question.points * (validation_score / 100)),
                "validation_time_ms": (datetime.now() - start_time).total_seconds() * 1000,
            }
        )

        self.validation_history.append(result)

        return result

    def _find_matched_keywords(
        self, answer_lower: str, expected_keywords: List[str]
    ) -> List[str]:
        """Find matched keywords in answer"""
        return [kw for kw in expected_keywords if kw.lower() in answer_lower]

    def _find_red_flags(
        self, answer_lower: str, wrong_indicators: List[str]
    ) -> List[str]:
        """Find red flag phrases in answer"""
        return [flag for flag in wrong_indicators if flag in answer_lower]

    def _calculate_accuracy_score(
        self, matched_keywords: List[str], expected_keywords: List[str], answer: str
    ) -> float:
        """Calculate accuracy score based on keyword matching"""
        if not expected_keywords:
            return 50.0

        keyword_ratio = len(matched_keywords) / len(expected_keywords)

        length_bonus = min(len(answer.split()) / 50, 1.0) * 20

        accuracy = (keyword_ratio * 70) + length_bonus

        return min(accuracy, 100.0)

    def _calculate_trust_score(
        self, accuracy_score: float, red_flags: List[str], response_time: float
    ) -> float:
        """Calculate trust score"""
        base_trust = accuracy_score

        red_flag_penalty = len(red_flags) * 15
        base_trust -= red_flag_penalty

        if response_time < 5:
            base_trust -= 10
        elif response_time > 300:
            base_trust -= 5

        return max(min(base_trust, 100.0), 0.0)

    def _calculate_validation_score(
        self, accuracy_score: float, trust_score: float, difficulty: DifficultyLevel
    ) -> float:
        """Calculate overall validation score"""
        base_score = (accuracy_score * 0.6) + (trust_score * 0.4)

        difficulty_multiplier = {
            DifficultyLevel.BASIC: 1.0,
            DifficultyLevel.INTERMEDIATE: 0.95,
            DifficultyLevel.ADVANCED: 0.9,
            DifficultyLevel.EXPERT: 0.85,
        }

        return base_score * difficulty_multiplier.get(difficulty, 1.0)

    def _calculate_confidence(
        self, matched_count: int, red_flag_count: int, accuracy: float
    ) -> float:
        """Calculate validation confidence"""
        base_confidence = accuracy / 100

        if matched_count > 3:
            base_confidence += 0.1
        
        if red_flag_count > 0:
            base_confidence -= 0.2

        return max(min(base_confidence, 1.0), 0.0)

    def _generate_feedback(
        self,
        validation_score: float,
        matched_keywords: List[str],
        missing_keywords: List[str],
        red_flags: List[str]
    ) -> tuple[str, str]:
        """Generate bilingual feedback"""
        
        if validation_score >= 90:
            feedback_en = f"✅ Excellent answer! Score: {validation_score:.1f}%"
            feedback_de = f"✅ Ausgezeichnete Antwort! Bewertung: {validation_score:.1f}%"
        elif validation_score >= 70:
            feedback_en = f"👍 Good answer. Score: {validation_score:.1f}%"
            feedback_de = f"👍 Gute Antwort. Bewertung: {validation_score:.1f}%"
        elif validation_score >= 50:
            feedback_en = f"⚠️ Acceptable, but room for improvement. Score: {validation_score:.1f}%"
            feedback_de = f"⚠️ Akzeptabel, aber verbesserungswürdig. Bewertung: {validation_score:.1f}%"
        else:
            feedback_en = f"❌ Needs significant improvement. Score: {validation_score:.1f}%"
            feedback_de = f"❌ Deutliche Verbesserung nötig. Bewertung: {validation_score:.1f}%"

        if missing_keywords:
            feedback_en += f"\n💡 Consider including: {', '.join(missing_keywords[:3])}"
            feedback_de += f"\n💡 Erwäge einzubeziehen: {', '.join(missing_keywords[:3])}"

        if red_flags:
            feedback_en += f"\n⚠️ Warning: Detected uncertain/incorrect phrases"
            feedback_de += f"\n⚠️ Warnung: Unsichere/inkorrekte Formulierungen erkannt"

        return feedback_en, feedback_de

    def get_performance_summary(self) -> Dict[str, Any]:
        """Get validation performance summary"""
        if not self.validation_history:
            return {"message": "No validation history yet"}

        avg_validation = sum(v.validation_score for v in self.validation_history) / len(
            self.validation_history
        )
        avg_trust = sum(v.trust_score for v in self.validation_history) / len(
            self.validation_history
        )
        avg_accuracy = sum(v.accuracy_score for v in self.validation_history) / len(
            self.validation_history
        )

        return {
            "total_validations": len(self.validation_history),
            "avg_validation_score": round(avg_validation, 2),
            "avg_trust_score": round(avg_trust, 2),
            "avg_accuracy_score": round(avg_accuracy, 2),
            "high_performers": len([v for v in self.validation_history if v.validation_score >= 80]),
            "needs_improvement": len([v for v in self.validation_history if v.validation_score < 50]),
        }


class QnASimulator:
    """Complete QnA simulation system with validation"""

    def __init__(self):
        self.question_generator = DynamicQuestionGenerator()
        self.answer_validator = AnswerValidator()
        self.active_sessions = {}

        logger.info("❓ QnA Simulator initialized")

    async def start_session(
        self,
        session_id: str,
        num_questions: int = 5,
        difficulty: Optional[DifficultyLevel] = None,
        category: Optional[QuestionCategory] = None,
    ) -> Dict[str, Any]:
        """Start a new QnA session"""
        
        questions = []
        for _ in range(num_questions):
            cat = category or random.choice(list(QuestionCategory))
            diff = difficulty or random.choice(list(DifficultyLevel))
            
            question = self.question_generator.generate_question(cat, diff)
            questions.append(question)

        self.active_sessions[session_id] = {
            "questions": questions,
            "answers": [],
            "results": [],
            "started_at": datetime.now().isoformat(),
            "status": "active",
        }

        return {
            "success": True,
            "session_id": session_id,
            "total_questions": num_questions,
            "questions": [asdict(q) for q in questions],
        }

    async def submit_answer(
        self, session_id: str, question_id: str, answer_text: str, language: str = "en"
    ) -> ValidationResult:
        """Submit and validate an answer"""
        
        if session_id not in self.active_sessions:
            raise ValueError(f"Session {session_id} not found")

        session = self.active_sessions[session_id]
        
        question = next(
            (q for q in session["questions"] if q.id == question_id), None
        )
        
        if not question:
            raise ValueError(f"Question {question_id} not found in session")

        answer = Answer(
            question_id=question_id,
            text=answer_text,
            language=language,
            timestamp=datetime.now().isoformat(),
            response_time_seconds=(
                datetime.now()
                - datetime.fromisoformat(session["started_at"])
            ).total_seconds(),
        )

        result = await self.answer_validator.validate(answer, question)

        session["answers"].append(answer)
        session["results"].append(result)

        return result

    async def end_session(self, session_id: str) -> Dict[str, Any]:
        """End session and return summary"""
        
        if session_id not in self.active_sessions:
            raise ValueError(f"Session {session_id} not found")

        session = self.active_sessions[session_id]
        session["status"] = "completed"

        results = session["results"]
        
        total_score = sum(r.validation_score for r in results)
        total_points = sum(r.details["points_earned"] for r in results)
        max_points = sum(
            q.points for q in session["questions"]
        )

        return {
            "session_id": session_id,
            "total_questions": len(session["questions"]),
            "total_answered": len(results),
            "average_score": round(total_score / len(results), 2) if results else 0,
            "total_points_earned": total_points,
            "max_points": max_points,
            "percentage": round((total_points / max_points * 100), 2) if max_points > 0 else 0,
            "performance_breakdown": {
                "excellent": len([r for r in results if r.validation_score >= 90]),
                "good": len([r for r in results if 70 <= r.validation_score < 90]),
                "acceptable": len([r for r in results if 50 <= r.validation_score < 70]),
                "needs_improvement": len([r for r in results if r.validation_score < 50]),
            },
        }


qna_simulator = QnASimulator()


if __name__ == "__main__":
    import asyncio

    async def test_qna_system():
        """Test QnA system"""
        
        session_id = "test_session_1"
        
        print("🎯 Starting QnA Session...")
        session = await qna_simulator.start_session(
            session_id, num_questions=3, difficulty=DifficultyLevel.INTERMEDIATE
        )
        
        print(f"\n📋 Questions Generated: {session['total_questions']}")
        
        for i, q_dict in enumerate(session["questions"], 1):
            question = Question(**q_dict)
            print(f"\n{'='*60}")
            print(f"Q{i}: {question.text_en}")
            print(f"Kategorie: {question.category.value} | Schwierigkeit: {question.difficulty.value}")
            print(f"{'='*60}")
            
            test_answer = f"This is a test answer about {question.expected_keywords[0]} with detailed explanation of implementation and best practices for scalable systems."
            
            result = await qna_simulator.submit_answer(
                session_id, question.id, test_answer, "en"
            )
            
            print(f"\n📊 Validation Results:")
            print(f"  Validation Score: {result.validation_score:.1f}%")
            print(f"  Trust Score: {result.trust_score:.1f}%")
            print(f"  Accuracy Score: {result.accuracy_score:.1f}%")
            print(f"  Matched Keywords: {result.matched_keywords}")
            print(f"  Feedback (EN): {result.feedback_en}")
            print(f"  Feedback (DE): {result.feedback_de}")
        
        summary = await qna_simulator.end_session(session_id)
        
        print(f"\n{'='*60}")
        print("🏆 Session Summary")
        print(f"{'='*60}")
        print(f"Average Score: {summary['average_score']}%")
        print(f"Points: {summary['total_points_earned']}/{summary['max_points']}")
        print(f"Percentage: {summary['percentage']}%")
        print(f"Performance: {json.dumps(summary['performance_breakdown'], indent=2)}")

    asyncio.run(test_qna_system())
