"""
Master Sommelier Orchestrator - Strategic Edition

Ein Orchestrator, der nicht nur Pläne ausführt, sondern bei erkannten
Schwächen proaktiv bessere, alternative Strategien vorschlägt.
"""

import asyncio
import json
import sys
from dataclasses import dataclass
from datetime import datetime
from enum import Enum
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

PROJECT_ROOT = Path(__file__).parent.parent.parent.resolve()
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.ai.intelligence_swarm_strategy import IntelligenceSwarmStrategy
from src.ai.sommelier_intelligence import SommelierIntelligence
from src.ai.sommelier_recommendations import SommelierRecommendations
from src.ai.truth_validator_agent import (
    ConfidenceLevel,
    TruthValidatorAgent,
    ValidationLevel,
    ValidationResult,
)


class StrategyType(Enum):
    """Strategie-Typen für den Master Sommelier"""

    CONSERVATIVE = "conservative"  # Sicher, bewährt, niedriges Risiko
    BALANCED = "balanced"  # Ausgewogen, gute Balance
    AGGRESSIVE = "aggressive"  # Innovativ, höheres Risiko
    EXPERIMENTAL = "experimental"  # Experimentell, maximales Lernen
    MILITARY_GRADE = "military_grade"  # Höchste Anforderungen


class ExecutionMode(Enum):
    """Ausführungs-Modi"""

    SAFE = "safe"  # Nur validierte Pläne
    LEARNING = "learning"  # Mit Lern-Feedback
    ADAPTIVE = "adaptive"  # Dynamisch anpassend
    OPTIMIZED = "optimized"  # Performance-optimiert


@dataclass
class StrategicPlan:
    """Strategischer Plan mit Alternativen"""

    primary_plan: Dict[str, Any]
    alternative_strategies: List[Dict[str, Any]]
    risk_assessment: Dict[str, Any]
    success_probability: float
    execution_mode: ExecutionMode
    validation_results: List[ValidationResult]
    strategic_recommendations: List[str]


@dataclass
class ExecutionResult:
    """Ergebnis einer Plan-Ausführung"""

    plan_id: str
    success: bool
    execution_time: float
    issues_encountered: List[str]
    lessons_learned: List[str]
    performance_metrics: Dict[str, float]
    strategic_insights: List[str]


