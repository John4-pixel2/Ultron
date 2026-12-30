"""
Truth Validator Agent - Die Stimme der Wahrheit

Dieser Agent ist die unabhängige Vertrauensinstanz im System.
Er validiert AI-generierte Claims, überprüft Outputs auf Wahrheit,
und gibt ehrliche Feedback über Systemzustände und Verbesserungsbedarf.
"""

import json
import re
import sys
from dataclasses import dataclass
from datetime import datetime
from enum import Enum
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

PROJECT_ROOT = Path(__file__).parent.parent.parent.resolve()
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))


class ValidationLevel(Enum):
    """Validierungs-Level für Claims"""

    VERIFIED = "verified"  # Überprüft und bestätigt
    PLAUSIBLE = "plausible"  # Plausibel aber nicht verifiziert
    QUESTIONABLE = "questionable"  # Fragwürdig, benötigt Überprüfung
    FALSE = "false"  # Falsch oder irreführend
    UNVERIFIABLE = "unverifiable"  # Kann nicht überprüft werden


class ConfidenceLevel(Enum):
    """Confidence-Level für Validierungen"""

    HIGH = "high"  # Hohe Sicherheit (>90%)
    MEDIUM = "medium"  # Mittlere Sicherheit (70-90%)
    LOW = "low"  # Niedrige Sicherheit (50-70%)
    VERY_LOW = "very_low"  # Sehr niedrig (<50%)


@dataclass
class ValidationResult:
    """Ergebnis einer Validierung"""

    claim: str
    validation_level: ValidationLevel
    confidence: ConfidenceLevel
    evidence: List[str]
    issues: List[str]
    recommendations: List[str]
    timestamp: str


