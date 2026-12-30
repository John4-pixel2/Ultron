#!/usr/bin/env python3
"""
"""
import asyncio
import json
import random
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from pathlib import Path
from typing import Dict, List, Optional, Tuple, Any

class QuestionType(Enum):
    """Types of questions for the QnA simulator"""
    TECHNICAL = "technical"
    CONCEPTUAL = "conceptual"
    PRACTICAL = "practical"
    TROUBLESHOOTING = "troubleshooting"
    ARCHITECTURAL = "architectural"
    SECURITY = "security"
    PERFORMANCE = "performance"

class Difficulty(Enum):
    """Difficulty levels"""
    BEGINNER = "beginner"
    INTERMEDIATE = "intermediate"
    ADVANCED = "advanced"
    EXPERT = "expert"

@dataclass
class Question:
    """A question in the QnA simulator"""
    id: str
    type: QuestionType
    difficulty: Difficulty
    question: str
    correct_answer: str
    explanation: str
    context: str = ""
    tags: List[str] = field(default_factory=list)
    created_at: datetime = field(default_factory=datetime.now)

@dataclass
class AnswerAttempt:
    """An attempt to answer a question"""
    question_id: str
    user_answer: str
    confidence: float = 0.0
    time_taken_seconds: int = 0
    timestamp: datetime = field(default_factory=datetime.now)

@dataclass
class ValidationResult:
    """Result of answer validation"""
    is_correct: bool
    accuracy_score: float  # 0-100
    confidence_score: float  # 0-100
    explanation: str
    feedback: str
    improvement_suggestions: List[str] = field(default_factory=list)

@dataclass
class TrustScore:
    """Trust score tracking for answer reliability"""
    total_answers: int = 0
    correct_answers: int = 0
    average_confidence: float = 0.0
    average_accuracy: float = 0.0
    trust_score: float = 0.0  # 0-100
    streak_correct: int = 0
    best_streak: int = 0

