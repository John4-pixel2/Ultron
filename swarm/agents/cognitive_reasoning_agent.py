#!/usr/bin/env python3
"""
🧠 Cognitive Reasoning Agent
Ermöglicht Agenten erkenntnisbasierte Antworten wie:
"Ich sehe das Problem - der WebDriver Manager versucht, Chrome Driver herunterzuladen, 
aber die Netzwerkverbindung funktioniert nicht. Lass uns eine alternative Lösung implementieren, 
die ohne Browser-Automatisierung auskommt und stattdessen die existierenden Daten besser nutzt."
"""

import asyncio
import re
from dataclasses import dataclass
from enum import Enum
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

# from swarm.types import AutomationPattern  # Temporarily removed for standalone testing


class ProblemType(Enum):
    """Kategorisierung von Problemtypen für kognitive Mustererkennung"""
    NETWORK_CONNECTIVITY = "network_connectivity"
    DEPENDENCY_MISSING = "dependency_missing"
    RESOURCE_CONSTRAINT = "resource_constraint"
    AUTHENTICATION_FAILURE = "authentication_failure"
    DATA_UNAVAILABLE = "data_unavailable"
    EXTERNAL_SERVICE_DOWN = "external_service_down"
    BROWSER_AUTOMATION = "browser_automation"
    PERMISSION_DENIED = "permission_denied"
    TIMEOUT_ISSUE = "timeout_issue"
    # 🆕 ENHANCED: Advanced problem types
    PERFORMANCE_DEGRADATION = "performance_degradation"  # Performance-Probleme
    MEMORY_LEAK = "memory_leak"  # Speicherlecks
    CONCURRENCY_ISSUE = "concurrency_issue"  # Nebenläufigkeitsprobleme
    INTEGRATION_FAILURE = "integration_failure"  # Integrationsprobleme
    CONFIGURATION_ERROR = "configuration_error"  # Konfigurationsfehler
    UNKNOWN = "unknown"


class SolutionStrategy(Enum):
    """Alternative Lösungsstrategien"""
    USE_EXISTING_DATA = "use_existing_data"
    FALLBACK_MECHANISM = "fallback_mechanism"
    ALTERNATIVE_LIBRARY = "alternative_library"
    OFFLINE_MODE = "offline_mode"
    SIMPLIFIED_APPROACH = "simplified_approach"
    SKIP_OPTIONAL_FEATURE = "skip_optional_feature"
    RETRY_WITH_BACKOFF = "retry_with_backoff"
    CACHE_RESULTS = "cache_results"
    # 🆕 ENHANCED: Advanced strategies
    PREDICTIVE_SOLUTION = "predictive_solution"  # Vorhersage basierte Lösungen
    CONTEXT_AWARE_ADAPTATION = "context_aware_adaptation"  # Kontextbewusste Anpassung
    COLLABORATIVE_SOLUTION = "collaborative_solution"  # Kollaborative Problemlösung
    LEARNING_BASED_FIX = "learning_based_fix"  # Lernbasierte Reparaturen"


@dataclass
class ProblemRecognition:
    """Erkanntes Problem mit Kontext"""
    problem_type: ProblemType
    symptoms: List[str]
    evidence: Dict[str, Any]
    confidence: float
    context: Dict[str, Any]


@dataclass
class CognitiveInsight:
    """Kognitive Erkenntnis mit natürlicher Sprachformulierung"""
    problem_statement: str  # "Ich sehe das Problem..."
    root_cause: str
    impact_assessment: str
    alternative_solution: str
    implementation_hint: str
    confidence: float
    reasoning_steps: List[str]
    # 🆕 ENHANCED: Advanced insights
    predictive_suggestions: List[str]  # Vorhersage basierte Vorschläge
    collaboration_needs: List[str]  # Benötigte Kollaboration
    learning_opportunities: List[str]  # Lernmöglichkeiten
    risk_assessment: str  # Risikoanalyse
    success_probability: float  # Erfolgswahrscheinlichkeit


