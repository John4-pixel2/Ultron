"""
🎯 QnA Simulator mit Validation für Multica
Dynamischer QnA-Generator mit Real-Time Scoring und Trust Metrics
"""

import asyncio
import json
import logging
import random
import sys
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, Any, List, Optional, Tuple
from dataclasses import dataclass, asdict

PROJECT_ROOT = Path(__file__).parent
sys.path.insert(0, str(PROJECT_ROOT))

logger = logging.getLogger(__name__)

@dataclass
class QnAItem:
    """QnA Item mit Scoring"""
    question: str
    answer: str
    category: str
    difficulty: str
    validation_score: float
    trust_score: float
    response_time: float
    user_feedback: Optional[int] = None  # 1-5 rating
    timestamp: str = ""
    
    def __post_init__(self):
        if not self.timestamp:
            self.timestamp = datetime.now().isoformat()

class QnAValidationEngine:
    """Real-Time Validation Engine für Antworten"""
    
    def __init__(self):
        self.validation_criteria = {
            "relevance": 0.3,      # Relevanz zur Frage
            "accuracy": 0.25,      # Faktische Korrektheit
            "completeness": 0.2,    # Vollständigkeit der Antwort
            "clarity": 0.15,        # Verständlichkeit
            "context": 0.1          # Berücksichtigung des Kontexts
        }
        
        self.trust_factors = {
            "historical_accuracy": 0.4,
            "response_consistency": 0.3,
            "expertise_level": 0.2,
            "user_satisfaction": 0.1
        }
    
    def validate_answer(self, question: str, answer: str, context: Dict[str, Any] = None) -> float:
        """Validiert Antwort und gibt Score 0-100 zurück"""
        scores = {}
        
        # Relevanz Score
        scores["relevance"] = self._calculate_relevance(question, answer)
        
        # Accuracy Score (basierend auf Keywords und Patterns)
        scores["accuracy"] = self._calculate_accuracy(question, answer)
        
        # Completeness Score
        scores["completeness"] = self._calculate_completeness(question, answer)
        
        # Clarity Score
        scores["clarity"] = self._calculate_clarity(answer)
        
        # Context Score
        scores["context"] = self._calculate_context_score(answer, context)
        
        # Weighted Gesamtscore
        total_score = sum(
            scores[criterion] * weight 
            for criterion, weight in self.validation_criteria.items()
        )
        
        return min(total_score * 100, 100.0)
    
    def calculate_trust_score(self, historical_data: List[QnAItem]) -> float:
        """Berechnet Trust Score basierend auf historischen Daten"""
        if not historical_data:
            return 50.0  # Default Trust Score
        
        factors = {}
        
        # Historical Accuracy
        factors["historical_accuracy"] = self._calculate_historical_accuracy(historical_data)
        
        # Response Consistency
        factors["response_consistency"] = self._calculate_response_consistency(historical_data)
        
        # Expertise Level
        factors["expertise_level"] = self._calculate_expertise_level(historical_data)
        
        # User Satisfaction
        factors["user_satisfaction"] = self._calculate_user_satisfaction(historical_data)
        
        # Weighted Trust Score
        trust_score = sum(
            factors[factor] * weight 
            for factor, weight in self.trust_factors.items()
        )
        
        return min(trust_score * 100, 100.0)
    
    def _calculate_relevance(self, question: str, answer: str) -> float:
        """Berechnet Relevanz zwischen Frage und Antwort"""
        question_words = set(question.lower().split())
        answer_words = set(answer.lower().split())
        
        if not question_words:
            return 0.0
        
        overlap = len(question_words.intersection(answer_words))
        return min(overlap / len(question_words), 1.0)
    
    def _calculate_accuracy(self, question: str, answer: str) -> float:
        """Berechnet Accuracy basierend auf technischen Keywords"""
        tech_keywords = {
            "python": ["python", "py", "programming", "code"],
            "banking": ["bank", "finance", "payment", "transaction"],
            "security": ["security", "vulnerability", "encryption", "auth"],
            "swarm": ["swarm", "agent", "coordination", "orchestration"],
            "database": ["database", "sql", "query", "schema"]
        }
        
        question_domain = None
        for domain, keywords in tech_keywords.items():
            if any(kw in question.lower() for kw in keywords):
                question_domain = domain
                break
        
        if question_domain:
            domain_keywords = tech_keywords.get(question_domain, [])
            domain_matches = sum(1 for kw in domain_keywords if kw in answer.lower())
            return min(domain_matches / max(len(domain_keywords), 1), 1.0)
        
        return 0.7  # Default für allgemeine Fragen
    
    def _calculate_completeness(self, question: str, answer: str) -> float:
        """Berechnet Vollständigkeit der Antwort"""
        answer_length = len(answer.split())
        
        if answer_length < 5:
            return 0.2
        elif answer_length < 20:
            return 0.6
        elif answer_length < 50:
            return 0.8
        else:
            return 1.0
    
    def _calculate_clarity(self, answer: str) -> float:
        """Berechnet Verständlichkeit"""
        # Einfache Metriken: Satzlänge, Komplexität
        sentences = answer.split('.')
        if not sentences:
            return 0.0
        
        avg_sentence_length = sum(len(s.split()) for s in sentences) / len(sentences)
        
        # Optimale Satzlänge: 10-20 Wörter
        if 10 <= avg_sentence_length <= 20:
            return 1.0
        elif avg_sentence_length < 10:
            return 0.7
        else:
            return max(0.5, 1.0 - (avg_sentence_length - 20) / 50)
    
    def _calculate_context_score(self, answer: str, context: Dict[str, Any] = None) -> float:
        """Berechnet Context-Awareness Score"""
        if not context:
            return 0.5  # Default wenn kein Kontext
        
        context_score = 0.5
        
        # Prüfe ob Antwort auf Kontext eingeht
        if "project" in context and any(word in answer.lower() for word in ["project", "system", "application"]):
            context_score += 0.2
        
        if "user_role" in context and any(word in answer.lower() for word in ["developer", "user", "admin"]):
            context_score += 0.2
        
        if "priority" in context and any(word in answer.lower() for word in ["urgent", "important", "critical"]):
            context_score += 0.1
        
        return min(context_score, 1.0)
    
    def _calculate_historical_accuracy(self, historical_data: List[QnAItem]) -> float:
        """Berechnet historische Genauigkeit"""
        if not historical_data:
            return 0.5
        
        recent_items = historical_data[-10:]  # Letzte 10 Einträge
        avg_validation = sum(item.validation_score for item in recent_items) / len(recent_items)
        return avg_validation / 100.0
    
    def _calculate_response_consistency(self, historical_data: List[QnAItem]) -> float:
        """Berechnet Antwort-Konsistenz"""
        if len(historical_data) < 2:
            return 0.8
        
        # Einfache Konsistenz-Messung basierend auf ähnlichen Fragen
        similar_questions = {}
        for item in historical_data:
            category = item.category
            if category not in similar_questions:
                similar_questions[category] = []
            similar_questions[category].append(item.validation_score)
        
        consistency_scores = []
        for category, scores in similar_questions.items():
            if len(scores) > 1:
                avg_score = sum(scores) / len(scores)
                variance = sum((score - avg_score) ** 2 for score in scores) / len(scores)
                consistency_scores.append(1.0 - min(variance, 1.0))
        
        return sum(consistency_scores) / len(consistency_scores) if consistency_scores else 0.8
    
    def _calculate_expertise_level(self, historical_data: List[QnAItem]) -> float:
        """Berechnet Expertise-Level"""
        if not historical_data:
            return 0.5
        
        # Basierend auf Difficulty und Success Rate
        high_difficulty_success = sum(
            1 for item in historical_data 
            if item.difficulty == "hard" and item.validation_score > 70
        )
        total_hard = sum(1 for item in historical_data if item.difficulty == "hard")
        
        if total_hard == 0:
            return 0.6
        
        success_rate = high_difficulty_success / total_hard
        return min(success_rate + 0.2, 1.0)
    
    def _calculate_user_satisfaction(self, historical_data: List[QnAItem]) -> float:
        """Berechnet User Satisfaction"""
        rated_items = [item for item in historical_data if item.user_feedback is not None]
        
        if not rated_items:
            return 0.75  # Default
        
        avg_rating = sum(item.user_feedback for item in rated_items) / len(rated_items)
        return avg_rating / 5.0