class QnASimulator:
    """
    
    Features:
    - Dynamic question generation based on project context
    - Real-time validation scoring (0-100%)
    - Trust score system for answer reliability
    - Multi-language support (English/German)
    - Performance analytics and improvement tracking
    """
    
    def __init__(self, workspace_path: Optional[Path] = None):
        self.workspace_path = workspace_path or Path.cwd()
        self.questions_db_path = self.workspace_path / ".knowledge" / "qna_questions.json"
        self.trust_scores_path = self.workspace_path / ".knowledge" / "trust_scores.json"
        
        # Initialize databases
        self.questions: List[Question] = []
        self.trust_scores: Dict[str, TrustScore] = {}
        
        # Load existing data
        self._load_questions()
        self._load_trust_scores()
        
        # Question templates for dynamic generation
        self.question_templates = {
            QuestionType.TECHNICAL: [
                "How would you implement {concept} in {context}?",
                "What are the key considerations when working with {concept}?",
                "Explain the best practices for {concept} in {context}.",
                "What are common pitfalls when implementing {concept}?",
            ],
            QuestionType.CONCEPTUAL: [
                "Explain the relationship between {concept} and {related_concept}.",
                "Why is {concept} important in {context}?",
                "How does {concept} fit into the overall architecture?",
                "What are the trade-offs of using {concept}?",
            ],
            QuestionType.PRACTICAL: [
                "Write a code example demonstrating {concept}.",
                "How would you debug an issue with {concept}?",
                "What tools would you use to work with {concept}?",
                "Describe a real-world scenario where {concept} is useful.",
            ],
            QuestionType.TROUBLESHOOTING: [
                "How would you troubleshoot a {concept} failure?",
                "What are common error patterns with {concept}?",
                "How do you diagnose performance issues with {concept}?",
                "What monitoring would you set up for {concept}?",
            ],
            QuestionType.ARCHITECTURAL: [
                "How should {concept} be integrated into the system architecture?",
                "What are the scalability implications of {concept}?",
                "How does {concept} affect system design decisions?",
                "What patterns work well with {concept}?",
            ],
            QuestionType.SECURITY: [
                "What security considerations apply to {concept}?",
                "How would you secure {concept} in production?",
                "What are common vulnerabilities with {concept}?",
                "How do you audit {concept} for security issues?",
            ],
            QuestionType.PERFORMANCE: [
                "How would you optimize {concept} for performance?",
                "What are the performance bottlenecks in {concept}?",
                "How do you measure the performance of {concept}?",
                "What caching strategies work well with {concept}?",
            ],
        }
        
        # German question templates (Multi-Language Support)
        self.question_templates_de = {
            QuestionType.TECHNICAL: [
                "Wie würdest du {concept} in {context} implementieren?",
                "Was sind die wichtigsten Überlegungen bei der Arbeit mit {concept}?",
                "Erkläre die Best Practices für {concept} in {context}.",
                "Was sind häufige Fallstricke bei der Implementierung von {concept}?",
            ],
            QuestionType.CONCEPTUAL: [
                "Erkläre die Beziehung zwischen {concept} und {related_concept}.",
                "Warum ist {concept} wichtig in {context}?",
                "Wie passt {concept} in die Gesamtsystemarchitektur?",
                "Was sind die Trade-offs bei der Verwendung von {concept}?",
            ],
            QuestionType.PRACTICAL: [
                "Schreibe ein Code-Beispiel, das {concept} demonstriert.",
                "Wie würdest du ein Problem mit {concept} debuggen?",
                "Welche Tools würdest du für {concept} verwenden?",
                "Beschreibe ein reales Szenario, in dem {concept} nützlich ist.",
            ],
            QuestionType.TROUBLESHOOTING: [
                "Wie würdest du einen {concept}-Ausfall diagnostizieren?",
                "Was sind häufige Fehlermuster bei {concept}?",
                "Wie diagnostizierst du Performance-Probleme mit {concept}?",
                "Welches Monitoring würdest du für {concept} einrichten?",
            ],
            QuestionType.ARCHITECTURAL: [
                "Wie sollte {concept} in die Systemarchitektur integriert werden?",
                "Was sind die Skalierbarkeitsimplikationen von {concept}?",
                "Wie beeinflusst {concept} Systemdesign-Entscheidungen?",
                "Welche Patterns funktionieren gut mit {concept}?",
            ],
            QuestionType.SECURITY: [
                "Welche Sicherheitsaspekte gelten für {concept}?",
                "Wie würdest du {concept} in Produktion absichern?",
                "Was sind häufige Schwachstellen bei {concept}?",
                "Wie auditierst du {concept} auf Sicherheitsprobleme?",
            ],
            QuestionType.PERFORMANCE: [
                "Wie würdest du {concept} für Performance optimieren?",
                "Was sind die Performance-Engpässe bei {concept}?",
                "Wie misst du die Performance von {concept}?",
                "Welche Caching-Strategien funktionieren gut mit {concept}?",
            ],
        }

        # Context-specific concepts
        self.context_concepts = {
            "swarm_orchestrator": [
                "agent coordination", "parallel execution", "error recovery", 
                "confidence scoring", "learning cycles", "improvement loops"
            ],
            "database": [
                "query optimization", "indexing strategies", "connection pooling",
                "transaction management", "schema design", "performance tuning"
            ],
            "api": [
                "REST design", "authentication", "rate limiting", "error handling",
                "versioning", "documentation"
            ],
            "frontend": [
                "component architecture", "state management", "performance optimization",
                "user experience", "responsive design", "accessibility"
            ],
            "security": [
                "authentication", "authorization", "encryption", "input validation",
                "secure coding", "audit logging"
            ],
        }

    def _load_questions(self):
        """Load existing questions from database"""
        if self.questions_db_path.exists():
            try:
                with open(self.questions_db_path, 'r') as f:
                    data = json.load(f)
                    self.questions = [
                        Question(
                            id=q['id'],
                            type=QuestionType(q['type']),
                            difficulty=Difficulty(q['difficulty']),
                            question=q['question'],
                            correct_answer=q['correct_answer'],
                            explanation=q['explanation'],
                            context=q.get('context', ''),
                            tags=q.get('tags', []),
                            created_at=datetime.fromisoformat(q['created_at'])
                        ) for q in data
                    ]
            except Exception as e:
                print(f"Warning: Could not load questions: {e}")

    def _load_trust_scores(self):
        """Load trust scores from database"""
        if self.trust_scores_path.exists():
            try:
                with open(self.trust_scores_path, 'r') as f:
                    data = json.load(f)
                    self.trust_scores = {
                        user: TrustScore(**scores) for user, scores in data.items()
                    }
            except Exception as e:
                print(f"Warning: Could not load trust scores: {e}")

    def _save_questions(self):
        """Save questions to database"""
        self.questions_db_path.parent.mkdir(parents=True, exist_ok=True)
        with open(self.questions_db_path, 'w') as f:
            data = [
                {
                    'id': q.id,
                    'type': q.type.value,
                    'difficulty': q.difficulty.value,
                    'question': q.question,
                    'correct_answer': q.correct_answer,
                    'explanation': q.explanation,
                    'context': q.context,
                    'tags': q.tags,
                    'created_at': q.created_at.isoformat()
                } for q in self.questions
            ]
            json.dump(data, f, indent=2)

    def _save_trust_scores(self):
        """Save trust scores to database"""
        self.trust_scores_path.parent.mkdir(parents=True, exist_ok=True)
        with open(self.trust_scores_path, 'w') as f:
            data = {
                user: {
                    'total_answers': scores.total_answers,
                    'correct_answers': scores.correct_answers,
                    'average_confidence': scores.average_confidence,
                    'average_accuracy': scores.average_accuracy,
                    'trust_score': scores.trust_score,
                    'streak_correct': scores.streak_correct,
                    'best_streak': scores.best_streak
                } for user, scores in self.trust_scores.items()
            }
            json.dump(data, f, indent=2)

    def generate_dynamic_question(
        self,
        context: str,
        difficulty: Difficulty = Difficulty.INTERMEDIATE,
        language: str = "en",
    ) -> Question:
        """
        Generate a question dynamically based on context and difficulty.

        Args:
            context: Project context (e.g. "swarm_orchestrator", "database")
            difficulty: Question difficulty level
            language: "en" or "de" — selects question template language
        """
        # Select question type based on context
        context_types = {
            "swarm_orchestrator": [QuestionType.TECHNICAL, QuestionType.ARCHITECTURAL, QuestionType.CONCEPTUAL],
            "database": [QuestionType.TECHNICAL, QuestionType.PERFORMANCE, QuestionType.TROUBLESHOOTING],
            "api": [QuestionType.TECHNICAL, QuestionType.SECURITY, QuestionType.ARCHITECTURAL],
            "frontend": [QuestionType.PRACTICAL, QuestionType.CONCEPTUAL, QuestionType.PERFORMANCE],
            "security": [QuestionType.SECURITY, QuestionType.TROUBLESHOOTING, QuestionType.TECHNICAL],
        }

        available_types = context_types.get(context, list(QuestionType))
        question_type = random.choice(available_types)

        # Select concept from context
        concepts = self.context_concepts.get(context, ["general concepts"])
        concept = random.choice(concepts)

        # Select template based on language
        templates = (
            self.question_templates_de.get(question_type, self.question_templates[question_type])
            if language == "de"
            else self.question_templates[question_type]
        )
        template = random.choice(templates)

        # Generate question text
        question_text = template.format(
            concept=concept,
            context=context,
            related_concept=random.choice(concepts) if len(concepts) > 1 else concept
        )

        # Generate answer via LLM if available, else fallback
        answer_text, explanation = self._generate_answer_and_explanation(
            question_text, concept, context, language
        )

        # Create question
        question = Question(
            id=f"q_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{random.randint(1000, 9999)}",
            type=question_type,
            difficulty=difficulty,
            question=question_text,
            correct_answer=answer_text,
            explanation=explanation,
            context=context,
            tags=[context, concept, question_type.value, language],
        )

        # Add to questions database
        self.questions.append(question)
        self._save_questions()

        return question

    def _generate_answer_and_explanation(
        self, question_text: str, concept: str, context: str, language: str
    ) -> Tuple[str, str]:
        """
        Generate a reference answer and explanation.

        Uses UnifiedLLMClient (FreeLLM) when available for real answers.
        Falls back to placeholder text when no LLM is reachable.
        """
        try:
            from dotenv import load_dotenv
            load_dotenv()

            from src.ai.unified_llm_client import UnifiedLLMClient, LLMProvider
            import os

            llm = UnifiedLLMClient(
                free_llm_url=os.getenv("FREE_LLM_API_URL"),
                api_key=os.getenv("FREE_LLM_API_KEY"),
                force_provider=LLMProvider.FREE_LLM_API,
            )

            lang_instruction = (
                "Antworte auf Deutsch." if language == "de" else "Answer in English."
            )
            system_prompt = (
                "You are a concise technical Q&A reference. "
                f"{lang_instruction} "
                "Provide a correct reference answer (2-4 sentences), "
                "then a blank line, then a one-sentence explanation of the key concept."
            )
            user_prompt = f"Question: {question_text}"

            # Run async LLM call in a worker thread so this works both from
            # sync and async contexts (asyncio.run cannot nest in a loop)
            import concurrent.futures

            with concurrent.futures.ThreadPoolExecutor(max_workers=1) as pool:
                response = pool.submit(
                    asyncio.run, llm.get_text_response(system_prompt, user_prompt)
                ).result(timeout=45)

            if response.get("success") and not response.get("simulated"):
                content = response.get("content", "")
                if isinstance(content, str) and len(content) > 20:
                    parts = content.split("\n\n", 1)
                    answer = parts[0].strip()
                    explanation = (
                        parts[1].strip()
                        if len(parts) > 1
                        else f"Key concept: {concept} in {context}."
                    )
                    return answer, explanation
        except Exception as e:
            print(f"⚠️ LLM answer generation failed, using placeholder: {e}")

        # Fallback placeholder
        answer_text = f"This is a sample answer about {concept} in {context}."
        explanation = f"Understanding {concept} is crucial for working with {context}."
        return answer_text, explanation

    def validate_answer(self, question: Question, attempt: AnswerAttempt) -> ValidationResult:
        """
        Validate an answer attempt with detailed scoring.

        Uses LLM-based semantic evaluation when available, falls back to
        word-overlap similarity otherwise.
        """
        accuracy_score = self._llm_validate(question, attempt)
        if accuracy_score is None:
            similarity = self._calculate_similarity(attempt.user_answer, question.correct_answer)
            accuracy_score = min(100, similarity * 100)
        
        # Determine if correct (threshold based on difficulty)
        correctness_threshold = {
            Difficulty.BEGINNER: 60,
            Difficulty.INTERMEDIATE: 70,
            Difficulty.ADVANCED: 80,
            Difficulty.EXPERT: 90
        }
        
        threshold = correctness_threshold[question.difficulty]
        is_correct = accuracy_score >= threshold
        
        # Generate feedback
        if is_correct:
            feedback = "Correct! Well done."
            improvement_suggestions = []
        else:
            feedback = f"Not quite right. Your answer is {accuracy_score:.1f}% similar to the expected answer."
            improvement_suggestions = [
                f"Focus on: {question.context}",
                f"Study: {', '.join(question.tags[:2])}",
                "Consider the key concepts more carefully"
            ]
        
        return ValidationResult(
            is_correct=is_correct,
            accuracy_score=accuracy_score,
            confidence_score=attempt.confidence * 100,
            explanation=question.explanation,
            feedback=feedback,
            improvement_suggestions=improvement_suggestions
        )

    def _llm_validate(self, question: Question, attempt: AnswerAttempt) -> Optional[float]:
        """
        Use LLM to semantically score an answer (0-100).
        Returns None if LLM unavailable or response unparseable.
        """
        try:
            from dotenv import load_dotenv
            load_dotenv()

            from src.ai.unified_llm_client import UnifiedLLMClient, LLMProvider
            import os

            llm = UnifiedLLMClient(
                free_llm_url=os.getenv("FREE_LLM_API_URL"),
                api_key=os.getenv("FREE_LLM_API_KEY"),
                force_provider=LLMProvider.FREE_LLM_API,
            )

            system_prompt = (
                "You are a strict technical answer grader. "
                "Score the user's answer against the reference answer on a scale of 0-100 "
                "based on correctness and completeness. "
                "Reply with ONLY a number between 0 and 100, nothing else."
            )
            user_prompt = (
                f"Question: {question.question}\n"
                f"Reference answer: {question.correct_answer}\n"
                f"User answer: {attempt.user_answer}\n\n"
                "Score (0-100):"
            )

            import concurrent.futures

            with concurrent.futures.ThreadPoolExecutor(max_workers=1) as pool:
                response = pool.submit(
                    asyncio.run, llm.get_text_response(system_prompt, user_prompt)
                ).result(timeout=45)

            if response.get("success") and not response.get("simulated"):
                content = response.get("content", "")
                if isinstance(content, str):
                    import re
                    match = re.search(r"(\d{1,3})", content)
                    if match:
                        score = min(100, max(0, int(match.group(1))))
                        return float(score)
        except Exception as e:
            print(f"⚠️ LLM validation failed, using word overlap: {e}")

        return None

    def _calculate_similarity(self, text1: str, text2: str) -> float:
        """
        Calculate similarity between two texts (simplified version)
        In a real system, this would use semantic similarity algorithms
        """
        # Simple word overlap similarity
        words1 = set(text1.lower().split())
        words2 = set(text2.lower().split())
        
        if not words1 or not words2:
            return 0.0
        
        intersection = words1.intersection(words2)
        union = words1.union(words2)
        
        return len(intersection) / len(union)

    def update_trust_score(self, user_id: str, validation_result: ValidationResult) -> TrustScore:
        """
        Update trust score for a user based on validation results
        """
        if user_id not in self.trust_scores:
            self.trust_scores[user_id] = TrustScore()
        
        scores = self.trust_scores[user_id]
        
        # Update totals
        scores.total_answers += 1
        if validation_result.is_correct:
            scores.correct_answers += 1
            scores.streak_correct += 1
            scores.best_streak = max(scores.best_streak, scores.streak_correct)
        else:
            scores.streak_correct = 0
        
        # Update averages
        scores.average_confidence = (
            (scores.average_confidence * (scores.total_answers - 1) + validation_result.confidence_score) 
            / scores.total_answers
        )
        scores.average_accuracy = (
            (scores.average_accuracy * (scores.total_answers - 1) + validation_result.accuracy_score) 
            / scores.total_answers
        )
        
        # Calculate trust score (weighted combination)
        accuracy_weight = 0.6
        confidence_weight = 0.2
        consistency_weight = 0.2
        
        accuracy_component = scores.average_accuracy * accuracy_weight
        confidence_component = min(100, scores.average_confidence) * confidence_weight
        consistency_component = min(100, (scores.correct_answers / max(1, scores.total_answers)) * 100) * consistency_weight
        
        scores.trust_score = accuracy_component + confidence_component + consistency_component
        
        # Save updated scores
        self._save_trust_scores()
        
        return scores

    def get_questions_for_context(self, context: str, difficulty: Optional[Difficulty] = None, limit: int = 10) -> List[Question]:
        """Get questions for a specific context"""
        questions = [q for q in self.questions if q.context == context]
        
        if difficulty:
            questions = [q for q in questions if q.difficulty == difficulty]
        
        # Sort by creation date (newest first) and limit
        questions.sort(key=lambda q: q.created_at, reverse=True)
        return questions[:limit]

    def get_user_trust_score(self, user_id: str) -> Optional[TrustScore]:
        """Get trust score for a user"""
        return self.trust_scores.get(user_id)

    def get_performance_metrics(self, user_id: str) -> Dict[str, Any]:
        """Get performance metrics for a user"""
        scores = self.trust_scores.get(user_id)
        if not scores:
            return {"message": "No data available for this user"}
        
        user_questions = [q for q in self.questions if q.tags]  # In a real system, track which questions user answered
        
        return {
            "trust_score": scores.trust_score,
            "total_answers": scores.total_answers,
            "accuracy_rate": (scores.correct_answers / max(1, scores.total_answers)) * 100,
            "average_confidence": scores.average_confidence,
            "average_accuracy": scores.average_accuracy,
            "current_streak": scores.streak_correct,
            "best_streak": scores.best_streak,
            "questions_answered": len(user_questions),
            "improvement_needed": scores.trust_score < 70
        }

    async def run_qna_session(
        self,
        user_id: str,
        context: str,
        num_questions: int = 5,
        language: str = "en",
    ) -> Dict[str, Any]:
        """
        Run a complete QnA session for a user.

        Args:
            user_id: User identifier for trust score tracking
            context: Project context for question generation
            num_questions: Number of questions in the session
            language: "en" or "de"
        """
        session_results = []

        for i in range(num_questions):
            # Generate or select a question
            question = self.generate_dynamic_question(context, language=language)
            
            print(f"\nQuestion {i+1}/{num_questions}:")
            print(f"Type: {question.type.value} | Difficulty: {question.difficulty.value}")
            print(f"Question: {question.question}")
            
            # Simulate user answer (in a real system, this would come from user input)
            simulated_answer = f"This is my answer about {question.context}."
            simulated_confidence = random.uniform(0.5, 1.0)
            
            attempt = AnswerAttempt(
                question_id=question.id,
                user_answer=simulated_answer,
                confidence=simulated_confidence,
                time_taken_seconds=random.randint(30, 300)
            )
            
            # Validate answer
            validation = self.validate_answer(question, attempt)
            
            # Update trust score
            updated_scores = self.update_trust_score(user_id, validation)
            
            # Store result
            session_results.append({
                "question": question.question,
                "answer": simulated_answer,
                "validation": validation,
                "trust_score": updated_scores.trust_score
            })
            
            print(f"Accuracy: {validation.accuracy_score:.1f}%")
            print(f"Feedback: {validation.feedback}")
        
        # Get final metrics
        final_metrics = self.get_performance_metrics(user_id)
        
        return {
            "session_results": session_results,
            "final_metrics": final_metrics,
            "session_completed": True
        }


