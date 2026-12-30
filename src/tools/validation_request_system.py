#!/usr/bin/env python3
"""
🍷 Validation Request System
Integriertes Validation-System für Master Sommelier Fragen und Antworten
"""

import asyncio
import logging
from typing import Dict, Any, List, Optional, Callable
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
import json
import re

# Removed sys.path modification from here. It should be handled by the main entry point (ask_cli.py).
# from pathlib import Path
# PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
# import sys
# sys.path.insert(0, str(PROJECT_ROOT))

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class ValidationLevel(Enum):
    """Validierungs-Level"""
    STRICT = "strict"      # Trust Score > 0.9
    STANDARD = "standard"  # Trust Score > 0.8
    RELAXED = "relaxed"    # Trust Score > 0.7
    MINIMAL = "minimal"   # Trust Score > 0.6


class ValidationType(Enum):
    """Validierungs-Typen"""
    SYNTAX = "syntax"           # Syntax-Check
    SEMANTIC = "semantic"       # Semantische Validierung
    CONTEXT = "context"         # Kontext-Validierung
    SECURITY = "security"       # Security-Check
    PERFORMANCE = "performance" # Performance-Check
    COMPLETENESS = "completeness" # Vollständigkeits-Check


@dataclass
class ValidationRule:
    """Einzelne Validierungs-Regel"""
    name: str
    validation_type: ValidationType
    check_function: Callable[[str], bool]
    error_message: str
    weight: float = 1.0
    enabled: bool = True


@dataclass
class ValidationResult:
    """Ergebnis einer Validierung"""
    is_valid: bool
    trust_score: float
    confidence: float
    validation_level: ValidationLevel
    passed_rules: List[str] = field(default_factory=list)
    failed_rules: List[str] = field(default_factory=list)
    warnings: List[str] = field(default_factory=list)
    recommendations: List[str] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)
    timestamp: datetime = field(default_factory=datetime.now)