class MulticaQnASimulator:
    """Haupt QnA Simulator für Multica Integration"""
    
    def __init__(self):
        self.validation_engine = QnAValidationEngine()
        self.qna_history: List[QnAItem] = []
        self.categories = ["technical", "banking", "security", "swarm", "general"]
        self.difficulties = ["easy", "medium", "hard"]
        
        # Multica-spezifische Question Templates
        self.question_templates = {
            "technical": [
                "How do I implement {feature} in {technology}?",
                "What's the best approach for {task}?",
                "Can you explain {concept} in simple terms?",
                "How to optimize {component} performance?"
            ],
            "banking": [
                "How secure are {payment_method} transactions?",
                "What compliance requirements for {banking_feature}?",
                "How to integrate {banking_api}?",
                "Best practices for {security_aspect} in banking?"
            ],
            "security": [
                "How to prevent {vulnerability}?",
                "What are the risks of {threat}?",
                "How to implement {security_measure}?",
                "Security considerations for {system_type}?"
            ],
            "swarm": [
                "How to coordinate {agent_count} agents for {task}?",
                "What's the best swarm strategy for {problem}?",
                "How to optimize swarm {performance_metric}?",
                "Error handling in swarm {component}?"
            ],
            "general": [
                "What should I prioritize for {goal}?",
                "How to measure {metric}?",
                "Best practices for {process}?",
                "Common pitfalls in {domain}?"
            ]
        }
        
        logger.info("🎯 Multica QnA Simulator initialized")
    
    def generate_dynamic_question(self, category: str = None, difficulty: str = None) -> str:
        """Generiert dynamische Frage basierend auf Projekt-Kontext"""
        if category is None:
            category = random.choice(self.categories)
        
        if difficulty is None:
            difficulty = random.choice(self.difficulties)
        
        templates = self.question_templates.get(category, self.question_templates["general"])
        template = random.choice(templates)
        
        # Platzhalter ersetzen
        placeholders = self._get_placeholders_for_category(category)
        filled_template = template.format(**placeholders)
        
        return filled_template
    
    def _get_placeholders_for_category(self, category: str) -> Dict[str, str]:
        """Gibt Platzhalter für Kategorie zurück"""
        placeholders = {
            "technical": {
                "feature": random.choice(["API endpoints", "database connections", "authentication"]),
                "technology": random.choice(["Python", "FastAPI", "PostgreSQL", "React"]),
                "task": random.choice(["error handling", "data validation", "performance optimization"]),
                "concept": random.choice(["swarm coordination", "agent communication", "parallel execution"]),
                "component": random.choice(["database queries", "API responses", "agent processing"])
            },
            "banking": {
                "payment_method": random.choice(["credit card", "wire transfer", "digital wallet"]),
                "banking_feature": random.choice(["payment processing", "account management", "transaction monitoring"]),
                "banking_api": random.choice(["Stripe", "Plaid", "Bank API"]),
                "security_aspect": random.choice(["data encryption", "user authentication", "transaction signing"]),
                "compliance_type": random.choice(["KYC", "AML", "GDPR", "PCI-DSS"])
            },
            "security": {
                "vulnerability": random.choice(["SQL injection", "XSS", "CSRF"]),
                "threat": random.choice(["data breach", "unauthorized access", "DDoS attacks"]),
                "security_measure": random.choice(["input validation", "encryption", "rate limiting"]),
                "system_type": random.choice(["web applications", "APIs", "databases"])
            },
            "swarm": {
                "agent_count": random.choice(["3", "5", "10"]),
                "task": random.choice(["data processing", "security analysis", "UI optimization"]),
                "problem": random.choice(["performance bottlenecks", "resource conflicts", "communication delays"]),
                "performance_metric": random.choice(["response time", "throughput", "resource utilization"]),
                "component": random.choice(["coordination", "communication", "task distribution"])
            },
            "general": {
                "goal": random.choice(["project success", "team productivity", "system reliability"]),
                "metric": random.choice(["performance", "security", "user satisfaction"]),
                "process": random.choice(["development", "testing", "deployment"]),
                "domain": random.choice(["software development", "system architecture", "project management"])
            }
        }
        
        return placeholders.get(category, placeholders["general"])
    
    async def process_qna_session(self, question: str, context: Dict[str, Any] = None) -> Dict[str, Any]:
        """Verarbeitet komplette QnA Session mit Validation"""
        start_time = datetime.now()
        
        # Antwort generieren (simuliert)
        answer = await self._generate_answer(question, context)
        
        # Validation durchführen
        validation_score = self.validation_engine.validate_answer(question, answer, context)
        
        # Trust Score berechnen
        trust_score = self.validation_engine.calculate_trust_score(self.qna_history)
        
        # Response Time berechnen
        response_time = (datetime.now() - start_time).total_seconds()
        
        # QnA Item erstellen
        category = self._categorize_question(question)
        difficulty = self._estimate_difficulty(question)
        
        qna_item = QnAItem(
            question=question,
            answer=answer,
            category=category,
            difficulty=difficulty,
            validation_score=validation_score,
            trust_score=trust_score,
            response_time=response_time
        )
        
        # Speichern
        self.qna_history.append(qna_item)
        
        return {
            "success": True,
            "question": question,
            "answer": answer,
            "validation": {
                "score": validation_score,
                "grade": self._score_to_grade(validation_score),
                "trust_score": trust_score,
                "response_time": response_time
            },
            "metadata": {
                "category": category,
                "difficulty": difficulty,
                "timestamp": qna_item.timestamp
            }
        }
    
    async def _generate_answer(self, question: str, context: Dict[str, Any] = None) -> str:
        """Generiert Antwort (simuliert Master Sommelier Response)"""
        category = self._categorize_question(question)
        
        # Kategorie-spezifische Antwort-Generierung
        if category == "technical":
            return self._generate_technical_answer(question)
        elif category == "banking":
            return self._generate_banking_answer(question)
        elif category == "security":
            return self._generate_security_answer(question)
        elif category == "swarm":
            return self._generate_swarm_answer(question)
        else:
            return self._generate_general_answer(question)
    
    def _generate_technical_answer(self, question: str) -> str:
        """Generiert technische Antwort"""
        return f"""
For technical implementation, I recommend:

1. **Architecture**: Use a modular approach with clear separation of concerns
2. **Technology Stack**: Python with FastAPI for backend, React for frontend
3. **Database**: PostgreSQL with proper indexing and connection pooling
4. **Security**: Implement JWT authentication, input validation, and rate limiting
5. **Performance**: Add caching layer with Redis and optimize database queries

The key is to build incrementally with proper testing at each stage. Would you like me to elaborate on any specific aspect?
        """.strip()
    
    def _generate_banking_answer(self, question: str) -> str:
        """Generiert Banking-spezifische Antwort"""
        return f"""
For banking applications, security and compliance are paramount:

1. **Security First**: Implement end-to-end encryption, secure key management
2. **Compliance**: Ensure GDPR, PCI-DSS, and local banking regulations compliance
3. **Transaction Security**: Use multi-factor authentication and transaction signing
4. **Audit Trail**: Log all financial transactions with immutable records
5. **Risk Management**: Implement fraud detection and anomaly monitoring

The financial sector requires zero-trust architecture and comprehensive audit trails. Need specific guidance on compliance requirements?
        """.strip()
    
    def _generate_security_answer(self, question: str) -> str:
        """Generiert Security-spezifische Antwort"""
        return f"""
Security implementation requires a defense-in-depth approach:

1. **Authentication**: Multi-factor auth with JWT tokens and refresh mechanisms
2. **Authorization**: Role-based access control (RBAC) with principle of least privilege
3. **Input Validation**: Comprehensive validation for all user inputs and API parameters
4. **Data Protection**: Encryption at rest and in transit, secure key management
5. **Monitoring**: Real-time security monitoring and automated threat detection

Security is not a feature but a continuous process. Would you like specific implementation guidance?
        """.strip()
    
    def _generate_swarm_answer(self, question: str) -> str:
        """Generiert Swarm-spezifische Antwort"""
        return f"""
For swarm coordination and multi-agent systems:

1. **Agent Architecture**: Design agents with clear responsibilities and communication protocols
2. **Coordination Pattern**: Use central orchestrator with distributed execution
3. **Communication**: Implement message queues with proper error handling and retries
4. **Resource Management**: Dynamic load balancing and resource allocation
5. **Error Recovery**: Self-healing mechanisms and graceful degradation

The key is balancing autonomy with coordination. Need help with specific swarm patterns?
        """.strip()
    
    def _generate_general_answer(self, question: str) -> str:
        """Generiert allgemeine Antwort"""
        return f"""
Based on your question, here's my strategic recommendation:

1. **Analysis First**: Understand the requirements and constraints thoroughly
2. **Iterative Approach**: Start with MVP and enhance based on feedback
3. **Best Practices**: Follow industry standards and proven patterns
4. **Monitoring**: Implement comprehensive logging and metrics from day one
5. **Continuous Improvement**: Regular reviews and optimization cycles

Success comes from balancing immediate needs with long-term vision. What specific aspect would you like to explore further?
        """.strip()
    
    def _categorize_question(self, question: str) -> str:
        """Kategorisiert Frage automatisch"""
        question_lower = question.lower()
        
        if any(kw in question_lower for kw in ["implement", "code", "api", "database", "programming"]):
            return "technical"
        elif any(kw in question_lower for kw in ["bank", "finance", "payment", "transaction", "money"]):
            return "banking"
        elif any(kw in question_lower for kw in ["security", "vulnerability", "attack", "threat", "auth"]):
            return "security"
        elif any(kw in question_lower for kw in ["swarm", "agent", "coordination", "orchestration"]):
            return "swarm"
        else:
            return "general"
    
    def _estimate_difficulty(self, question: str) -> str:
        """Schätzt Schwierigkeit der Frage"""
        question_length = len(question.split())
        complexity_keywords = ["architecture", "scalability", "optimization", "integration", "compliance"]
        
        has_complex_keywords = any(kw in question.lower() for kw in complexity_keywords)
        
        if question_length > 15 or has_complex_keywords:
            return "hard"
        elif question_length > 8:
            return "medium"
        else:
            return "easy"
    
    def _score_to_grade(self, score: float) -> str:
        """Konvertiert Score zu Grade"""
        if score >= 90:
            return "A+ (Excellent)"
        elif score >= 80:
            return "A (Very Good)"
        elif score >= 70:
            return "B (Good)"
        elif score >= 60:
            return "C (Sufficient)"
        else:
            return "D (Needs Improvement)"
    
    def get_qna_metrics(self) -> Dict[str, Any]:
        """Gibt QnA Metriken zurück"""
        if not self.qna_history:
            return {"message": "No QnA data available"}
        
        recent_items = self.qna_history[-50:]  # Letzte 50 Einträge
        
        return {
            "total_sessions": len(self.qna_history),
            "avg_validation_score": sum(item.validation_score for item in recent_items) / len(recent_items),
            "avg_trust_score": sum(item.trust_score for item in recent_items) / len(recent_items),
            "avg_response_time": sum(item.response_time for item in recent_items) / len(recent_items),
            "category_distribution": {
                category: sum(1 for item in recent_items if item.category == category)
                for category in self.categories
            },
            "difficulty_distribution": {
                difficulty: sum(1 for item in recent_items if item.difficulty == difficulty)
                for difficulty in self.difficulties
            },
            "user_satisfaction": sum(item.user_feedback for item in recent_items if item.user_feedback) / max(sum(1 for item in recent_items if item.user_feedback), 1)
        }

