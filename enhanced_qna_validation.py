"""
🧠 Enhanced QnA Validation mit Weaviate Knowledge Base
Intelligente Validierung durch Vektor-Suche und Knowledge Matching
"""

import asyncio
import json
import logging
import sys
from datetime import datetime
from pathlib import Path
from typing import Dict, Any, List, Optional, Tuple
from dataclasses import dataclass

PROJECT_ROOT = Path(__file__).parent
sys.path.insert(0, str(PROJECT_ROOT))

from multica_qna_simulator import QnAValidationEngine, QnAItem
from weaviate_integration import weaviate_kb, KnowledgeDocument

logger = logging.getLogger(__name__)

@dataclass
class ValidationResult:
    """Erweitertes Validation Result mit Knowledge Matching"""
    validation_score: float
    confidence_level: str
    knowledge_matches: List[Dict[str, Any]]
    accuracy_boost: float
    completeness_boost: float
    relevance_boost: float
    trust_score: float
    recommendations: List[str]
    timestamp: str = ""

class EnhancedQnAValidation:
    """Enhanced QnA Validation mit Weaviate Knowledge Integration"""
    
    def __init__(self):
        self.base_validator = QnAValidationEngine()
        self.knowledge_base = weaviate_kb
        self.validation_history: List[ValidationResult] = []
        
        # Enhanced Validation Weights
        self.enhanced_weights = {
            "knowledge_accuracy": 0.35,  # Knowledge Base Accuracy
            "semantic_relevance": 0.25,  # Semantic Similarity
            "base_validation": 0.25,    # Original Validation Score
            "trust_history": 0.15       # Historical Trust
        }
        
        logger.info("🧠 Enhanced QnA Validation initialized")
    
    async def validate_with_knowledge(self, question: str, answer: str, context: Dict[str, Any] = None) -> ValidationResult:
        """Validiert Antwort mit Knowledge Base Integration"""
        start_time = datetime.now()
        
        # 1. Base Validation (Original)
        base_score = self.base_validator.validate_answer(question, answer, context)
        
        # 2. Knowledge Search
        category = self._categorize_content(question + " " + answer)
        knowledge_matches = await self.knowledge_base.search_knowledge(
            question, category=category, limit=5
        )
        
        # 3. Enhanced Calculations
        accuracy_boost = self._calculate_accuracy_boost(answer, knowledge_matches)
        completeness_boost = self._calculate_completeness_boost(answer, knowledge_matches)
        relevance_boost = self._calculate_relevance_boost(question, answer, knowledge_matches)
        
        # 4. Enhanced Score Calculation
        knowledge_score = self._calculate_knowledge_score(knowledge_matches)
        semantic_score = self._calculate_semantic_score(question, answer, knowledge_matches)
        trust_score = self._calculate_enhanced_trust_score(base_score, knowledge_matches)
        
        # 5. Final Enhanced Score
        enhanced_score = (
            knowledge_score * self.enhanced_weights["knowledge_accuracy"] +
            semantic_score * self.enhanced_weights["semantic_relevance"] +
            base_score * self.enhanced_weights["base_validation"] +
            trust_score * self.enhanced_weights["trust_history"]
        )
        
        # 6. Generate Recommendations
        recommendations = self._generate_recommendations(
            question, answer, knowledge_matches, enhanced_score
        )
        
        result = ValidationResult(
            validation_score=min(enhanced_score, 100.0),
            confidence_level=self._score_to_confidence_level(enhanced_score),
            knowledge_matches=knowledge_matches,
            accuracy_boost=accuracy_boost,
            completeness_boost=completeness_boost,
            relevance_boost=relevance_boost,
            trust_score=trust_score,
            recommendations=recommendations,
            timestamp=datetime.now().isoformat()
        )
        
        # Speichern für Learning
        self.validation_history.append(result)
        
        logger.info(f"🧠 Enhanced Validation: {enhanced_score:.1f}% (Base: {base_score:.1f}%)")
        return result
    
    def _categorize_content(self, content: str) -> str:
        """Kategorisiert Inhalt für Knowledge Search"""
        content_lower = content.lower()
        
        if any(kw in content_lower for kw in ["bank", "finance", "payment", "transaction"]):
            return "banking"
        elif any(kw in content_lower for kw in ["security", "vulnerability", "auth", "encryption"]):
            return "security"
        elif any(kw in content_lower for kw in ["swarm", "agent", "coordination", "orchestration"]):
            return "swarm"
        elif any(kw in content_lower for kw in ["python", "api", "database", "code"]):
            return "technical"
        else:
            return "general"
    
    def _calculate_accuracy_boost(self, answer: str, knowledge_matches: List[Dict]) -> float:
        """Berechnet Accuracy Boost durch Knowledge Matching"""
        if not knowledge_matches:
            return 0.0
        
        # Highest confidence knowledge match
        best_match = max(knowledge_matches, key=lambda x: x.get("confidence", 0.0))
        base_confidence = best_match.get("confidence", 0.0)
        
        # Content similarity boost
        similarity = best_match.get("similarity", 0.0)
        
        # Combined accuracy boost
        accuracy_boost = (base_confidence * 0.6 + similarity * 0.4) * 100
        
        return min(accuracy_boost, 30.0)  # Max 30% boost
    
    def _calculate_completeness_boost(self, answer: str, knowledge_matches: List[Dict]) -> float:
        """Berechnet Completeness Boost"""
        if not knowledge_matches:
            return 0.0
        
        # Check if answer covers multiple knowledge aspects
        covered_aspects = 0
        for match in knowledge_matches[:3]:  # Top 3 matches
            match_content = match.get("content", "").lower()
            answer_lower = answer.lower()
            
            # Simple keyword overlap
            overlap = len(set(match_content.split()) & set(answer_lower.split()))
            if overlap > 3:  # Significant overlap
                covered_aspects += 1
        
        completeness_boost = (covered_aspects / min(len(knowledge_matches), 3)) * 25
        return min(completeness_boost, 25.0)
    
    def _calculate_relevance_boost(self, question: str, answer: str, knowledge_matches: List[Dict]) -> float:
        """Berechnet Relevance Boost"""
        if not knowledge_matches:
            return 0.0
        
        # Question-answer-knowledge alignment
        question_keywords = set(question.lower().split())
        answer_keywords = set(answer.lower().split())
        
        relevance_score = 0.0
        for match in knowledge_matches:
            match_keywords = set(match.get("content", "").lower().split())
            
            # Question-knowledge alignment
            question_alignment = len(question_keywords & match_keywords) / max(len(question_keywords), 1)
            
            # Answer-knowledge alignment  
            answer_alignment = len(answer_keywords & match_keywords) / max(len(answer_keywords), 1)
            
            # Combined alignment
            combined_alignment = (question_alignment + answer_alignment) / 2
            relevance_score = max(relevance_score, combined_alignment)
        
        return min(relevance_score * 100, 20.0)
    
    def _calculate_knowledge_score(self, knowledge_matches: List[Dict]) -> float:
        """Berechnet Knowledge Base Score"""
        if not knowledge_matches:
            return 50.0  # Default wenn kein Knowledge gefunden
        
        # Weighted score based on confidence and similarity
        total_score = 0.0
        total_weight = 0.0
        
        for match in knowledge_matches:
            confidence = match.get("confidence", 0.0)
            similarity = match.get("similarity", 0.0)
            
            # Weight by confidence and similarity
            weight = confidence * similarity
            score = confidence * 100  # Confidence to percentage
            
            total_score += score * weight
            total_weight += weight
        
        if total_weight == 0:
            return 50.0
        
        return min(total_score / total_weight, 100.0)
    
    def _calculate_semantic_score(self, question: str, answer: str, knowledge_matches: List[Dict]) -> float:
        """Berechnet Semantic Similarity Score"""
        if not knowledge_matches:
            return 60.0  # Default semantic score
        
        # Average similarity from knowledge matches
        similarities = [match.get("similarity", 0.0) for match in knowledge_matches]
        avg_similarity = sum(similarities) / len(similarities)
        
        # Boost for high-quality matches
        quality_boost = 0.0
        for match in knowledge_matches:
            if match.get("confidence", 0.0) > 0.9:
                quality_boost += 10.0
        
        semantic_score = (avg_similarity * 80) + quality_boost
        return min(semantic_score, 100.0)
    
    def _calculate_enhanced_trust_score(self, base_score: float, knowledge_matches: List[Dict]) -> float:
        """Berechnet enhanced Trust Score"""
        # Base trust from validation score
        base_trust = base_score / 100.0
        
        # Knowledge trust boost
        knowledge_trust = 0.0
        if knowledge_matches:
            avg_confidence = sum(m.get("confidence", 0.0) for m in knowledge_matches) / len(knowledge_matches)
            knowledge_trust = avg_confidence * 0.3
        
        # Historical trust
        historical_trust = self._calculate_historical_trust()
        
        # Combined trust score
        enhanced_trust = (base_trust * 0.5 + knowledge_trust * 0.3 + historical_trust * 0.2) * 100
        
        return min(enhanced_trust, 100.0)
    
    def _calculate_historical_trust(self) -> float:
        """Berechnet historischen Trust"""
        if not self.validation_history:
            return 0.7  # Default trust
        
        recent_validations = self.validation_history[-10:]  # Letzte 10
        avg_score = sum(v.validation_score for v in recent_validations) / len(recent_validations)
        return avg_score / 100.0
    
    def _generate_recommendations(self, question: str, answer: str, knowledge_matches: List[Dict], score: float) -> List[str]:
        """Generiert Verbesserungsempfehlungen"""
        recommendations = []
        
        if score < 60:
            recommendations.append("Antwort benötigt显著 Verbesserung - prüfe Knowledge Base für Referenzmaterial")
        elif score < 75:
            recommendations.append("Gute Grundlage, aber kann durch Knowledge Base Ergänzungen verbessert werden")
        elif score < 90:
            recommendations.append("Solide Antwort - erwäge zusätzliche Details aus Knowledge Base")
        else:
            recommendations.append("Exzellente Antwort - hochwertig und knowledge-basiert")
        
        # Category-spezifische Empfehlungen
        if knowledge_matches:
            best_match = knowledge_matches[0]
            category = best_match.get("category", "")
            
            if category == "banking":
                recommendations.append("Berücksichtige Banking Compliance und PCI-DSS Anforderungen")
            elif category == "security":
                recommendations.append("Verweise auf Security Best Practices und Zero-Trust Prinzipien")
            elif category == "swarm":
                recommendations.append("Beziehe Swarm Coordination Patterns ein")
            elif category == "technical":
                recommendations.append("Ergänze technische Implementierungsdetails")
        
        return recommendations[:3]  # Max 3 Empfehlungen
    
    def _score_to_confidence_level(self, score: float) -> str:
        """Konvertiert Score zu Confidence Level"""
        if score >= 90:
            return "HIGH"
        elif score >= 75:
            return "MEDIUM-HIGH"
        elif score >= 60:
            return "MEDIUM"
        elif score >= 40:
            return "LOW-MEDIUM"
        else:
            return "LOW"
    
    def get_validation_metrics(self) -> Dict[str, Any]:
        """Gibt Validation Metriken zurück"""
        if not self.validation_history:
            return {"message": "No validation history available"}
        
        recent_validations = self.validation_history[-20:]
        
        return {
            "total_validations": len(self.validation_history),
            "avg_enhanced_score": sum(v.validation_score for v in recent_validations) / len(recent_validations),
            "avg_knowledge_matches": sum(len(v.knowledge_matches) for v in recent_validations) / len(recent_validations),
            "confidence_distribution": {
                level: sum(1 for v in recent_validations if v.confidence_level == level)
                for level in ["HIGH", "MEDIUM-HIGH", "MEDIUM", "LOW-MEDIUM", "LOW"]
            },
            "boost_metrics": {
                "avg_accuracy_boost": sum(v.accuracy_boost for v in recent_validations) / len(recent_validations),
                "avg_completeness_boost": sum(v.completeness_boost for v in recent_validations) / len(recent_validations),
                "avg_relevance_boost": sum(v.relevance_boost for v in recent_validations) / len(recent_validations)
            }
        }