# Convenience functions
async def test_qna_simulator():
    """Test the QnA simulator"""
    simulator = QnASimulator()
    
    print(" Testing QnA Simulator")
    print("=" * 50)
    
    # Test dynamic question generation
    print("\n1. Testing Dynamic Question Generation:")
    question = simulator.generate_dynamic_question("swarm_orchestrator", Difficulty.INTERMEDIATE)
    print(f"Generated: {question.question}")
    print(f"Type: {question.type.value}")
    print(f"Tags: {', '.join(question.tags)}")
    
    # Test answer validation
    print("\n2. Testing Answer Validation:")
    attempt = AnswerAttempt(
        question_id=question.id,
        user_answer="This is a test answer about swarm coordination.",
        confidence=0.8
    )
    
    validation = simulator.validate_answer(question, attempt)
    print(f"Accuracy: {validation.accuracy_score:.1f}%")
    print(f"Correct: {validation.is_correct}")
    print(f"Feedback: {validation.feedback}")
    
    # Test trust score tracking
    print("\n3. Testing Trust Score Tracking:")
    scores = simulator.update_trust_score("test_user", validation)
    print(f"Trust Score: {scores.trust_score:.1f}")
    print(f"Total Answers: {scores.total_answers}")
    print(f"Correct Answers: {scores.correct_answers}")
    
    # Test full session
    print("\n4. Testing Full QnA Session:")
    session_result = await simulator.run_qna_session("test_user", "swarm_orchestrator", 3)
    print(f"Session completed: {session_result['session_completed']}")
    print(f"Final trust score: {session_result['final_metrics']['trust_score']:.1f}")
    
    print("\n QnA Simulator Test Complete!")


if __name__ == "__main__":
    asyncio.run(test_qna_simulator())