# Global Instance
qna_simulator = MulticaQnASimulator()

if __name__ == "__main__":
    async def test_qna_simulator():
        print("🎯 Testing Multica QnA Simulator")
        print("=" * 50)
        
        # Test verschiedene Fragen
        test_questions = [
            "How do I implement secure payment processing?",
            "What's the best swarm strategy for data analysis?",
            "How to prevent SQL injection attacks?",
            "Can you explain database optimization?"
        ]
        
        for question in test_questions:
            print(f"\n📝 Question: {question}")
            
            result = await qna_simulator.process_qna_session(question)
            
            print(f"✅ Validation Score: {result['validation']['score']:.1f}% ({result['validation']['grade']})")
            print(f"🎯 Trust Score: {result['validation']['trust_score']:.1f}%")
            print(f"⏱️ Response Time: {result['validation']['response_time']:.3f}s")
            print(f"📂 Category: {result['metadata']['category']}")
            print(f"🎚️ Difficulty: {result['metadata']['difficulty']}")
        
        # Metriken anzeigen
        metrics = qna_simulator.get_qna_metrics()
        print(f"\n📊 QnA Metrics:")
        print(f"   Total Sessions: {metrics['total_sessions']}")
        print(f"   Avg Validation: {metrics['avg_validation_score']:.1f}%")
        print(f"   Avg Trust: {metrics['avg_trust_score']:.1f}%")
        
        print("\n🎉 QnA Simulator Test completed!")
    
    asyncio.run(test_qna_simulator())