class ValidationRequestSystem:
    """
    Integriertes Validation-Request System
    Validiert Fragen vor der Ausführung und Antworten nach der Ausführung
    """

    def __init__(self, default_level: ValidationLevel = ValidationLevel.STANDARD):
        self.default_level = default_level
        self.validation_rules: List[ValidationRule] = []
        self.validation_history: List[Dict] = []
        self.custom_validators: Dict[str, Callable] = {}

        # Standard-Regeln laden
        self._load_standard_rules()

        logger.info(f"🍷 Validation Request System initialized with level: {default_level.value}")

    def _ensure_string(self, text: Any) -> str:
        """
        Stellt sicher, dass der Input ein string ist.
        Wenn es ein dict ist, wird es zu JSON konvertiert.
        Wenn es None ist, wird ein leerer string zurückgegeben.
        """
        if isinstance(text, str):
            return text
        elif isinstance(text, dict):
            return json.dumps(text)
        elif text is None:
            return ""
        else:
            return str(text)
    
    def _load_standard_rules(self):
        """Lädt Standard-Validierungs-Regeln"""
        
        # Syntax-Regeln
        self.validation_rules.extend([
            ValidationRule(
                name="min_length_check",
                validation_type=ValidationType.SYNTAX,
                check_function=lambda text: len(text) >= 10,
                error_message="Text zu kurz (mindestens 10 Zeichen)",
                weight=0.8
            ),
            ValidationRule(
                name="max_length_check",
                validation_type=ValidationType.SYNTAX,
                check_function=lambda text: len(text) <= 10000,
                error_message="Text zu lang (maximal 10000 Zeichen)",
                weight=0.5
            ),
            ValidationRule(
                name="no_empty_lines",
                validation_type=ValidationType.SYNTAX,
                check_function=lambda text: not re.match(r'^\s*$', text),
                error_message="Text besteht nur aus Leerzeichen",
                weight=0.9
            )
        ])
        
        # Semantische Regeln
        self.validation_rules.extend([
            ValidationRule(
                name="has_meaningful_content",
                validation_type=ValidationType.SEMANTIC,
                check_function=lambda text: len(re.findall(r'\b\w{4,}\b', text)) >= 3,
                error_message="Text enthält zu wenige sinnvolle Wörter",
                weight=0.9
            ),
            ValidationRule(
                name="no_repetition",
                validation_type=ValidationType.SEMANTIC,
                check_function=lambda text: self._check_no_excessive_repetition(text),
                error_message="Text enthält übermäßige Wiederholungen",
                weight=0.7
            )
        ])
        
        # Kontext-Regeln
        self.validation_rules.extend([
            ValidationRule(
                name="has_context",
                validation_type=ValidationType.CONTEXT,
                check_function=lambda text: isinstance(text, str) and any(word in text.lower() for word in ["kontext", "context", "hintergrund", "ziel", "bezüglich", "betreffend", "situation", "szenario"]),
                error_message="Kein expliziter Kontext vorhanden",
                weight=0.6
            ),
            ValidationRule(
                name="has_objective",
                validation_type=ValidationType.CONTEXT,
                check_function=lambda text: isinstance(text, str) and any(word in text.lower() for word in ["ziel", "objective", "aufgabe", "task", "zweck", "ergebnis", "erwarte", "bitte", "soll"]),
                error_message="Kein klares Ziel definiert",
                weight=0.8
            )
        ])
        
        # Security-Regeln
        self.validation_rules.extend([
            ValidationRule(
                name="no_code_injection",
                validation_type=ValidationType.SECURITY,
                check_function=lambda text: not self._check_code_injection(text),
                error_message="Potentieller Code-Injection verdacht",
                weight=1.0
            ),
            ValidationRule(
                name="no_sensitive_data",
                validation_type=ValidationType.SECURITY,
                check_function=lambda text: not self._check_sensitive_data(text),
                error_message="Potentiell sensible Daten enthalten",
                weight=1.0
            )
        ])
        
        # Performance-Regeln
        self.validation_rules.extend([
            ValidationRule(
                name="reasonable_complexity",
                validation_type=ValidationType.PERFORMANCE,
                check_function=lambda text: len(text.split()) <= 500, # Reduced from 5000
                error_message="Text zu komplex für effiziente Verarbeitung (max 500 Wörter)",
                weight=0.6
            )
        ])
        
        # Vollständigkeits-Regeln
        self.validation_rules.extend([
            ValidationRule(
                name="has_structure",
                validation_type=ValidationType.COMPLETENESS,
                check_function=lambda text: bool(re.search(r'[.!?\n]', text)) or len(text.split()) > 5, # Check for punctuation or if it's a longer phrase
                error_message="Text lacks basic structure or is too short for a complete thought",
                weight=0.4 # Slightly reduced weight
            )
        ])
    
    def _check_no_excessive_repetition(self, text: str) -> bool:
        """Prüft auf übermäßige Wiederholungen"""
        text = self._ensure_string(text)
        words = text.lower().split()
        if len(words) < 10:
            return True
        
        # Prüfe ob das gleiche Wort mehr als 30% der Zeit vorkommt
        word_counts = {}
        for word in words:
            word_counts[word] = word_counts.get(word, 0) + 1
        
        max_count = max(word_counts.values())
        return (max_count / len(words)) < 0.3
    
    def _check_code_injection(self, text: str) -> bool:
        """Prüft auf potentielle Code-Injection"""
        dangerous_patterns = [
            r'<script.*?>',
            r'javascript:',
            r'on\w+\s*=',
            r'eval\s*\(',
            r'exec\s*\(',
            r'system\s*\('
        ]
        
        for pattern in dangerous_patterns:
            if re.search(pattern, text, re.IGNORECASE):
                return True
        
        return False
    
    def _check_sensitive_data(self, text: str) -> bool:
        """Prüft auf potentiell sensible Daten"""
        sensitive_patterns = [
            r'\b\d{4}[-\s]?\d{4}[-\s]?\d{4}[-\s]?\d{4}\b',  # Credit card
            r'\b\d{3}[-\s]?\d{2}[-\s]?\d{4}\b',  # SSN-like
            r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b',  # Email
            r'\b\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}\b'  # IP address
        ]
        
        for pattern in sensitive_patterns: # Corrected from dangerous_patterns
            if re.search(pattern, text):
                return True
        
        return False
    
    def add_custom_validator(self, name: str, validator: Callable[[str], bool], 
                            error_message: str, validation_type: ValidationType = ValidationType.SEMANTIC,
                            weight: float = 1.0):
        """
        Fügt einen custom Validator hinzu
        
        Args:
            name: Name des Validators
            validator: Validator-Funktion
            error_message: Fehlermeldung
            validation_type: Typ der Validierung
            weight: Gewicht des Validators
        """
        rule = ValidationRule(
            name=name,
            validation_type=validation_type,
            check_function=validator,
            error_message=error_message,
            weight=weight
        )
        self.validation_rules.append(rule)
        self.custom_validators[name] = validator
        logger.info(f"✅ Custom validator '{name}' added")
    
    def validate_request(self, text: str, level: Optional[ValidationLevel] = None,
                        enabled_types: Optional[List[ValidationType]] = None) -> ValidationResult:
        """
        Validiert eine Anfrage (Frage oder Antwort)

        Args:
            text: Der zu validierende Text
            level: Validierungs-Level (optional)
            enabled_types: Aktivierte Validierungs-Typen (optional)

        Returns:
            ValidationResult
        """
        # Ensure text is a string
        text = self._ensure_string(text)

        if level is None:
            level = self.default_level
        
        # Filtere Regeln nach Typ und Level
        active_rules = []
        for rule in self.validation_rules:
            if not rule.enabled:
                continue
            
            if enabled_types and rule.validation_type not in enabled_types:
                continue
            
            # Level-spezifische Filterung
            if level == ValidationLevel.MINIMAL:
                if rule.weight > 0.8:  # Nur wichtige Regeln
                    continue
            elif level == ValidationLevel.STRICT:
                if rule.weight < 0.7:  # Nur strikte Regeln
                    continue
            
            active_rules.append(rule)
        
        # Führe Validierungen durch
        passed_rules = []
        failed_rules = []
        warnings = []
        recommendations = []
        
        total_weight = 0.0
        passed_weight = 0.0
        
        for rule in active_rules:
            total_weight += rule.weight
            
            try:
                if rule.check_function(text):
                    passed_rules.append(rule.name)
                    passed_weight += rule.weight
                else:
                    failed_rules.append(rule.name)
                    warnings.append(f"{rule.validation_type.value}: {rule.error_message}")
                    
                    # Generiere Empfehlung
                    if rule.validation_type == ValidationType.SYNTAX:
                        recommendations.append("Prüfe Syntax und Formatierung")
                    elif rule.validation_type == ValidationType.SEMANTIC:
                        recommendations.append("Verbessere inhaltliche Qualität und Klarheit")
                    elif rule.validation_type == ValidationType.CONTEXT:
                        recommendations.append("Füge mehr Kontext und Ziele hinzu")
                    elif rule.validation_type == ValidationType.SECURITY:
                        recommendations.append("Entferne potentiell gefährliche Inhalte")
                    elif rule.validation_type == ValidationType.PERFORMANCE:
                        recommendations.append("Optimiere Text für bessere Performance")
                    elif rule.validation_type == ValidationType.COMPLETENESS:
                        recommendations.append("Ergänze fehlende Informationen")
                        
            except Exception as e:
                logger.warning(f"⚠️ Validation rule '{rule.name}' failed: {e}")
                warnings.append(f"Validation error in rule '{rule.name}': {str(e)}")
        
        # Berechne Trust Score
        trust_score = passed_weight / total_weight if total_weight > 0 else 0.0
        
        # Berechne Confidence basierend auf Anzahl der Regeln
        confidence = min(1.0, len(passed_rules) / max(1, len(active_rules)))
        
        # Bestimme ob validiert basierend auf Level
        level_thresholds = {
            ValidationLevel.STRICT: 0.9,
            ValidationLevel.STANDARD: 0.8,
            ValidationLevel.RELAXED: 0.7,
            ValidationLevel.MINIMAL: 0.6
        }
        
        threshold = level_thresholds[level]
        is_valid = trust_score >= threshold
        
        result = ValidationResult(
            is_valid=is_valid,
            trust_score=trust_score,
            confidence=confidence,
            validation_level=level,
            passed_rules=passed_rules,
            failed_rules=failed_rules,
            warnings=warnings,
            recommendations=recommendations,
            metadata={
                "total_rules": len(active_rules),
                "enabled_types": [t.value for t in (enabled_types or [])],
                "threshold": threshold
            }
        )
        
        # In History speichern
        self.validation_history.append({
            "timestamp": result.timestamp.isoformat(),
            "text_length": len(text),
            "is_valid": is_valid,
            "trust_score": trust_score,
            "validation_level": level.value,
            "passed_rules": len(passed_rules),
            "failed_rules": len(failed_rules)
        })
        
        logger.info(f"✅ Validation completed: trust_score={trust_score:.2f}, valid={is_valid}")
        
        return result
    
    def validate_question(self, question: str, level: Optional[ValidationLevel] = None) -> ValidationResult:
        """
        Validiert eine Frage (spezifische Validierung für Fragen)
        
        Args:
            question: Die zu validierende Frage
            level: Validierungs-Level (optional)
            
        Returns:
            ValidationResult
        """
        # Frage-spezifische Validierung
        question_types = [
            ValidationType.SYNTAX,
            ValidationType.SEMANTIC,
            ValidationType.CONTEXT,
            ValidationType.COMPLETENESS
        ]
        
        result = self.validate_request(question, level, question_types)
        
        # Zusätzliche Frage-spezifische Checks
        if not any(char in question for char in ['?', '!']):
            result.warnings.append("Frage enthält kein Fragezeichen")
            result.recommendations.append("Füge Fragezeichen für klarere Frage-Struktur hinzu")
        
        return result
    
    def validate_answer(self, answer: str, question: Optional[str] = None,
                       level: Optional[ValidationLevel] = None) -> ValidationResult:
        """
        Validiert eine Antwort (spezifische Validierung für Antworten)

        Args:
            answer: Die zu validierende Antwort
            question: Optionale ursprüngliche Frage für Kontext
            level: Validierungs-Level (optional)

        Returns:
            ValidationResult
        """
        # Ensure inputs are strings
        answer = self._ensure_string(answer)
        if question:
            question = self._ensure_string(question)

        # Antwort-spezifische Validierung
        answer_types = [
            ValidationType.SYNTAX,
            ValidationType.SEMANTIC,
            ValidationType.SECURITY,
            ValidationType.PERFORMANCE
        ]

        result = self.validate_request(answer, level, answer_types)

        # Zusätzliche Antwort-spezifische Checks
        if question and len(answer) < len(question) * 0.5:
            result.warnings.append("Antwort scheint zu kurz im Vergleich zur Frage")
            result.recommendations.append("Gib detailliertere Antworten")

        if question and not any(word in answer.lower() for word in question.lower().split()[:5]):
            result.warnings.append("Antwort geht nicht auf die Frage ein")
            result.recommendations.append("Beziehe dich explizit auf die Frage")

        return result
    
    def get_validation_statistics(self) -> Dict[str, Any]:
        """
        Gibt Validierungs-Statistiken zurück
        
        Returns:
            Statistiken-Dictionary
        """
        if not self.validation_history:
            return {"message": "No validation history available"}
        
        total_validations = len(self.validation_history)
        successful_validations = sum(1 for v in self.validation_history if v["is_valid"])
        
        avg_trust_score = sum(v["trust_score"] for v in self.validation_history) / total_validations
        
        level_distribution = {}
        for v in self.validation_history:
            level = v["validation_level"]
            level_distribution[level] = level_distribution.get(level, 0) + 1
        
        return {
            "total_validations": total_validations,
            "successful_validations": successful_validations,
            "success_rate": successful_validations / total_validations,
            "avg_trust_score": avg_trust_score,
            "level_distribution": level_distribution,
            "total_rules": len(self.validation_rules),
            "custom_validators": len(self.custom_validators)
        }
    
    def reset_history(self):
        """Setzt die Validierungs-Historie zurück"""
        self.validation_history = []
        logger.info("🔄 Validation history reset")