class CognitiveReasoningAgent:
    """
    🧠 Kognitive推理引擎 für Agenten
    
    Ermöglicht natürliche, erkenntnisbasierte Problemlösung
    """

    def __init__(self, workspace_path: Optional[Path] = None):
        self.workspace_path = workspace_path or Path.cwd()
        self.problem_patterns = self._initialize_problem_patterns()
        self.solution_strategies = self._initialize_solution_strategies()

    def _initialize_problem_patterns(self) -> Dict[ProblemType, Dict]:
        """Initialisiert Problemerkennungsmuster"""
        return {
            ProblemType.NETWORK_CONNECTIVITY: {
                "keywords": ["connection", "network", "timeout", "unreachable", "dns", "internet"],
                "error_patterns": [
                    r"connection.*refused",
                    r"network.*unreachable", 
                    r"timeout.*exceeded",
                    r"no.*internet",
                    r"dns.*resolution.*failed"
                ],
                "context_indicators": ["download", "fetch", "request", "api", "remote"]
            },
            ProblemType.BROWSER_AUTOMATION: {
                "keywords": ["webdriver", "chrome", "browser", "selenium", "playwright", "driver"],
                "error_patterns": [
                    r"webdriver.*manager",
                    r"chrome.*driver.*download",
                    r"browser.*not.*found",
                    r"selenium.*common.*exceptions"
                ],
                "context_indicators": ["automation", "scraping", "testing", "ui", "element"]
            },
            ProblemType.DEPENDENCY_MISSING: {
                "keywords": ["module", "import", "package", "library", "dependency"],
                "error_patterns": [
                    r"module.*not.*found",
                    r"import.*error",
                    r"no.*module.*named",
                    r"dependency.*not.*found"
                ],
                "context_indicators": ["install", "requirement", "pip", "conda"]
            },
            ProblemType.RESOURCE_CONSTRAINT: {
                "keywords": ["memory", "disk", "space", "cpu", "resource"],
                "error_patterns": [
                    r"out.*of.*memory",
                    r"disk.*full",
                    r"resource.*exhausted",
                    r"memory.*error"
                ],
                "context_indicators": ["allocation", "usage", "limit", "quota"]
            },
            ProblemType.AUTHENTICATION_FAILURE: {
                "keywords": ["auth", "login", "credential", "token", "unauthorized"],
                "error_patterns": [
                    r"authentication.*failed",
                    r"unauthorized",
                    r"invalid.*token",
                    r"login.*failed"
                ],
                "context_indicators": ["api", "service", "access", "permission"]
            },
            # 🆕 ENHANCED: Advanced problem patterns
            ProblemType.PERFORMANCE_DEGRADATION: {
                "keywords": ["slow", "performance", "lag", "delay", "bottleneck"],
                "error_patterns": [
                    r"slow.*response",
                    r"performance.*degradation",
                    r"high.*latency",
                    r"bottleneck.*detected"
                ],
                "context_indicators": ["database", "api", "rendering", "processing"]
            },
            ProblemType.MEMORY_LEAK: {
                "keywords": ["leak", "memory", "allocation", "gc", "heap"],
                "error_patterns": [
                    r"memory.*leak",
                    r"heap.*exhausted",
                    r"gc.*overhead",
                    r"out.*of.*memory.*gradual"
                ],
                "context_indicators": ["long_running", "allocation", "objects", "references"]
            },
            ProblemType.CONCURRENCY_ISSUE: {
                "keywords": ["race", "deadlock", "concurrent", "thread", "async"],
                "error_patterns": [
                    r"race.*condition",
                    r"deadlock.*detected",
                    r"concurrent.*modification",
                    r"thread.*safety"
                ],
                "context_indicators": ["async", "await", "thread", "lock", "mutex"]
            },
            ProblemType.INTEGRATION_FAILURE: {
                "keywords": ["integration", "api", "service", "endpoint", "interface"],
                "error_patterns": [
                    r"integration.*failed",
                    r"api.*incompatible",
                    r"service.*unavailable",
                    r"endpoint.*error"
                ],
                "context_indicators": ["external", "third_party", "api", "service"]
            },
            ProblemType.CONFIGURATION_ERROR: {
                "keywords": ["config", "setting", "parameter", "environment", "deployment"],
                "error_patterns": [
                    r"configuration.*error",
                    r"invalid.*setting",
                    r"missing.*parameter",
                    r"environment.*mismatch"
                ],
                "context_indicators": ["config", "env", "deployment", "setup"]
            }
        }

    def _initialize_solution_strategies(self) -> Dict[ProblemType, List[SolutionStrategy]]:
        """Initialisiert Lösungsstrategien pro Problemtyp"""
        return {
            ProblemType.NETWORK_CONNECTIVITY: [
                SolutionStrategy.USE_EXISTING_DATA,
                SolutionStrategy.CACHE_RESULTS,
                SolutionStrategy.OFFLINE_MODE,
                SolutionStrategy.RETRY_WITH_BACKOFF,
                SolutionStrategy.PREDICTIVE_SOLUTION  # 🆕 Predictive network recovery
            ],
            ProblemType.BROWSER_AUTOMATION: [
                SolutionStrategy.USE_EXISTING_DATA,
                SolutionStrategy.ALTERNATIVE_LIBRARY,
                SolutionStrategy.SIMPLIFIED_APPROACH,
                SolutionStrategy.SKIP_OPTIONAL_FEATURE,
                SolutionStrategy.CONTEXT_AWARE_ADAPTATION  # 🆕 Adaptive browser alternatives
            ],
            ProblemType.DEPENDENCY_MISSING: [
                SolutionStrategy.ALTERNATIVE_LIBRARY,
                SolutionStrategy.SIMPLIFIED_APPROACH,
                SolutionStrategy.SKIP_OPTIONAL_FEATURE,
                SolutionStrategy.LEARNING_BASED_FIX  # 🆕 Auto-learn dependency patterns
            ],
            ProblemType.RESOURCE_CONSTRAINT: [
                SolutionStrategy.SIMPLIFIED_APPROACH,
                SolutionStrategy.CACHE_RESULTS,
                SolutionStrategy.SKIP_OPTIONAL_FEATURE,
                SolutionStrategy.PREDICTIVE_SOLUTION  # 🆕 Predictive resource optimization
            ],
            ProblemType.AUTHENTICATION_FAILURE: [
                SolutionStrategy.FALLBACK_MECHANISM,
                SolutionStrategy.SKIP_OPTIONAL_FEATURE,
                SolutionStrategy.USE_EXISTING_DATA,
                SolutionStrategy.CONTEXT_AWARE_ADAPTATION  # 🆕 Adaptive auth strategies
            ],
            # 🆕 ENHANCED: Advanced solution strategies
            ProblemType.PERFORMANCE_DEGRADATION: [
                SolutionStrategy.CACHE_RESULTS,
                SolutionStrategy.SIMPLIFIED_APPROACH,
                SolutionStrategy.PREDICTIVE_SOLUTION,
                SolutionStrategy.CONTEXT_AWARE_ADAPTATION
            ],
            ProblemType.MEMORY_LEAK: [
                SolutionStrategy.SIMPLIFIED_APPROACH,
                SolutionStrategy.FALLBACK_MECHANISM,
                SolutionStrategy.LEARNING_BASED_FIX,
                SolutionStrategy.PREDICTIVE_SOLUTION
            ],
            ProblemType.CONCURRENCY_ISSUE: [
                SolutionStrategy.SIMPLIFIED_APPROACH,
                SolutionStrategy.CONTEXT_AWARE_ADAPTATION,
                SolutionStrategy.LEARNING_BASED_FIX,
                SolutionStrategy.COLLABORATIVE_SOLUTION
            ],
            ProblemType.INTEGRATION_FAILURE: [
                SolutionStrategy.FALLBACK_MECHANISM,
                SolutionStrategy.ALTERNATIVE_LIBRARY,
                SolutionStrategy.COLLABORATIVE_SOLUTION,
                SolutionStrategy.CONTEXT_AWARE_ADAPTATION
            ],
            ProblemType.CONFIGURATION_ERROR: [
                SolutionStrategy.SIMPLIFIED_APPROACH,
                SolutionStrategy.FALLBACK_MECHANISM,
                SolutionStrategy.LEARNING_BASED_FIX,
                SolutionStrategy.PREDICTIVE_SOLUTION
            ]
        }

    async def analyze_situation(
        self, 
        error_message: str, 
        context: Dict[str, Any],
        available_resources: Optional[Dict[str, Any]] = None
    ) -> CognitiveInsight:
        """
        Analysiert eine Situation und generiert kognitive Erkenntnis
        
        Args:
            error_message: Die Fehlermeldung oder Problembeschreibung
            context: Zusätzlicher Kontext (was wurde versucht, Umgebung, etc.)
            available_resources: Verfügbare Ressourcen/Alternativen
            
        Returns:
            CognitiveInsight mit natürlicher Sprachformulierung
        """
        # 1. Problem erkennen
        problem = await self._recognize_problem(error_message, context)
        
        # 2. Ursachen analysieren
        root_cause = await self._analyze_root_cause(problem, context)
        
        # 3. Auswirkungen bewerten
        impact = await self._assess_impact(problem, context)
        
        # 4. Alternative Lösung entwickeln
        solution = await self._develop_alternative_solution(
            problem, root_cause, context, available_resources
        )
        
        # 5. Natürliche Sprachformulierung generieren
        insight = await self._generate_natural_language_insight(
            problem, root_cause, impact, solution
        )
        
        return insight

    async def _recognize_problem(
        self, error_message: str, context: Dict[str, Any]
    ) -> ProblemRecognition:
        """Erkennt den Problemtyp basierend auf Fehlermeldung und Kontext"""
        error_lower = error_message.lower()
        context_str = " ".join(str(v).lower() for v in context.values())
        combined_text = f"{error_lower} {context_str}"
        
        best_match = None
        best_score = 0.0
        
        for problem_type, pattern in self.problem_patterns.items():
            score = 0.0
            
            # Keyword matching
            keyword_matches = sum(1 for kw in pattern["keywords"] if kw in combined_text)
            score += keyword_matches * 0.3
            
            # Regex pattern matching
            pattern_matches = sum(1 for p in pattern["error_patterns"] if re.search(p, error_lower))
            score += pattern_matches * 0.5
            
            # Context indicator matching
            context_matches = sum(1 for ci in pattern["context_indicators"] if ci in context_str)
            score += context_matches * 0.2
            
            if score > best_score:
                best_score = score
                best_match = problem_type
        
        # Symptome extrahieren
        symptoms = self._extract_symptoms(error_message, best_match)
        
        # Evidence sammeln
        evidence = {
            "error_message": error_message,
            "context": context,
            "keyword_matches": [kw for kw in self.problem_patterns[best_match]["keywords"] 
                              if kw in combined_text] if best_match else [],
            "pattern_matches": [p for p in self.problem_patterns[best_match]["error_patterns"] 
                              if re.search(p, error_lower)] if best_match else []
        }
        
        return ProblemRecognition(
            problem_type=best_match or ProblemType.UNKNOWN,
            symptoms=symptoms,
            evidence=evidence,
            confidence=min(best_score, 1.0),
            context=context
        )

    def _extract_symptoms(self, error_message: str, problem_type: ProblemType) -> List[str]:
        """Extrahiert spezifische Symptome aus der Fehlermeldung"""
        symptoms = []
        
        if problem_type == ProblemType.NETWORK_CONNECTIVITY:
            if "connection" in error_message.lower():
                symptoms.append("Verbindungsproblem erkannt")
            if "timeout" in error_message.lower():
                symptoms.append("Timeout aufgetreten")
            if "dns" in error_message.lower():
                symptoms.append("DNS-Auflösung fehlgeschlagen")
                
        elif problem_type == ProblemType.BROWSER_AUTOMATION:
            if "webdriver" in error_message.lower():
                symptoms.append("WebDriver Manager involviert")
            if "chrome" in error_message.lower():
                symptoms.append("Chrome Driver spezifisches Problem")
            if "download" in error_message.lower():
                symptoms.append("Download-Versuch fehlgeschlagen")
        
        return symptoms or ["Allgemeiner Fehler erkannt"]

    async def _analyze_root_cause(
        self, problem: ProblemRecognition, context: Dict[str, Any]
    ) -> str:
        """Analysiert die Wurzelursache des Problems"""
        if problem.problem_type == ProblemType.NETWORK_CONNECTIVITY:
            if "download" in context.get("action", "").lower():
                return "Netzwerkverbindung funktioniert nicht, daher kann der WebDriver Manager Chrome Driver nicht herunterladen"
            return "Netzwerkverbindungsproblem verhindert externe Kommunikation"
            
        elif problem.problem_type == ProblemType.BROWSER_AUTOMATION:
            if "webdriver" in problem.evidence.get("error_message", "").lower():
                return "WebDriver Manager versucht automatisiert Chrome Driver herunterzuladen, aber keine Netzwerkverbindung verfügbar"
            return "Browser-Automatisierung kann aufgrund fehlender Abhängigkeiten nicht ausgeführt werden"
            
        elif problem.problem_type == ProblemType.DEPENDENCY_MISSING:
            return "Erforderliche Bibliothek oder Modul ist nicht installiert oder nicht verfügbar"
            
        elif problem.problem_type == ProblemType.RESOURCE_CONSTRAINT:
            return "Systemressourcen (Speicher/CPU) sind erschöpft"
            
        elif problem.problem_type == ProblemType.AUTHENTICATION_FAILURE:
            return "Authentifizierung fehlgeschlagen - ungültige Anmeldedaten oder Token"
            
        return "Unbekannte Ursache - weitere Analyse erforderlich"

    async def _assess_impact(
        self, problem: ProblemRecognition, context: Dict[str, Any]
    ) -> str:
        """Bewertet die Auswirkungen des Problems"""
        severity = "kritisch" if problem.confidence > 0.8 else ("mittel" if problem.confidence > 0.5 else "gering")
        
        if problem.problem_type == ProblemType.NETWORK_CONNECTIVITY:
            return f"Alle externen Abhängigkeiten sind betroffen - {severity}e Beeinträchtigung der Funktionalität"
            
        elif problem.problem_type == ProblemType.BROWSER_AUTOMATION:
            return f"UI-Automatisierung und Web-Scraping sind nicht möglich - {severity}e Einschränkung der Testfähigkeit"
            
        elif problem.problem_type == ProblemType.DEPENDENCY_MISSING:
            return f"Bestimmte Funktionen stehen nicht zur Verfügung - {severity}e Funktionseinschränkung"
            
        return f"Allgemeine Beeinträchtigung des Systems - {severity}e Auswirkungen"

    async def _develop_alternative_solution(
        self,
        problem: ProblemRecognition,
        root_cause: str,
        context: Dict[str, Any],
        available_resources: Optional[Dict[str, Any]]
    ) -> str:
        """Entwickelt alternative Lösungsstrategie"""
        strategies = self.solution_strategies.get(problem.problem_type, [])
        
        if problem.problem_type == ProblemType.BROWSER_AUTOMATION:
            if SolutionStrategy.USE_EXISTING_DATA in strategies:
                return "Verwende existierende Daten statt Live-Web-Scraping, implementiere Daten-basierte Alternative"
            elif SolutionStrategy.SIMPLIFIED_APPROACH in strategies:
                return "Vereinfache den Ansatz - verzichte auf Browser-Automatisierung und nutze direkte API-Zugriffe"
                
        elif problem.problem_type == ProblemType.NETWORK_CONNECTIVITY:
            if SolutionStrategy.USE_EXISTING_DATA in strategies:
                return "Arbeite mit lokalen/cached Daten statt Live-Daten aus dem Netzwerk"
            elif SolutionStrategy.OFFLINE_MODE in strategies:
                return "Aktiviere Offline-Modus mit reduzierter Funktionalität"
                
        return "Implementiere Fallback-Mechanismus mit alternativer Vorgehensweise"

    async def _generate_natural_language_insight(
        self,
        problem: ProblemRecognition,
        root_cause: str,
        impact: str,
        solution: str
    ) -> CognitiveInsight:
        """Generiert natürliche Sprachformulierung der Erkenntnis"""
        
        # Problem statement (Beispiel: "Ich sehe das Problem...")
        problem_statement = f"Ich sehe das Problem - {root_cause.lower()}"
        
        # Reasoning steps
        reasoning_steps = [
            f"Erkannter Problemtyp: {problem.problem_type.value}",
            f"Symptome: {', '.join(problem.symptoms)}",
            f"Verfügbarkeit: {problem.confidence:.0%} Confidence",
            f"Bewertung: {impact}"
        ]
        
        # 🆕 ENHANCED: Advanced insights generation
        predictive_suggestions = await self._generate_predictive_suggestions(problem, solution)
        collaboration_needs = await self._identify_collaboration_needs(problem, root_cause)
        learning_opportunities = await self._extract_learning_opportunities(problem)
        risk_assessment = await self._assess_risks(problem, solution)
        success_probability = await self._calculate_success_probability(problem, solution)
        
        # Implementation hint
        implementation_hint = await self._generate_implementation_hint(
            problem.problem_type, solution
        )
        
        return CognitiveInsight(
            problem_statement=problem_statement,
            root_cause=root_cause,
            impact_assessment=impact,
            alternative_solution=solution,
            implementation_hint=implementation_hint,
            confidence=problem.confidence,
            reasoning_steps=reasoning_steps,
            # 🆕 Enhanced insights
            predictive_suggestions=predictive_suggestions,
            collaboration_needs=collaboration_needs,
            learning_opportunities=learning_opportunities,
            risk_assessment=risk_assessment,
            success_probability=success_probability
        )

    async def _generate_implementation_hint(
        self, problem_type: ProblemType, solution: str
    ) -> str:
        """Generiert konkreten Implementierungshinweis"""
        if problem_type == ProblemType.BROWSER_AUTOMATION:
            return "Prüfe available_data.json und implementiere parse_existing_data() Funktion statt webdriver"
        elif problem_type == ProblemType.NETWORK_CONNECTIVITY:
            return "Aktiviere cache_mode=True und nutze load_from_cache() Methode"
        elif problem_type == ProblemType.DEPENDENCY_MISSING:
            return "Installiere alternative Bibliothek mit pip install <alternative> oder implementiere eigenes Modul"
        return "Implementiere Fallback-Logik mit try-except Block und alternativer Methode"

    async def _generate_predictive_suggestions(self, problem: ProblemRecognition, solution: str) -> List[str]:
        """🆕 ENHANCED: Generiert vorhersagebasierte Vorschläge"""
        suggestions = []
        
        if problem.problem_type == ProblemType.NETWORK_CONNECTIVITY:
            suggestions.extend([
                "Implementiere proaktives Netzwerk-Monitoring",
                "Nutze predictive caching für häufige API-Aufrufe",
                "Plane Offline-Mode für geplante Wartungsarbeiten"
            ])
        elif problem.problem_type == ProblemType.PERFORMANCE_DEGRADATION:
            suggestions.extend([
                "Implementiere predictive performance monitoring",
                "Nutze machine learning für workload vorhersagen",
                "Plane auto-scaling basierend auf historischen mustern"
            ])
        elif problem.problem_type == ProblemType.MEMORY_LEAK:
            suggestions.extend([
                "Implementiere proaktives memory monitoring",
                "Nutze predictive garbage collection",
                "Plane restarts basierend auf memory trends"
            ])
        
        return suggestions

    async def _identify_collaboration_needs(self, problem: ProblemRecognition, root_cause: str) -> List[str]:
        """🆕 ENHANCED: Identifiziert benötigte Kollaboration"""
        needs = []
        
        if problem.problem_type == ProblemType.INTEGRATION_FAILURE:
            needs.extend([
                "API-Team für endpoint-optimierung",
                "Security-Team für authentifizierung",
                "DevOps-Team für deployment-koordination"
            ])
        elif problem.problem_type == ProblemType.CONCURRENCY_ISSUE:
            needs.extend([
                "Senior-Developer für thread-safety review",
            ])
        elif problem.problem_type == ProblemType.CONFIGURATION_ERROR:
            needs.extend([
                "DevOps-Team für environment-konfiguration",
                "Security-Team für credential-management"
            ])
        
        return needs

    async def _extract_learning_opportunities(self, problem: ProblemRecognition) -> List[str]:
        """🆕 ENHANCED: Extrahiert Lernmöglichkeiten"""
        opportunities = []
        
        opportunities.append(f"Lerne {problem.problem_type.value} patterns")
        opportunities.append("Implementiere automated testing für ähnliche probleme")
        opportunities.append("Erstelle knowledge-base eintrag für zukunft")
        
        if problem.confidence < 0.7:
            opportunities.append("Verbessere pattern recognition für niedrige confidence")
        
        return opportunities

    async def _assess_risks(self, problem: ProblemRecognition, solution: str) -> str:
        """🆕 ENHANCED: Bewertet risiken der lösung"""
        risk_level = "niedrig"
        
        if "fallback" in solution.lower():
            risk_level = "mittel"
        elif "skip" in solution.lower():
            risk_level = "hoch"
        
        if problem.confidence < 0.5:
            risk_level = "hoch"
        
        risk_factors = []
        if risk_level == "hoch":
            risk_factors.append("Fehlerrisiko bei ungetesteter lösung")
        if "collaborative" in solution.lower():
            risk_factors.append("Abhängigkeit von anderen teams")
        
        return f"Risiko: {risk_level.upper()} - {'; '.join(risk_factors) if risk_factors else 'keine spezifischen risiken'}"

    async def _calculate_success_probability(self, problem: ProblemRecognition, solution: str) -> float:
        """🆕 ENHANCED: Berechnet erfolgswahrscheinlichkeit"""
        base_probability = problem.confidence
        
        # Bonus für bewährte strategien
        if "cache" in solution.lower():
            base_probability += 0.1
        if "existing" in solution.lower():
            base_probability += 0.15
        
        # Malus für risikoreiche strategien
        if "skip" in solution.lower():
            base_probability -= 0.2
        if "experimental" in solution.lower():
            base_probability -= 0.1
        
        return min(max(base_probability, 0.1), 0.95)

    async def generate_response_template(self, insight: CognitiveInsight) -> str:
        """Generiert vollständige Antwort im gewünschten Format"""
        
        response = f"""{insight.problem_statement} {insight.alternative_solution}.

**Analyse:**
- Ursache: {insight.root_cause}
- Auswirkungen: {insight.impact_assessment}
- Confidence: {insight.confidence:.0%}
- Erfolgswahrscheinlichkeit: {insight.success_probability:.0%}
- Risiko: {insight.risk_assessment}

**🆕 Predictive Vorschläge:**
{chr(10).join(f'- {suggestion}' for suggestion in insight.predictive_suggestions)}

**🤝 Benötigte Kollaboration:**
{chr(10).join(f'- {need}' for need in insight.collaboration_needs)}

**📚 Lernmöglichkeiten:**
{chr(10).join(f'- {opportunity}' for opportunity in insight.learning_opportunities)}

**Vorgehen:**
{insight.implementation_hint}

**Begründung:**
{chr(10).join(f"- {step}" for step in insight.reasoning_steps)}"""
        
        return response