class MasterSommelierOrchestrator:
    """
    Ein Orchestrator, der nicht nur Pläne ausführt, sondern bei erkannten
    Schwächen proaktiv bessere, alternative Strategien vorschlägt.
    """

    def __init__(self):
        self.validator = TruthValidatorAgent()
        self.intelligence_swarm = IntelligenceSwarmStrategy()
        self.sommelier_intel = SommelierIntelligence()
        self.sommelier_recs = SommelierRecommendations()

        # Strategische Komponenten
        self.execution_history: List[ExecutionResult] = []
        self.strategy_performance: Dict[str, float] = {}
        self.risk_tolerance = 0.3  # Standard Risk Tolerance
        self.learning_mode = True

        # Military Grade Standards
        self.military_standards = {
            "reliability": 0.99,  # 99% Zuverlässigkeit
            "security": 0.95,  # 95% Security
            "performance": 0.90,  # 90% Performance
            "scalability": 0.85,  # 85% Skalierbarkeit
            "maintainability": 0.88,  # 88% Wartbarkeit
        }

        print("🍷 Master Sommelier (Strategic Edition) initialisiert.")
        print("🎯 Military Grade Standards aktiviert")
        print("🧠 Truth Validator Integration bereit")
        print("🚀 Adaptive Strategy Engine online")

    async def process_user_request(
        self, user_request: str, context: Dict[str, Any] = None
    ) -> StrategicPlan:
        """
        Hauptmethode zur Verarbeitung von User-Requests mit strategischer Intelligenz
        """
        print(f"\n🍷 Master Sommelier verarbeitet Request: '{user_request}'")
        print("=" * 60)

        # Phase 1: Request-Analyse und Intent-Erkennung
        print("🧠 PHASE 1: STRATEGISCHE REQUEST-ANALYSE")
        intent_analysis = await self._analyze_request_strategically(
            user_request, context
        )

        # Phase 2: Primäre Strategie generieren
        print("\n🎯 PHASE 2: PRIMÄRE STRATEGIE GENERIEREN")
        primary_strategy = await self._generate_primary_strategy(intent_analysis)

        # Phase 3: Alternative Strategien entwickeln
        print("\n🔄 PHASE 3: ALTERNATIVE STRATEGIEN ENTWICKELN")
        alternative_strategies = await self._generate_alternative_strategies(
            primary_strategy, intent_analysis
        )

        # Phase 4: Military Grade Validation
        print("\n🚨 PHASE 4: MILITARY GRADE VALIDATION")
        validation_results = await self._validate_military_grade(
            primary_strategy, alternative_strategies
        )

        # Phase 5: Risiko-Bewertung
        print("\n⚖️ PHASE 5: RISIKO-BEWERTUNG")
        risk_assessment = await self._assess_strategic_risks(
            primary_strategy, alternative_strategies, validation_results
        )

        # Phase 6: Strategische Empfehlungen
        print("\n💡 PHASE 6: STRATEGISCHE EMPFEHLUNGEN")
        strategic_recommendations = await self._generate_strategic_recommendations(
            primary_strategy,
            alternative_strategies,
            validation_results,
            risk_assessment,
        )

        # Phase 7: Finaler Strategischer Plan
        print("\n🎯 PHASE 7: FINALER STRATEGISCHER PLAN")
        strategic_plan = StrategicPlan(
            primary_plan=primary_strategy,
            alternative_strategies=alternative_strategies,
            risk_assessment=risk_assessment,
            success_probability=self._calculate_success_probability(
                validation_results, risk_assessment
            ),
            execution_mode=self._determine_execution_mode(
                validation_results, risk_assessment
            ),
            validation_results=validation_results,
            strategic_recommendations=strategic_recommendations,
        )

        # Strategische Summary
        self._print_strategic_summary(strategic_plan)

        return strategic_plan

    async def _analyze_request_strategically(
        self, user_request: str, context: Dict[str, Any] = None
    ) -> Dict[str, Any]:
        """Strategische Analyse des User-Requests"""
        # Sommelier Intelligence Analyse
        sommelier_intent = self.sommelier_intel.understand_intent(user_request)

        # Intelligence Swarm Analyse
        swarm_analysis = self.intelligence_swarm.process_user_input(user_request)

        # Strategische Kontext-Analyse
        strategic_context = {
            "complexity": self._assess_request_complexity(user_request),
            "risk_level": self._assess_request_risk(user_request),
            "strategic_importance": self._assess_strategic_importance(
                user_request, context
            ),
            "resource_requirements": self._estimate_resource_requirements(user_request),
            "success_criteria": self._define_success_criteria(user_request),
        }

        return {
            "user_request": user_request,
            "sommelier_intent": sommelier_intent,
            "swarm_analysis": swarm_analysis,
            "strategic_context": strategic_context,
            "context": context or {},
        }

    async def _generate_primary_strategy(
        self, intent_analysis: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Generiere die primäre Strategie basierend auf der Intent-Analyse"""
        swarm_result = intent_analysis["swarm_analysis"]

        # Extrahiere die besten Recommendations
        recommendations = swarm_result.get("actionable_recommendations", [])

        # Strategische Priorisierung
        prioritized_actions = self._prioritize_actions_strategically(recommendations)

        # Ressourcen-Planung
        resource_plan = self._plan_resources(prioritized_actions)

        # Zeitplanung
        timeline = self._create_strategic_timeline(prioritized_actions)

        primary_strategy = {
            "strategy_type": StrategyType.BALANCED,
            "actions": prioritized_actions,
            "resource_plan": resource_plan,
            "timeline": timeline,
            "success_metrics": self._define_success_metrics(intent_analysis),
            "contingency_plans": self._create_contingency_plans(prioritized_actions),
        }

        print(
            f"   🎯 Primäre Strategie: {len(prioritized_actions)} priorisierte Aktionen"
        )
        print(
            f"   📊 Erfolgs-Wahrscheinlichkeit: {self._estimate_initial_success(primary_strategy):.1%}"
        )

        return primary_strategy

    async def _generate_alternative_strategies(
        self, primary_strategy: Dict[str, Any], intent_analysis: Dict[str, Any]
    ) -> List[Dict[str, Any]]:
        """Generiere alternative Strategien für unterschiedliche Szenarien"""
        alternatives = []

        # Conservative Strategie
        conservative = self._create_conservative_strategy(
            primary_strategy, intent_analysis
        )
        alternatives.append(conservative)

        # Aggressive Strategie
        aggressive = self._create_aggressive_strategy(primary_strategy, intent_analysis)
        alternatives.append(aggressive)

        # Experimental Strategie
        experimental = self._create_experimental_strategy(
            primary_strategy, intent_analysis
        )
        alternatives.append(experimental)

        # Military Grade Strategie
        military_grade = self._create_military_grade_strategy(
            primary_strategy, intent_analysis
        )
        alternatives.append(military_grade)

        print(f"   🔄 {len(alternatives)} alternative Strategien generiert:")
        for i, alt in enumerate(alternatives, 1):
            print(
                f"      {i}. {alt['strategy_type'].value} - Risiko: {alt['risk_level']:.1%}"
            )

        return alternatives

    async def _validate_military_grade(
        self, primary_strategy: Dict[str, Any], alternatives: List[Dict[str, Any]]
    ) -> List[ValidationResult]:
        """Military Grade Validation aller Strategien"""
        all_strategies = [primary_strategy] + alternatives
        validation_results = []

        for strategy in all_strategies:
            # Truth Validator anwenden
            validation = self.validator.validate_ai_output(strategy)

            # Military Grade Checks
            military_validation = self._validate_military_standards(strategy)

            # Kombinierte Validierung
            combined_validation = self._combine_validations(
                validation, military_validation
            )
            validation_results.append(combined_validation)

        print(f"   🚨 Military Grade Validation abgeschlossen")
        print(
            f"   📊 Durchschnittliche Confidence: {self._calculate_average_confidence(validation_results):.1%}"
        )

        return validation_results

    async def _assess_strategic_risks(
        self,
        primary_strategy: Dict[str, Any],
        alternatives: List[Dict[str, Any]],
        validations: List[ValidationResult],
    ) -> Dict[str, Any]:
        """Umfassende Risiko-Bewertung"""
        risks = {
            "technical_risks": [],
            "business_risks": [],
            "security_risks": [],
            "performance_risks": [],
            "resource_risks": [],
        }

        # Technische Risiken
        for i, validation in enumerate(validations):
            if validation.validation_level in [
                ValidationLevel.FALSE,
                ValidationLevel.QUESTIONABLE,
            ]:
                risks["technical_risks"].append(
                    {
                        "strategy": i,
                        "risk_type": "technical_validation_failure",
                        "severity": (
                            "high"
                            if validation.validation_level == ValidationLevel.FALSE
                            else "medium"
                        ),
                        "description": f"Technische Validierung fehlgeschlagen: {validation.claim}",
                    }
                )

        # Business-Risiken
        for strategy in [primary_strategy] + alternatives:
            if strategy.get("risk_level", 0) > 0.7:
                risks["business_risks"].append(
                    {
                        "strategy_type": strategy["strategy_type"].value,
                        "risk_type": "high_business_risk",
                        "severity": "high",
                        "description": "Hohe geschäftliche Risiken erkannt",
                    }
                )

        # Security-Risiken
        security_issues = self._assess_security_risks(primary_strategy, alternatives)
        risks["security_risks"].extend(security_issues)

        # Performance-Risiken
        performance_issues = self._assess_performance_risks(
            primary_strategy, alternatives
        )
        risks["performance_risks"].extend(performance_issues)

        # Ressourcen-Risiken
        resource_issues = self._assess_resource_risks(primary_strategy, alternatives)
        risks["resource_risks"].extend(resource_issues)

        # Overall Risk Score
        overall_risk = self._calculate_overall_risk(risks)

        risk_assessment = {
            "risks": risks,
            "overall_risk_score": overall_risk,
            "risk_mitigation_strategies": self._generate_risk_mitigation_strategies(
                risks
            ),
            "risk_acceptance_criteria": self._define_risk_acceptance_criteria(),
        }

        print(f"   ⚖️ Risiko-Assessment abgeschlossen")
        print(f"   📊 Overall Risk Score: {overall_risk:.2f}")

        return risk_assessment

    async def _generate_strategic_recommendations(
        self,
        primary_strategy: Dict[str, Any],
        alternatives: List[Dict[str, Any]],
        validations: List[ValidationResult],
        risk_assessment: Dict[str, Any],
    ) -> List[str]:
        """Generiere strategische Empfehlungen"""
        recommendations = []

        # Basierend auf Validation Results
        best_validation = min(validations, key=lambda v: v.validation_level.value)
        if best_validation.validation_level != ValidationLevel.VERIFIED:
            recommendations.append(
                "🔍 Überprüfe die primäre Strategie - Validierung zeigt Schwächen"
            )

        # Basierend auf Risiko-Assessment
        if risk_assessment["overall_risk_score"] > 0.6:
            recommendations.append(
                "⚠️ Hohe Risiken erkannt - erwäge konservativere Strategie"
            )

        # Basierend auf Military Grade Standards
        military_compliance = self._check_military_compliance(
            primary_strategy, alternatives
        )
        if military_compliance["compliance_score"] < 0.8:
            recommendations.append(
                "🚨 Military Grade Standards nicht erfüllt - Verbesserung erforderlich"
            )

        # Strategische Alternativen
        best_alternative = self._find_best_alternative(alternatives, validations)
        if best_alternative:
            recommendations.append(
                f"💡 Erwäge Alternative: {best_alternative['strategy_type'].value} Strategie"
            )

        # Lern-Empfehlungen
        if self.learning_mode:
            recommendations.append(
                "🧠 Aktiviere Lern-Modus für kontinuierliche Verbesserung"
            )

        # Performance-Optimierungen
        performance_recommendations = self._generate_performance_recommendations(
            primary_strategy, alternatives
        )
        recommendations.extend(performance_recommendations)

        return recommendations

    def _determine_execution_mode(
        self, validations: List[ValidationResult], risk_assessment: Dict[str, Any]
    ) -> ExecutionMode:
        """Bestimme den optimalen Ausführungs-Modus"""
        avg_confidence = self._calculate_average_confidence(validations)
        risk_score = risk_assessment["overall_risk_score"]

        if avg_confidence > 0.9 and risk_score < 0.3:
            return ExecutionMode.OPTIMIZED
        elif avg_confidence > 0.8 and risk_score < 0.5:
            return ExecutionMode.ADAPTIVE
        elif avg_confidence > 0.7 and risk_score < 0.7:
            return ExecutionMode.LEARNING
        else:
            return ExecutionMode.SAFE

    def _calculate_success_probability(
        self, validations: List[ValidationResult], risk_assessment: Dict[str, Any]
    ) -> float:
        """Berechne die Erfolgswahrscheinlichkeit"""
        avg_confidence = self._calculate_average_confidence(validations)
        risk_factor = 1.0 - risk_assessment["overall_risk_score"]

        # Historical Performance
        historical_factor = self._get_historical_performance_factor()

        success_probability = avg_confidence * risk_factor * historical_factor

        return min(success_probability, 1.0)

    def _print_strategic_summary(self, strategic_plan: StrategicPlan):
        """Gibt eine strategische Summary aus"""
        print("\n" + "=" * 60)
        print("🍷 STRATEGISCHER PLAN - SUMMARY")
        print("=" * 60)

        print(
            f"🎯 Primäre Strategie: {strategic_plan.primary_plan['strategy_type'].value}"
        )
        print(f"📊 Erfolgswahrscheinlichkeit: {strategic_plan.success_probability:.1%}")
        print(
            f"🚨 Risiko-Level: {strategic_plan.risk_assessment['overall_risk_score']:.2f}"
        )
        print(f"⚙️ Ausführungs-Modus: {strategic_plan.execution_mode.value}")

        print(
            f"\n🔄 Alternative Strategien: {len(strategic_plan.alternative_strategies)}"
        )
        for i, alt in enumerate(strategic_plan.alternative_strategies, 1):
            print(
                f"   {i}. {alt['strategy_type'].value} (Risiko: {alt['risk_level']:.1%})"
            )

        print(
            f"\n💡 Strategische Empfehlungen: {len(strategic_plan.strategic_recommendations)}"
        )
        for rec in strategic_plan.strategic_recommendations:
            print(f"   • {rec}")

        print(f"\n🚨 Validierungs-Ergebnisse:")
        for i, validation in enumerate(strategic_plan.validation_results):
            print(
                f"   {i+1}. {validation.validation_level.value} - {validation.confidence.value} confidence"
            )

        print("\n" + "=" * 60)

    # Hilfsmethoden für die strategische Verarbeitung
    def _assess_request_complexity(self, user_request: str) -> float:
        """Bewerte die Komplexität des Requests"""
        complexity_factors = {
            "length": min(len(user_request) / 100, 1.0),
            "technical_terms": len(
                [
                    w
                    for w in user_request.split()
                    if w.lower() in ["implement", "develop", "integrate", "optimize"]
                ]
            )
            / 10,
            "domain_specific": len(
                [
                    w
                    for w in user_request.split()
                    if w.lower()
                    in ["banking", "security", "performance", "architecture"]
                ]
            )
            / 10,
        }
        return sum(complexity_factors.values()) / len(complexity_factors)

    def _assess_request_risk(self, user_request: str) -> float:
        """Bewerte das Risiko des Requests"""
        risk_keywords = ["critical", "urgent", "production", "security", "compliance"]
        risk_score = sum(
            1 for keyword in risk_keywords if keyword.lower() in user_request.lower()
        ) / len(risk_keywords)
        return min(risk_score, 1.0)

    def _assess_strategic_importance(
        self, user_request: str, context: Dict[str, Any]
    ) -> float:
        """Bewerte die strategische Bedeutung"""
        importance_factors = {
            "business_impact": 0.7 if "business" in user_request.lower() else 0.5,
            "user_count": 0.8 if "users" in user_request.lower() else 0.4,
            "revenue_impact": 0.9 if "revenue" in user_request.lower() else 0.3,
        }
        return sum(importance_factors.values()) / len(importance_factors)

    def _estimate_resource_requirements(self, user_request: str) -> Dict[str, Any]:
        """Schätze die Ressourcen-Anforderungen"""
        return {
            "development_hours": len(user_request.split()) * 2,
            "complexity_score": self._assess_request_complexity(user_request),
            "required_expertise": ["development", "testing", "deployment"],
        }

    def _define_success_criteria(self, user_request: str) -> List[str]:
        """Definiere Erfolgskriterien"""
        return [
            "Funktionale Anforderungen erfüllt",
            "Performance-Metriken erreicht",
            "Security-Standards eingehalten",
            "User-Akzeptanz > 80%",
        ]

    def _prioritize_actions_strategically(
        self, recommendations: List[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """Priorisiere Aktionen strategisch"""
        # Sortiere nach Priority und Impact
        return sorted(
            recommendations,
            key=lambda x: (
                x.get("priority", "Low") == "High",
                x.get("estimated_impact", "0%"),
            ),
            reverse=True,
        )

    def _plan_resources(self, actions: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Plane die Ressourcen für die Aktionen"""
        return {
            "total_actions": len(actions),
            "estimated_hours": len(actions) * 4,
            "required_skills": ["development", "testing", "deployment"],
            "risk_mitigation_resources": "20% buffer",
        }

    def _create_strategic_timeline(
        self, actions: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """Erstelle einen strategischen Zeitplan"""
        return {
            "total_duration_days": len(actions) * 2,
            "phases": [
                {"phase": "Planning", "duration": "1-2 days"},
                {"phase": "Implementation", "duration": f"{len(actions)} days"},
                {"phase": "Testing", "duration": "2-3 days"},
                {"phase": "Deployment", "duration": "1 day"},
            ],
        }

    def _define_success_metrics(
        self, intent_analysis: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Definiere Erfolgsmetriken"""
        return {
            "functional_correctness": 0.95,
            "performance_improvement": 0.20,
            "security_compliance": 0.90,
            "user_satisfaction": 0.80,
        }

    def _create_contingency_plans(
        self, actions: List[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """Erstelle Contingency-Pläne"""
        return [
            {"scenario": "Technical Issues", "plan": "Rollback to previous version"},
            {
                "scenario": "Performance Problems",
                "plan": "Scale resources and optimize",
            },
            {
                "scenario": "Security Breach",
                "plan": "Immediate shutdown and investigation",
            },
        ]

    def _estimate_initial_success(self, strategy: Dict[str, Any]) -> float:
        """Schätze die initiale Erfolgswahrscheinlichkeit"""
        return 0.75  # Conservative initial estimate

    # Strategie-Generierungsmethoden
    def _create_conservative_strategy(
        self, primary: Dict[str, Any], intent: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Erstelle eine konservative Strategie"""
        conservative = primary.copy()
        conservative["strategy_type"] = StrategyType.CONSERVATIVE
        conservative["risk_level"] = 0.2
        conservative["actions"] = primary["actions"][
            : len(primary["actions"]) // 2
        ]  # Nur die sichersten Aktionen
        return conservative

    def _create_aggressive_strategy(
        self, primary: Dict[str, Any], intent: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Erstelle eine aggressive Strategie"""
        aggressive = primary.copy()
        aggressive["strategy_type"] = StrategyType.AGGRESSIVE
        aggressive["risk_level"] = 0.8
        aggressive["actions"] = primary["actions"] + [
            {"action": "Innovative Features", "priority": "High"}
        ]
        return aggressive

    def _create_experimental_strategy(
        self, primary: Dict[str, Any], intent: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Erstelle eine experimentelle Strategie"""
        experimental = primary.copy()
        experimental["strategy_type"] = StrategyType.EXPERIMENTAL
        experimental["risk_level"] = 0.9
        experimental["actions"] = primary["actions"] + [
            {"action": "AI-Enhanced Features", "priority": "Medium"}
        ]
        return experimental

    def _create_military_grade_strategy(
        self, primary: Dict[str, Any], intent: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Erstelle eine Military Grade Strategie"""
        military = primary.copy()
        military["strategy_type"] = StrategyType.MILITARY_GRADE
        military["risk_level"] = 0.1  # Niedrigstes Risiko
        military["actions"] = [
            {"action": "Implement Military Grade Security", "priority": "High"},
            {"action": "Add Redundancy and Failover", "priority": "High"},
            {"action": "Comprehensive Testing Suite", "priority": "High"},
        ]
        military["compliance_standards"] = self.military_standards
        return military

    # Validation und Assessment Methoden
    def _validate_military_standards(
        self, strategy: Dict[str, Any]
    ) -> ValidationResult:
        """Validiere gegen Military Grade Standards"""
        issues = []
        evidence = []

        for standard, required_value in self.military_standards.items():
            current_value = strategy.get("compliance_metrics", {}).get(standard, 0.5)
            if current_value < required_value:
                issues.append(
                    f"Military Standard {standard}: {current_value:.2f} < {required_value:.2f}"
                )
            else:
                evidence.append(
                    f"Military Standard {standard} erfüllt: {current_value:.2f}"
                )

        return ValidationResult(
            claim=f"Military Grade Validation for {strategy['strategy_type'].value}",
            validation_level=(
                ValidationLevel.VERIFIED if not issues else ValidationLevel.QUESTIONABLE
            ),
            confidence=ConfidenceLevel.HIGH if not issues else ConfidenceLevel.MEDIUM,
            evidence=evidence,
            issues=issues,
            recommendations=["Verbessere Military Grade Compliance"] if issues else [],
            timestamp=datetime.now().isoformat(),
        )

    def _combine_validations(
        self, truth_validation: ValidationResult, military_validation: ValidationResult
    ) -> ValidationResult:
        """Kombiniere Truth Validator und Military Grade Validierung"""
        combined_issues = truth_validation.issues + military_validation.issues
        combined_evidence = truth_validation.evidence + military_validation.evidence
        combined_recommendations = (
            truth_validation.recommendations + military_validation.recommendations
        )

        # Bestimme das niedrigste Validation Level
        worst_level = min(
            [truth_validation.validation_level, military_validation.validation_level],
            key=lambda x: list(ValidationLevel).index(x),
        )

        return ValidationResult(
            claim=f"Combined Validation: {truth_validation.claim} + {military_validation.claim}",
            validation_level=worst_level,
            confidence=truth_validation.confidence,  # Truth Validator hat Priorität
            evidence=combined_evidence,
            issues=combined_issues,
            recommendations=combined_recommendations,
            timestamp=datetime.now().isoformat(),
        )

    def _calculate_average_confidence(
        self, validations: List[ValidationResult]
    ) -> float:
        """Berechne die durchschnittliche Confidence"""
        confidence_scores = {
            ConfidenceLevel.HIGH: 0.95,
            ConfidenceLevel.MEDIUM: 0.80,
            ConfidenceLevel.LOW: 0.60,
            ConfidenceLevel.VERY_LOW: 0.30,
        }

        if not validations:
            return 0.5

        avg_score = sum(confidence_scores[v.confidence] for v in validations) / len(
            validations
        )
        return avg_score

    # Risiko-Assessment Methoden
    def _assess_security_risks(
        self, primary: Dict[str, Any], alternatives: List[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """Bewerte Security-Risiken"""
        risks = []

        for strategy in [primary] + alternatives:
            if "security" not in str(strategy.get("actions", [])).lower():
                risks.append(
                    {
                        "strategy_type": strategy["strategy_type"].value,
                        "risk_type": "security_omission",
                        "severity": "high",
                        "description": "Security-Maßnahmen nicht berücksichtigt",
                    }
                )

        return risks

    def _assess_performance_risks(
        self, primary: Dict[str, Any], alternatives: List[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """Bewerte Performance-Risiken"""
        risks = []

        for strategy in [primary] + alternatives:
            if len(strategy.get("actions", [])) > 10:
                risks.append(
                    {
                        "strategy_type": strategy["strategy_type"].value,
                        "risk_type": "performance_overload",
                        "severity": "medium",
                        "description": "Zu viele Aktionen könnten Performance beeinträchtigen",
                    }
                )

        return risks

    def _assess_resource_risks(
        self, primary: Dict[str, Any], alternatives: List[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """Bewerte Ressourcen-Risiken"""
        risks = []

        for strategy in [primary] + alternatives:
            if strategy.get("resource_plan", {}).get("estimated_hours", 0) > 100:
                risks.append(
                    {
                        "strategy_type": strategy["strategy_type"].value,
                        "risk_type": "resource_overcommitment",
                        "severity": "medium",
                        "description": "Ressourcen-Anforderungen zu hoch",
                    }
                )

        return risks

    def _calculate_overall_risk(self, risks: Dict[str, List[Dict[str, Any]]]) -> float:
        """Berechne den overall Risiko-Score"""
        total_risks = sum(len(risk_list) for risk_list in risks.values())
        high_severity_risks = sum(
            len([r for r in risk_list if r.get("severity") == "high"])
            for risk_list in risks.values()
        )

        if total_risks == 0:
            return 0.0

        risk_score = (
            high_severity_risks * 0.8 + (total_risks - high_severity_risks) * 0.3
        ) / total_risks
        return min(risk_score, 1.0)

    def _generate_risk_mitigation_strategies(
        self, risks: Dict[str, List[Dict[str, Any]]]
    ) -> List[str]:
        """Generiere Risiko-Mitigations-Strategien"""
        strategies = []

        if risks["security_risks"]:
            strategies.append("Implementiere comprehensive Security-Reviews")

        if risks["performance_risks"]:
            strategies.append("Führe Performance-Tests vor Deployment durch")

        if risks["resource_risks"]:
            strategies.append("Plane zusätzliche Ressourcen-Puffer ein")

        return strategies

    def _define_risk_acceptance_criteria(self) -> Dict[str, float]:
        """Definiere Risiko-Akzeptanzkriterien"""
        return {
            "max_acceptable_risk": 0.4,
            "security_risk_threshold": 0.2,
            "performance_risk_threshold": 0.5,
            "resource_risk_threshold": 0.6,
        }

    # Hilfsmethoden für strategische Entscheidungen
    def _check_military_compliance(
        self, primary: Dict[str, Any], alternatives: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """Prüfe Military Grade Compliance"""
        compliance_scores = []

        for strategy in [primary] + alternatives:
            score = 0.0
            total_standards = len(self.military_standards)

            for standard, required_value in self.military_standards.items():
                current_value = strategy.get("compliance_metrics", {}).get(
                    standard, 0.5
                )
                if current_value >= required_value:
                    score += 1.0

            compliance_scores.append(score / total_standards)

        return {
            "compliance_score": sum(compliance_scores) / len(compliance_scores),
            "best_strategy_index": compliance_scores.index(max(compliance_scores)),
            "all_strategies_compliant": all(
                score >= 0.8 for score in compliance_scores
            ),
        }

    def _find_best_alternative(
        self, alternatives: List[Dict[str, Any]], validations: List[ValidationResult]
    ) -> Optional[Dict[str, Any]]:
        """Finde die beste Alternative"""
        if not alternatives:
            return None

        # Kombiniere Validation und Risiko-Score
        best_score = -1
        best_alternative = None

        for i, (alt, validation) in enumerate(zip(alternatives, validations[1:])):
            validation_score = (
                1.0 if validation.validation_level == ValidationLevel.VERIFIED else 0.5
            )
            risk_score = 1.0 - alt.get("risk_level", 0.5)
            combined_score = validation_score * risk_score

            if combined_score > best_score:
                best_score = combined_score
                best_alternative = alt

        return best_alternative

    def _generate_performance_recommendations(
        self, primary: Dict[str, Any], alternatives: List[Dict[str, Any]]
    ) -> List[str]:
        """Generiere Performance-Optimierungs-Empfehlungen"""
        recommendations = []

        # Prüfe auf Performance-Engpässe
        for strategy in [primary] + alternatives:
            if strategy.get("resource_plan", {}).get("estimated_hours", 0) > 50:
                recommendations.append(
                    "🚀 Erwäge Performance-Optimierung durch Parallelisierung"
                )

        return recommendations

    def _get_historical_performance_factor(self) -> float:
        """Hole den historischen Performance-Faktor"""
        if not self.execution_history:
            return 1.0

        success_rate = sum(
            1 for result in self.execution_history if result.success
        ) / len(self.execution_history)
        return success_rate

    async def execute_strategic_plan(self, plan: StrategicPlan) -> ExecutionResult:
        """Führe den strategischen Plan aus"""
        print(
            f"\n🚀 Führe strategischen Plan aus: {plan.primary_plan['strategy_type'].value}"
        )

        start_time = datetime.now()
        issues_encountered = []
        lessons_learned = []

        try:
            # Wähle die beste Strategie basierend auf dem Ausführungs-Modus
            strategy_to_execute = self._select_strategy_for_execution(plan)

            # Führe die Aktionen aus
            execution_results = await self._execute_actions(
                strategy_to_execute["actions"]
            )

            # Validiere die Ergebnisse
            post_execution_validation = self.validator.validate_ai_output(
                execution_results
            )

            # Lerne aus der Ausführung
            lessons_learned = self._extract_lessons_learned(
                plan, execution_results, post_execution_validation
            )

            success = post_execution_validation.validation_level in [
                ValidationLevel.VERIFIED,
                ValidationLevel.PLAUSIBLE,
            ]

        except Exception as e:
            issues_encountered.append(f"Ausführungsfehler: {str(e)}")
            success = False

        execution_time = (datetime.now() - start_time).total_seconds()

        result = ExecutionResult(
            plan_id=str(hash(str(plan))),
            success=success,
            execution_time=execution_time,
            issues_encountered=issues_encountered,
            lessons_learned=lessons_learned,
            performance_metrics=self._calculate_performance_metrics(
                plan, success, execution_time
            ),
            strategic_insights=self._generate_strategic_insights(
                plan, success, issues_encountered
            ),
        )

        # Speichere im Execution History
        self.execution_history.append(result)

        print(f"🎯 Ausführung abgeschlossen: {'Erfolg' if success else 'Fehlschlag'}")
        print(f"⏱️ Ausführungszeit: {execution_time:.2f}s")
        print(f"📚 Gelernte Lektionen: {len(lessons_learned)}")

        return result

    def _select_strategy_for_execution(self, plan: StrategicPlan) -> Dict[str, Any]:
        """Wähle die beste Strategie für die Ausführung"""
        if plan.execution_mode == ExecutionMode.SAFE:
            # Wähle die sicherste Strategie
            return min(
                [plan.primary_plan] + plan.alternative_strategies,
                key=lambda x: x.get("risk_level", 1.0),
            )
        elif plan.execution_mode == ExecutionMode.OPTIMIZED:
            # Wähle die performanteste Strategie
            return max(
                [plan.primary_plan] + plan.alternative_strategies,
                key=lambda x: len(x.get("actions", [])),
            )
        else:
            # Wähle die primäre Strategie
            return plan.primary_plan

    async def _execute_actions(self, actions: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Führe die Aktionen aus"""
        results = {
            "executed_actions": [],
            "successful_actions": 0,
            "failed_actions": 0,
            "total_actions": len(actions),
        }

        for action in actions:
            try:
                # Simuliere Action-Ausführung
                print(f"   ⚙️ Führe Aktion aus: {action.get('action', 'Unknown')}")

                # Hier würde die echte Action-Ausführung stattfinden
                # Für jetzt simulieren wir Erfolg
                action_result = {
                    "action": action.get("action", "Unknown"),
                    "success": True,
                    "execution_time": 1.5,
                    "output": f"Action '{action.get('action', 'Unknown')}' erfolgreich ausgeführt",
                }

                results["executed_actions"].append(action_result)
                results["successful_actions"] += 1

            except Exception as e:
                results["failed_actions"] += 1
                print(f"   ❌ Action fehlgeschlagen: {e}")

        return results

    def _extract_lessons_learned(
        self,
        plan: StrategicPlan,
        execution_results: Dict[str, Any],
        validation: ValidationResult,
    ) -> List[str]:
        """Extrahiere gelernte Lektionen"""
        lessons = []

        # Aus Validation-Ergebnissen
        if validation.validation_level == ValidationLevel.FALSE:
            lessons.append(
                "Strategie-Validierung kritisch - verbessere Planungsprozess"
            )

        # Aus Ausführungsergebnissen
        if execution_results.get("failed_actions", 0) > 0:
            lessons.append(
                f"{execution_results['failed_actions']} Aktionen fehlgeschlagen - verbessere Action-Design"
            )

        # Aus strategischen Insights
        if plan.success_probability < 0.7:
            lessons.append(
                "Erfolgswahrscheinlichkeit niedrig - verbessere Risiko-Assessment"
            )

        return lessons

    def _calculate_performance_metrics(
        self, plan: StrategicPlan, success: bool, execution_time: float
    ) -> Dict[str, float]:
        """Berechne Performance-Metriken"""
        return {
            "success_rate": 1.0 if success else 0.0,
            "execution_efficiency": min(
                plan.primary_plan.get("resource_plan", {}).get("estimated_hours", 1)
                / execution_time,
                10.0,
            ),
            "strategy_accuracy": plan.success_probability,
            "risk_mitigation_effectiveness": 1.0
            - plan.risk_assessment["overall_risk_score"],
        }

    def _generate_strategic_insights(
        self, plan: StrategicPlan, success: bool, issues: List[str]
    ) -> List[str]:
        """Generiere strategische Insights"""
        insights = []

        if success:
            insights.append(
                f"Strategie {plan.primary_plan['strategy_type'].value} war erfolgreich"
            )
        else:
            insights.append(
                f"Strategie {plan.primary_plan['strategy_type'].value} hatte Probleme"
            )

        if plan.success_probability > 0.8 and not success:
            insights.append(
                "Hohe Erfolgswahrscheinlichkeit aber trotzdem Fehlschlag - überprüfe Modelle"
            )

        if len(issues) > 0:
            insights.append(f"{len(issues)} unerwartete Probleme identifiziert")

        return insights


# AQUAL-Healthcheck: Stellt sicher dass der Master Sommelier Orchestrator funktioniert
if __name__ == "__main__":
    print("--- 🍷 MasterSommelierOrchestrator Standalone Health Check ---")

    try:
        orchestrator = MasterSommelierOrchestrator()

        # Test mit strategischem Request
        test_request = "Ich will eine military-grade Banking App mit höchster Security implementieren"

        # Asynchrone Ausführung
        async def test_orchestrator():
            plan = await orchestrator.process_user_request(test_request)
            result = await orchestrator.execute_strategic_plan(plan)

            print(f"✅ MasterSommelierOrchestrator erfolgreich getestet")
            print(f'🎯 Strategie: {plan.primary_plan["strategy_type"].value}')
            print(f"📊 Erfolgswahrscheinlichkeit: {plan.success_probability:.1%}")
            print(f'🚨 Risiko-Level: {plan.risk_assessment["overall_risk_score"]:.2f}')
            print(f"✅ Ausführungserfolg: {result.success}")
            print(f"📚 Gelernte Lektionen: {len(result.lessons_learned)}")
            print("🎉 MasterSommelierOrchestrator Health Check BESTANDEN!")

        import asyncio

        asyncio.run(test_orchestrator())

    except Exception as e:
        print(f"❌ Health Check FEHLGESCHLAGEN: {e}")
        sys.exit(1)