# Convenience Functions
def validate_text(text: str, level: ValidationLevel = ValidationLevel.STANDARD) -> ValidationResult:
    """
    Convenience-Funktion für schnelle Text-Validierung
    
    Args:
        text: Der zu validierende Text
        level: Validierungs-Level
        
    Returns:
        ValidationResult
    """
    system = ValidationRequestSystem(level)
    return system.validate_request(text)


def validate_question_quick(question: str) -> ValidationResult:
    """
    Convenience-Funktion für schnelle Fragen-Validierung
    
    Args:
        question: Die zu validierende Frage
        
    Returns:
        ValidationResult
    """
    system = ValidationRequestSystem()
    return system.validate_question(question)


# Example Usage
if __name__ == "__main__":
    # Beispiel Validierung
    system = ValidationRequestSystem(ValidationLevel.STANDARD)
    
    # Frage validieren
    question = "Analysiere die Swarm-Orchestrator Implementierung und schlage Verbesserungen für natürliche Sprache vor"
    question_result = system.validate_question(question)
    
    print("=" * 80)
    print("🍷 Frage-Validierung:")
    print(f"   Valid: {question_result.is_valid}")
    print(f"   Trust Score: {question_result.trust_score:.2f}")
    print(f"   Confidence: {question_result.confidence:.2f}")
    print(f"   Passed Rules: {len(question_result.passed_rules)}")
    print(f"   Failed Rules: {len(question_result.failed_rules)}")
    if question_result.warnings:
        print(f"   Warnings: {', '.join(question_result.warnings[:3])}")
    if question_result.recommendations:
        print(f"   Recommendations: {', '.join(question_result.recommendations[:3])}")
    
    # Antwort validieren
    answer = """
    Die Analyse zeigt, dass der Swarm-Orchestrator bereits über RAG-Integration verfügt,
    aber die natürliche Sprachverarbeitung könnte durch verbesserte Template-Systeme
    und erweiterte Agenten-Koordination optimiert werden.
    """
    answer_result = system.validate_answer(answer, question)
    
    print("\n" + "=" * 80)
    print("🍷 Antwort-Validierung:")
    print(f"   Valid: {answer_result.is_valid}")
    print(f"   Trust Score: {answer_result.trust_score:.2f}")
    print(f"   Confidence: {answer_result.confidence:.2f}")
    
    # Statistiken
    stats = system.get_validation_statistics()
    print("\n" + "=" * 80)
    print("📊 Validierungs-Statistiken:")
    print(json.dumps(stats, indent=2))