# ═══════════════════════════════════════════════════════════
# Demo / Testing
# ═══════════════════════════════════════════════════════════

async def demo_cognitive_reasoning():
    """Demo der ENHANCED kognitiven推理能力"""
    agent = CognitiveReasoningAgent()
    
    # Beispiel 1: Performance Problem (Neu)
    print("🧠 Demo 1: Performance Problem")
    print("=" * 50)
    
    error_message = "API response time increased from 200ms to 2000ms over last hour"
    context = {
        "action": "api_request",
        "service": "user_service",
        "environment": "production",
        "users_affected": 1500
    }
    available_resources = {
        "cache_available": True,
        "monitoring_tools": True,
        "auto_scaling": True
    }
    
    insight = await agent.analyze_situation(error_message, context, available_resources)
    response = await agent.generate_response_template(insight)
    
    print(response)
    print("\n" + "=" * 50 + "\n")
    
    # Beispiel 2: Concurrency Issue (Neu)
    print("🧠 Demo 2: Concurrency Issue")
    print("=" * 50)
    
    error_message = "Race condition detected in user session management - data corruption reported"
    context = {
        "action": "session_update",
        "component": "user_manager",
        "concurrent_users": 500,
        "impact": "data_corruption"
    }
    
    insight2 = await agent.analyze_situation(error_message, context)
    response2 = await agent.generate_response_template(insight2)
    
    print(response2)
    print("\n" + "=" * 50 + "\n")
    
    # Beispiel 3: Integration Failure (Neu)
    print("🧠 Demo 3: Integration Failure")
    print("=" * 50)
    
    error_message = "Payment gateway API incompatible with our request format - 400 Bad Request"
    context = {
        "action": "payment_processing",
        "service": "stripe_api",
        "impact": "payment_failure",
        "business_critical": True
    }
    
    insight3 = await agent.analyze_situation(error_message, context)
    response3 = await agent.generate_response_template(insight3)
    
    print(response3)


if __name__ == "__main__":
    asyncio.run(demo_cognitive_reasoning())