class TruthValidatorAgent:
    """
    Die Stimme der Wahrheit - Unabhängige Validierungsinstanz
    """

    def __init__(self):
        self.validation_history: List[ValidationResult] = []
        self.system_metrics = {}
        self.validation_rules = self._load_validation_rules()

    def _load_validation_rules(self) -> Dict[str, Any]:
        """Lade Validierungs-Regeln"""
        return {
            "technical_claims": {
                "code_quality": {
                    "patterns": [
                        (r"AQUAL-Score:\s*(\d+\.?\d*)/10", "score_validation"),
                        (r"(\d+)\s*lines of code", "loc_validation"),
                        (r"(\d+)\s*tests?", "test_validation"),
                    ]
                },
                "performance": {
                    "patterns": [
                        (
                            r"(\d+\.?\d*)\s*%?\s*(confidence|accuracy)",
                            "metric_validation",
                        ),
                        (r"(\d+\.?\d*)\s*ms", "performance_validation"),
                    ]
                },
            },
            "business_claims": {
                "banking": {
                    "required_elements": ["security", "authentication", "compliance"],
                    "red_flags": ["guaranteed", "100%", "always", "never"],
                }
            },
        }

    def validate_ai_output(
        self, ai_output: Dict[str, Any], context: Dict[str, Any] = None
    ) -> ValidationResult:
        """
        Validiere einen AI-Output auf Wahrheit und Plausibilität
        """
        claims = self._extract_claims(ai_output)
        validated_claims = []

        for claim in claims:
            validation = self._validate_single_claim(claim, context)
            validated_claims.append(validation)

        # Aggregate validation results
        overall_validation = self._aggregate_validations(validated_claims)

        return overall_validation

    def _extract_claims(self, ai_output: Dict[str, Any]) -> List[str]:
        """Extrahiere Claims aus AI-Output"""
        claims = []

        # Extrahiere aus verschiedenen Output-Formaten
        if "recommendations" in ai_output:
            for rec in ai_output["recommendations"]:
                if isinstance(rec, dict) and "action" in rec:
                    claims.append(rec["action"])
                elif isinstance(rec, str):
                    claims.append(rec)

        if "analysis" in ai_output:
            claims.append(str(ai_output["analysis"]))

        if "summary" in ai_output:
            claims.append(str(ai_output["summary"]))

        return claims

    def _validate_single_claim(
        self, claim: str, context: Dict[str, Any] = None
    ) -> ValidationResult:
        """Validiere einen einzelnen Claim"""
        issues = []
        evidence = []
        recommendations = []

        # 1. Technische Validierung
        tech_validation = self._validate_technical_claim(claim)
        issues.extend(tech_validation["issues"])
        evidence.extend(tech_validation["evidence"])

        # 2. Business-Logik Validierung
        business_validation = self._validate_business_claim(claim, context)
        issues.extend(business_validation["issues"])
        evidence.extend(business_validation["evidence"])

        # 3. Plausibilitäts-Check
        plausibility_validation = self._validate_plausibility(claim)
        issues.extend(plausibility_validation["issues"])
        evidence.extend(plausibility_validation["evidence"])

        # 4. Bestimme Validation Level
        validation_level = self._determine_validation_level(issues, evidence)
        confidence = self._calculate_confidence(evidence, issues)

        # 5. Generiere Recommendations
        recommendations = self._generate_recommendations(
            claim, issues, validation_level
        )

        return ValidationResult(
            claim=claim,
            validation_level=validation_level,
            confidence=confidence,
            evidence=evidence,
            issues=issues,
            recommendations=recommendations,
            timestamp=datetime.now().isoformat(),
        )

    def _validate_technical_claim(self, claim: str) -> Dict[str, List[str]]:
        """Validiere technische Claims"""
        issues = []
        evidence = []

        # Prüfe auf übertriebene Zahlen
        if re.search(r"(100%|always|never|guaranteed)", claim, re.IGNORECASE):
            issues.append(
                "Übertriebene Aussage - technische Systeme haben selten 100% Garantien"
            )

        # Prüfe auf technische Realisierbarkeit
        if "implementiere" in claim.lower():
            if not any(
                tech in claim.lower()
                for tech in ["jwt", "redis", "docker", "api", "database"]
            ):
                issues.append("Technische Implementierung ohne spezifische Technologie")

        # Prüfe auf Security-Basics
        if "security" in claim.lower():
            if not any(
                sec in claim.lower()
                for sec in ["jwt", "oauth", "encryption", "authentication"]
            ):
                issues.append("Security-Claim ohne grundlegende Security-Maßnahmen")

        return {"issues": issues, "evidence": evidence}

    def _validate_business_claim(
        self, claim: str, context: Dict[str, Any]
    ) -> Dict[str, List[str]]:
        """Validiere Business-Claims"""
        issues = []
        evidence = []

        # Banking-spezifische Validierung
        if "banking" in claim.lower():
            required_elements = self.validation_rules["business_claims"]["banking"][
                "required_elements"
            ]
            for element in required_elements:
                if element not in claim.lower():
                    issues.append(
                        f"Banking-Claim fehlt essentielles Element: {element}"
                    )

        # Prüfe auf unrealistische Zeitangaben
        time_match = re.search(r"(\d+)\s*(minutes?|hours?|days?)", claim.lower())
        if time_match:
            time_value = int(time_match.group(1))
            time_unit = time_match.group(2)

            if time_unit.startswith("minute") and time_value < 5:
                issues.append(
                    "Unrealistisch kurze Implementierungszeit für komplexe Aufgaben"
                )
            elif time_unit.startswith("hour") and time_value < 1:
                issues.append("Unrealistisch kurze Implementierungszeit")

        return {"issues": issues, "evidence": evidence}

    def _validate_plausibility(self, claim: str) -> Dict[str, List[str]]:
        """Validiere allgemeine Plausibilität"""
        issues = []
        evidence = []

        # Prüfe auf Vage-Aussagen
        vague_words = ["besser", "verbessern", "optimieren", "verbesserte"]
        if any(word in claim.lower() for word in vague_words):
            if not any(
                metric in claim.lower()
                for metric in ["%", "ms", "score", "performance"]
            ):
                issues.append("Vage Verbesserungs-Aussage ohne Metrik")

        # Prüfe auf fehlende Kontext
        if len(claim.split()) < 5:
            issues.append("Zu kurze Aussage - fehlt Kontext")

        return {"issues": issues, "evidence": evidence}

    def _determine_validation_level(
        self, issues: List[str], evidence: List[str]
    ) -> ValidationLevel:
        """Bestimme das Validierungs-Level"""
        if len(issues) == 0 and len(evidence) > 0:
            return ValidationLevel.VERIFIED
        elif len(issues) == 0:
            return ValidationLevel.PLAUSIBLE
        elif len(issues) <= 2:
            return ValidationLevel.QUESTIONABLE
        elif len(issues) > 2:
            return ValidationLevel.FALSE
        else:
            return ValidationLevel.UNVERIFIABLE

    def _calculate_confidence(
        self, evidence: List[str], issues: List[str]
    ) -> ConfidenceLevel:
        """Berechne das Confidence-Level"""
        total_points = len(evidence) + len(issues)
        if total_points == 0:
            return ConfidenceLevel.VERY_LOW

        evidence_ratio = len(evidence) / total_points

        if evidence_ratio > 0.9:
            return ConfidenceLevel.HIGH
        elif evidence_ratio > 0.7:
            return ConfidenceLevel.MEDIUM
        elif evidence_ratio > 0.5:
            return ConfidenceLevel.LOW
        else:
            return ConfidenceLevel.VERY_LOW

    def _generate_recommendations(
        self, claim: str, issues: List[str], validation_level: ValidationLevel
    ) -> List[str]:
        """Generiere Verbesserungsempfehlungen"""
        recommendations = []

        if validation_level == ValidationLevel.FALSE:
            recommendations.append("Claim sollte überarbeitet oder entfernt werden")
        elif validation_level == ValidationLevel.QUESTIONABLE:
            recommendations.append(
                "Claim benötigt zusätzliche Evidenz oder Präzisierung"
            )
        elif validation_level == ValidationLevel.PLAUSIBLE:
            recommendations.append(
                "Claim sollte mit konkreten Metriken untermauert werden"
            )

        # Spezifische Empfehlungen basierend auf Issues
        for issue in issues:
            if "übertrieben" in issue.lower():
                recommendations.append(
                    "Vermeide übertriebene Aussagen - sei realistisch"
                )
            elif "vage" in issue.lower():
                recommendations.append("Füge konkrete Metriken oder Zeitrahmen hinzu")
            elif "fehlt" in issue.lower():
                recommendations.append("Ergänze fehlende technische Details")

        return recommendations

    def _aggregate_validations(
        self, validations: List[ValidationResult]
    ) -> ValidationResult:
        """Aggregiere multiple Validierungen zu einem Gesamtergebnis"""
        if not validations:
            return ValidationResult(
                claim="No claims to validate",
                validation_level=ValidationLevel.UNVERIFIABLE,
                confidence=ConfidenceLevel.VERY_LOW,
                evidence=[],
                issues=[],
                recommendations=["Keine Claims zum Validieren gefunden"],
                timestamp=datetime.now().isoformat(),
            )

        # Zähle Validation Levels
        level_counts = {}
        for validation in validations:
            level_counts[validation.validation_level] = (
                level_counts.get(validation.validation_level, 0) + 1
            )

        # Bestimme overall level
        if level_counts.get(ValidationLevel.FALSE, 0) > 0:
            overall_level = ValidationLevel.FALSE
        elif level_counts.get(ValidationLevel.QUESTIONABLE, 0) > len(validations) / 2:
            overall_level = ValidationLevel.QUESTIONABLE
        elif level_counts.get(ValidationLevel.VERIFIED, 0) > len(validations) / 2:
            overall_level = ValidationLevel.VERIFIED
        else:
            overall_level = ValidationLevel.PLAUSIBLE

        # Sammle alle Issues und Evidence
        all_issues = []
        all_evidence = []
        all_recommendations = []

        for validation in validations:
            all_issues.extend(validation.issues)
            all_evidence.extend(validation.evidence)
            all_recommendations.extend(validation.recommendations)

        # Berechne overall confidence
        avg_confidence = self._calculate_average_confidence(validations)

        return ValidationResult(
            claim=f"Aggregated validation of {len(validations)} claims",
            validation_level=overall_level,
            confidence=avg_confidence,
            evidence=all_evidence,
            issues=all_issues,
            recommendations=all_recommendations,
            timestamp=datetime.now().isoformat(),
        )

    def _calculate_average_confidence(
        self, validations: List[ValidationResult]
    ) -> ConfidenceLevel:
        """Berechne durchschnittliche Confidence"""
        confidence_scores = {
            ConfidenceLevel.HIGH: 0.95,
            ConfidenceLevel.MEDIUM: 0.80,
            ConfidenceLevel.LOW: 0.60,
            ConfidenceLevel.VERY_LOW: 0.30,
        }

        if not validations:
            return ConfidenceLevel.VERY_LOW

        avg_score = sum(confidence_scores[v.confidence] for v in validations) / len(
            validations
        )

        if avg_score > 0.9:
            return ConfidenceLevel.HIGH
        elif avg_score > 0.7:
            return ConfidenceLevel.MEDIUM
        elif avg_score > 0.5:
            return ConfidenceLevel.LOW
        else:
            return ConfidenceLevel.VERY_LOW

    def generate_trust_report(self, ai_outputs: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Generiere einen umfassenden Trust-Report für multiple AI-Outputs
        """
        validations = []

        for i, output in enumerate(ai_outputs):
            validation = self.validate_ai_output(output, {"output_index": i})
            validations.append(validation)

        # Generiere Summary
        summary = self._generate_validation_summary(validations)

        # Generiere Role-spezifische Insights
        role_insights = self._generate_role_insights(validations)

        return {
            "summary": summary,
            "validations": validations,
            "role_insights": role_insights,
            "trust_score": self._calculate_trust_score(validations),
            "recommendations": self._generate_system_recommendations(validations),
            "timestamp": datetime.now().isoformat(),
        }

    def _generate_validation_summary(
        self, validations: List[ValidationResult]
    ) -> Dict[str, Any]:
        """Generiere Summary der Validierungen"""
        level_counts = {}
        confidence_counts = {}

        for validation in validations:
            level_counts[validation.validation_level] = (
                level_counts.get(validation.validation_level, 0) + 1
            )
            confidence_counts[validation.confidence] = (
                confidence_counts.get(validation.confidence, 0) + 1
            )

        return {
            "total_validations": len(validations),
            "validation_levels": level_counts,
            "confidence_levels": confidence_counts,
            "issues_found": sum(len(v.issues) for v in validations),
            "recommendations_generated": sum(
                len(v.recommendations) for v in validations
            ),
        }

    def _generate_role_insights(
        self, validations: List[ValidationResult]
    ) -> Dict[str, List[str]]:
        """Generiere Role-spezifische Insights"""
        insights = {"developer": [], "manager": [], "architect": [], "security": []}

        for validation in validations:
            if validation.validation_level in [
                ValidationLevel.FALSE,
                ValidationLevel.QUESTIONABLE,
            ]:
                insights["developer"].extend(
                    [f"❌ Problem: {validation.claim}", *validation.issues]
                )

            if validation.confidence in [ConfidenceLevel.LOW, ConfidenceLevel.VERY_LOW]:
                insights["manager"].extend(
                    [
                        f"⚠️ Low Confidence: {validation.claim}",
                        *validation.recommendations,
                    ]
                )

            if "architecture" in validation.claim.lower():
                insights["architect"].extend(
                    [
                        f"🏗️ Architecture Claim: {validation.claim}",
                        *validation.recommendations,
                    ]
                )

            if "security" in validation.claim.lower():
                insights["security"].extend(
                    [f"🔒 Security Claim: {validation.claim}", *validation.issues]
                )

        return insights

    def _calculate_trust_score(self, validations: List[ValidationResult]) -> float:
        """Berechne overall Trust-Score"""
        if not validations:
            return 0.0

        level_scores = {
            ValidationLevel.VERIFIED: 1.0,
            ValidationLevel.PLAUSIBLE: 0.8,
            ValidationLevel.QUESTIONABLE: 0.5,
            ValidationLevel.FALSE: 0.2,
            ValidationLevel.UNVERIFIABLE: 0.3,
        }

        confidence_multipliers = {
            ConfidenceLevel.HIGH: 1.0,
            ConfidenceLevel.MEDIUM: 0.9,
            ConfidenceLevel.LOW: 0.7,
            ConfidenceLevel.VERY_LOW: 0.5,
        }

        total_score = 0.0
        for validation in validations:
            level_score = level_scores[validation.validation_level]
            confidence_multiplier = confidence_multipliers[validation.confidence]
            total_score += level_score * confidence_multiplier

        return total_score / len(validations)

    def _generate_system_recommendations(
        self, validations: List[ValidationResult]
    ) -> List[str]:
        """Generiere System-weite Empfehlungen"""
        recommendations = []

        # Analysiere häufige Issues
        all_issues = []
        for validation in validations:
            all_issues.extend(validation.issues)

        # Häufigste Issue-Typen identifizieren
        issue_patterns = {}
        for issue in all_issues:
            if "übertrieben" in issue.lower():
                issue_patterns["overclaims"] = issue_patterns.get("overclaims", 0) + 1
            elif "vage" in issue.lower():
                issue_patterns["vague"] = issue_patterns.get("vague", 0) + 1
            elif "fehlt" in issue.lower():
                issue_patterns["missing"] = issue_patterns.get("missing", 0) + 1

        # Generiere Empfehlungen basierend auf Patterns
        if issue_patterns.get("overclaims", 0) > 2:
            recommendations.append(
                "🎯 SYSTEM: Implementiere Claim-Validation vor AI-Output"
            )

        if issue_patterns.get("vague", 0) > 2:
            recommendations.append(
                "🎯 SYSTEM: Füge Metrik-Anforderungen zu AI-Prompts hinzu"
            )

        if issue_patterns.get("missing", 0) > 2:
            recommendations.append(
                "🎯 SYSTEM: Implementiere technische Detail-Validierung"
            )

        # Overall Trust-Score basierte Empfehlungen
        trust_score = self._calculate_trust_score(validations)
        if trust_score < 0.5:
            recommendations.append(
                "🚨 CRITICAL: System-Trust-Score ist niedrig - Überprüfung erforderlich"
            )
        elif trust_score < 0.7:
            recommendations.append(
                "⚠️ WARNING: System-Trust-Score könnte verbessert werden"
            )

        return recommendations


# AQUAL-Healthcheck: Stellt sicher dass der Truth Validator Agent funktioniert
if __name__ == "__main__":
    print("--- 🔍 TruthValidatorAgent Standalone Health Check ---")

    try:
        validator = TruthValidatorAgent()

        # Test mit Beispiel-Output
        test_output = {
            "recommendations": [
                "Implementiere 100% sichere Banking-App",
                "Füge JWT-Authentifizierung hinzu",
                "Verbessere Performance um 500%",
            ],
            "analysis": "Das System ist perfekt und funktioniert immer",
        }

        validation = validator.validate_ai_output(test_output)

        print(f"✅ TruthValidatorAgent erfolgreich initialisiert")
        print(f"📊 Validation Level: {validation.validation_level.value}")
        print(f"🎯 Confidence: {validation.confidence.value}")
        print(f"⚠️ Issues gefunden: {len(validation.issues)}")
        print(f"💡 Recommendations: {len(validation.recommendations)}")

        if validation.issues:
            print("🔍 Gefundene Issues:")
            for issue in validation.issues[:3]:  # Zeige nur erste 3
                print(f"   • {issue}")

        print("🎉 TruthValidatorAgent Health Check BESTANDEN!")

    except Exception as e:
        print(f"❌ Health Check FEHLGESCHLAGEN: {e}")
        sys.exit(1)