# Global Instance
enhanced_validator = EnhancedQnAValidation()

async def test_enhanced_validation():
    """Test Enhanced QnA Validation"""
    print("🧠 Testing Enhanced QnA Validation with Weaviate")
    print("=" * 60)
    
    # Testfälle
    test_cases = [
        {
            "question": "How to implement secure payment processing in banking applications?",
            "answer": "Payment processing requires PCI-DSS compliance, end-to-end encryption, multi-factor authentication, transaction signing, and comprehensive audit trails. Always use secure APIs and implement proper input validation.",
            "context": {"domain": "banking", "priority": "high"}
        },
        {
            "question": "What are the best practices for swarm coordination?",
            "answer": "Swarm coordination needs clear agent responsibilities, message queues with error handling, dynamic load balancing, and self-healing mechanisms. Use central orchestrator with distributed execution.",
            "context": {"domain": "swarm", "priority": "medium"}
        },
        {
            "question": "How to prevent SQL injection attacks?",
            "answer": "Use parameterized queries, input validation, stored procedures, principle of least privilege, and comprehensive logging. Never trust user input directly.",
            "context": {"domain": "security", "priority": "high"}
        }
    ]
    
    for i, test_case in enumerate(test_cases, 1):
        print(f"\n📝 Test Case {i}: {test_case['question'][:50]}...")
        
        result = await enhanced_validator.validate_with_knowledge(
            test_case["question"],
            test_case["answer"], 
            test_case["context"]
        )
        
        print(f"✅ Enhanced Score: {result.validation_score:.1f}% ({result.confidence_level})")
        print(f"🧠 Knowledge Matches: {len(result.knowledge_matches)}")
        print(f"📈 Accuracy Boost: +{result.accuracy_boost:.1f}%")
        print(f"📊 Completeness Boost: +{result.completeness_boost:.1f}%")
        print(f"🎯 Relevance Boost: +{result.relevance_boost:.1f}%")
        print(f"🔒 Trust Score: {result.trust_score:.1f}%")
        
        if result.recommendations:
            print(f"💡 Recommendations: {', '.join(result.recommendations)}")
    
    # Metriken
    metrics = enhanced_validator.get_validation_metrics()
    print(f"\n📊 Enhanced Validation Metrics:")
    print(f"   Total Validations: {metrics['total_validations']}")
    print(f"   Average Enhanced Score: {metrics['avg_enhanced_score']:.1f}%")
    print(f"   Average Knowledge Matches: {metrics['avg_knowledge_matches']:.1f}")
    
    print("\n🎉 Enhanced QnA Validation Test completed!")

if __name__ == "__main__":
    # Initialize Weaviate first
    from weaviate_integration import initialize_weaviate_integration
    
    async def main():
        print("🚀 Initializing Enhanced QnA Validation System...")
        
        # Weaviate initialisieren
        if await initialize_weaviate_integration():
            print("✅ Weaviate connected successfully")
            
            # Enhanced Validation testen
            await test_enhanced_validation()
        else:
            print("❌ Failed to connect to Weaviate")
    
    asyncio.run(main())
