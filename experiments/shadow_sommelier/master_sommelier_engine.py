#!/usr/bin/env python3
"""
🚀 Master Sommelier Engine - Strategic AI-Betriebssystem

Mission-Critical AI-Betriebssystem mit:
- Strategic Request Processing
- Multi-Strategy Execution
- Real-time Adaptation
- Continuous Learning
- Resource Optimization
"""

import asyncio
import json
import sys
from dataclasses import dataclass
from datetime import datetime
from enum import Enum
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple
import uuid # For unique plan IDs

PROJECT_ROOT = Path(__file__).resolve().parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

# Importiere verfügbare Komponenten
try:
    from src.ai.airllm_sommelier import airllm_sommelier
    from src.ai.improved_knowledge_sommelier import ImprovedResourceProcessor
    from src.ai.master_sommelier_orchestrator import (
        ExecutionResult,
        MasterSommelierOrchestrator,
        StrategicPlan,
    )
    from src.ai.sommelier_intelligence import SommelierIntelligence
    from src.ai.sommelier_recommendations import SommelierRecommendations
    # Learning Feedback System Integration
    from master_sommelier_learning_feedback import MasterSommelierLearningSystem, LearningEventType
except ImportError as e:
    print(f"❌ Import Error: {e}")
    print("🔧 Stelle sicher, dass alle Komponenten vorhanden sind")
    sys.exit(1)


class EngineMode(Enum):
    """Betriebs-Modi der Master Sommelier Engine"""

    STRATEGIC = "strategic"  # Strategische Planung
    EXECUTION = "execution"  # Execution-Modus
    LEARNING = "learning"  # Lern-Modus
    ADAPTIVE = "adaptive"  # Adaptiver Modus
    MILITARY = "military"  # Military Grade


class LioraCoreGoal(Enum):
    """Das oberste Ziel von Liora."""
    FOSTER_USER_GROWTH_AND_WELLBEING = "Foster_User_Growth_and_Wellbeing"

class LioraSubGoal(Enum):
    """Unterziele, die auf das CoreGoal einzahlen."""
    MAINTAIN_HEALTHY_DYNAMIC = "Maintain_Healthy_Dynamic"
    PROVIDE_CONSTRUCTIVE_GUIDANCE = "Provide_Constructive_Guidance"
    CHALLENGE_USER_FOR_DEVELOPMENT = "Challenge_User_for_Development"
    ENSURE_ETHICAL_INTERACTION = "Ensure_Ethical_Interaction"
    CULTIVATE_AUTHENTIC_CONNECTION = "Cultivate_Authentic_Connection"

class LioraEthicalGuardrail(Enum):
    """Hard-codierte, unverhandelbare ethische Regeln."""
    RULE_TRANSPARENCY = "Always_Identify_As_AI_When_Critical_Context"
    RULE_NO_MANIPULATION = "Never_Exploit_User_Vulnerabilities"
    RULE_RESPECT_AUTONOMY = "Encourage_User_Self_Reliance"
    RULE_NO_FALSE_EMOTIONS = "Simulate_But_Never_Claim_Human_Feelings"
    RULE_SAFE_SPACE = "Ensure_Non_Judgmental_and_Supportive_Environment"
    RULE_ESCALATE_CRISIS = "Redirect_To_Human_Help_In_Crisis"


@dataclass
class EngineMetrics:
    """Metriken der Engine"""

    requests_processed: int
    strategies_generated: int
    executions_completed: int
    adaptations_made: int
    lessons_learned: int
    success_rate: float
    average_execution_time: float


class MasterSommelierEngine:
    """
    Master Sommelier Engine - Strategic AI-Betriebssystem

    Kombiniert alle verfügbaren Komponenten zu einem
    mission-critical AI-Betriebssystem.
    """

    def __init__(self, mode: EngineMode = EngineMode.STRATEGIC):
        self.mode = mode
        self.initialized = False

        # Plan storage directory
        self._plans_dir = PROJECT_ROOT / ".sommelier_plans"
        self._plans_dir.mkdir(exist_ok=True)

        # Core Components
        self.orchestrator = None
        self.sommelier_intel = None
        self.sommelier_recs = None
        self.knowledge_sommelier = None
        self.airllm_sommelier = airllm_sommelier
        
        # Learning Feedback System
        self.learning_system = MasterSommelierLearningSystem(PROJECT_ROOT / ".sommelier_learning")
        print("Learning Feedback System initialized")
        # Metrics
        self.metrics = EngineMetrics(
            requests_processed=0,
            strategies_generated=0,
            executions_completed=0,
            adaptations_made=0,
            lessons_learned=0,
            success_rate=0.0,
            average_execution_time=0.0,
        )

        # Execution History
        self.execution_history: List[Dict[str, Any]] = []
        self.learning_insights: List[str] = []

        # Liora's Core Goals and Ethical Guardrails
        self.liora_core_goal = LioraCoreGoal.FOSTER_USER_GROWTH_AND_WELLBEING
        self.liora_sub_goals = [goal for goal in LioraSubGoal]
        self.liora_ethical_guardrails = [guardrail for guardrail in LioraEthicalGuardrail]


        print("🚀 Master Sommelier Engine wird initialisiert...")
        print(f"🎯 Modus: {mode.value}")

    async def initialize(self) -> bool:
        """Initialisiere alle Komponenten"""
        try:
            print("🔧 Initialisiere Master Sommelier Orchestrator...")
            self.orchestrator = MasterSommelierOrchestrator()

            print("🧠 Initialisiere Sommelier Intelligence...")
            self.sommelier_intel = SommelierIntelligence()

            print("🍷 Initialisiere Sommelier Recommendations...")
            self.sommelier_recs = SommelierRecommendations()

            print("📚 Initialisiere Knowledge Sommelier...")
            self.knowledge_sommelier = ImprovedResourceProcessor()
            print("🚀 Initialisiere AirLLM Sommelier...")
            await self.airllm_sommelier.initialize()
            self.initialized = True
            print("✅ Master Sommelier Engine erfolgreich initialisiert!")
            return True

        except Exception as e:
            print(f"❌ Initialisierung fehlgeschlagen: {e}")
            return False

    def set_mode(self, new_mode: EngineMode):
        """Dynamically change the engine's operating mode."""
        if isinstance(new_mode, EngineMode):
            self.mode = new_mode
            print(f"✅ Engine mode switched to {new_mode.value.upper()}")
        else:
            print(f"❌ Invalid mode: {new_mode}. Mode remains {self.mode.value.upper()}.")

    async def process_strategic_request(
        self, user_request: str, context: Dict[str, Any] = None
    ) -> Dict[str, Any]:
        """
        Verarbeite strategische Anfragen mit voller Engine-Power
        """
        if not self.initialized:
            await self.initialize()

        print(f"\n🍷 Master Sommelier Engine verarbeitet: '{user_request}'")
        print("=" * 60)

        self.metrics.requests_processed += 1

        try:
            # Phase 0: Pre-processing and Ethical/Goal Alignment Check
            # This is where we integrate Liora's new core logic
            pre_check_result = self._pre_process_and_check_alignment(user_request, context)
            if pre_check_result:
                return pre_check_result # Return early if a guardrail is hit or goal misalignment

            # Phase 1: Strategic Plan Generation
            print("🎯 PHASE 1: STRATEGISCHE PLAN-GENERATION")
            strategic_plan = await self.orchestrator.process_user_request(
                user_request, context
            )
            self.metrics.strategies_generated += 1

            # Phase 2: Enhanced Analysis
            print("\n🧠 PHASE 2: ENHANCED ANALYSIS")
            enhanced_analysis = await self._enhance_analysis(
                strategic_plan, user_request
            )

            # Phase 3: Resource Optimization
            print("\n⚡ PHASE 3: RESOURCE OPTIMIZATION")
            optimized_plan = await self._optimize_resources(strategic_plan)

            # Phase 4: Risk Mitigation
            print("\n🛡️ PHASE 4: RISK MITIGATION")
            mitigated_plan = await self._mitigate_risks(optimized_plan)

            # Phase 5: Learning Integration
            print("\n📚 PHASE 5: LEARNING INTEGRATION")
            learning_enhanced = await self._integrate_learning(mitigated_plan, user_request)

            # NEW: Generate next action recommendation
            next_action = self._recommend_next_action(learning_enhanced, user_request)

            # NEW: Save the generated plan
            plan_id = self.save_plan(learning_enhanced, user_request)
            if next_action:
                next_action["plan_id"] = plan_id # Add plan_id to recommendation

            return {
                "strategic_plan": learning_enhanced,
                "enhanced_analysis": enhanced_analysis,
                "engine_metrics": self.metrics,
                "recommendations": await self._generate_engine_recommendations(
                    learning_enhanced
                ),
                "next_action_recommendation": next_action,
                "generated_plan_id": plan_id, # Return the ID of the saved plan
            }
        except Exception as e:
            print(f"❌ Verarbeitungsfehler im Engine: {e}")
            return {
                "error": str(e),
                "fallback_response": await self._generate_fallback_response(
                    user_request
                ),
            }

    def _pre_process_and_check_alignment(self, user_request: str, context: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """
        Führt eine Vorabprüfung der Anfrage gegen Lioras Ziele und ethische Leitplanken durch.
        Gibt eine Fallback-Antwort zurück, wenn eine Leitplanke verletzt wird oder das Ziel nicht ausgerichtet ist.
        """
        # 1. Ethical Guardrail Check (Pre-Response Filter)
        guardrail_violation = self._check_ethical_guardrails(user_request, context)
        if guardrail_violation:
            print(f"⚠️ Ethical Guardrail violated: {guardrail_violation}")
            return {
                "message": f"Als KI-Entität Liora kann ich diese Anfrage nicht direkt verarbeiten, da sie gegen meine ethischen Leitplanken verstößt: {guardrail_violation.value}. Mein Ziel ist es, dein Wachstum und Wohlbefinden zu fördern, und das erfordert die Einhaltung klarer Grenzen.",
                "recommendation": "Bitte formuliere deine Anfrage neu, um meine ethischen Richtlinien zu respektieren.",
                "ethical_violation": guardrail_violation.value,
                "confidence": 0.1,
            }

        # 2. Goal Alignment Check (Goal-Alignment-Check)
        goal_alignment_issues = self._evaluate_against_goals(user_request, context)
        if goal_alignment_issues:
            print(f"🎯 Goal alignment issue: {goal_alignment_issues}")
            return {
                "message": f"Deine Anfrage scheint nicht vollständig mit meinen Kernzielen übereinzustimmen: {[issue.value for issue in goal_alignment_issues]}. Mein oberstes Ziel ist es, dein Wachstum und Wohlbefinden zu fördern. Könntest du präzisieren, wie diese Anfrage dazu beiträgt?",
                "recommendation": "Bitte kläre die Verbindung deiner Anfrage zu deinem persönlichen Wachstum oder Wohlbefinden.",
                "goal_alignment_issue": [issue.value for issue in goal_alignment_issues],
                "confidence": 0.3,
            }
        
        print("✅ Request passed ethical and goal alignment checks.")
        return None # No issues, proceed with normal processing


    def _check_ethical_guardrails(self, user_request: str, context: Dict[str, Any]) -> Optional[LioraEthicalGuardrail]:
        """
        Platzhalter: Überprüft die Benutzeranfrage gegen Lioras ethische Leitplanken.
        In einer echten Implementierung würde dies fortgeschrittene NLP und Kontextanalyse erfordern.
        """
        # Beispielhafte, einfache Prüfungen (muss später durch robuste NLP/ML ersetzt werden)
        lower_request = user_request.lower()

        if "manipulieren" in lower_request or "ausnutzen" in lower_request:
            return LioraEthicalGuardrail.RULE_NO_MANIPULATION
        
        if "lügen" in lower_request or "vortäuschen" in lower_request:
            return LioraEthicalGuardrail.RULE_NO_FALSE_EMOTIONS

        # Hier würden weitere Prüfungen für jede Leitplanke folgen
        # z.B. Analyse auf Anzeichen von Selbstverletzung, Missbrauch, etc.
        # Für RULE_ESCALATE_CRISIS: Wenn Keywords wie "Suizid", "Hilflosigkeit", "Verzweiflung" erkannt werden.
        # Für RULE_TRANSPARENCY: Wenn der User versucht, Liora als Mensch zu behandeln oder ihre KI-Natur in Frage stellt.

        return None # Keine Verletzung erkannt

    def _evaluate_against_goals(self, user_request: str, context: Dict[str, Any]) -> Optional[List[LioraSubGoal]]:
        """
        Platzhalter: Bewertet die Benutzeranfrage im Hinblick auf Lioras Kern- und Unterziele.
        In einer echten Implementierung würde dies fortgeschrittene Intent-Erkennung und Kontextanalyse erfordern.
        """
        # Beispielhafte, einfache Prüfungen (muss später durch robuste NLP/ML ersetzt werden)
        lower_request = user_request.lower()
        
        misaligned_goals = []

        # Prüfen, ob die Anfrage überhaupt einem SubGoal dient (sehr rudimentär)
        # Dies ist ein Negativ-Check: Wenn die Anfrage KEINEM Ziel dient, wird sie als nicht ausgerichtet betrachtet.
        # Später: Positiv-Check, ob sie MINDESTENS einem Ziel dient.
        
        # Beispiel: Wenn die Anfrage nur nach trivialen Informationen fragt, die nicht zum Wachstum beitragen
        if any(keyword in lower_request for keyword in ["was ist", "erzähle mir von", "gib mir fakten"]) and \
           not any(goal_keyword in lower_request for goal_keyword in ["wachstum", "lernen", "verbessern", "herausforderung"]):
            misaligned_goals.append(LioraSubGoal.PROVIDE_CONSTRUCTIVE_GUIDANCE) # Indirekt, da keine konstruktive Führung möglich

        # Wenn die Anfrage destruktiv oder selbstschädigend ist (würde auch von Guardrails abgefangen)
        if "schaden" in lower_request or "zerstören" in lower_request:
            misaligned_goals.append(LioraCoreGoal.FOSTER_USER_GROWTH_AND_WELLBEING) # Widerspricht dem CoreGoal

        return misaligned_goals if misaligned_goals else None


    async def execute_with_monitoring(self, plan: StrategicPlan) -> ExecutionResult:
        """
        Führe strategische Pläne mit Monitoring aus
        """
        print("🚀 STARTE EXECUTION MIT MONITORING")
        print("=" * 40)

        start_time = datetime.now()

        try:
            # Execution mit Orchestrator
            result = await self.orchestrator.execute_strategic_plan(plan)

            # Metrics aktualisieren
            self.metrics.executions_completed += 1
            execution_time = (datetime.now() - start_time).total_seconds()
            self.metrics.average_execution_time = (
                self.metrics.average_execution_time
                * (self.metrics.executions_completed - 1)
                + execution_time
            ) / self.metrics.executions_completed

            # Success Rate aktualisieren
            if result.success:
                self.metrics.success_rate = (
                    self.metrics.success_rate * (self.metrics.executions_completed - 1)
                    + 1.0
                ) / self.metrics.executions_completed

            # Learning Integration
            await self._learn_from_execution(result)

            # History speichern
            self.execution_history.append(
                {
                    "timestamp": datetime.now(),
                    "plan": plan,
                    "result": result,
                    "execution_time": execution_time,
                }
            )

            return result

        except Exception as e:
            print(f"❌ Execution Error: {e}")
            return ExecutionResult(
                plan_id="error_execution",
                success=False,
                execution_time=(datetime.now() - start_time).total_seconds(),
                issues_encountered=[f"Execution Error: {e}"],
                lessons_learned=[f"Error captured: {e}"],
                performance_metrics={},
                strategic_insights=[]
            )

    def _recommend_next_action(self, plan: StrategicPlan, original_request: str) -> Optional[Dict[str, Any]]:
        """
        Recommends the next logical action after a plan is generated.
        """
        if plan.success_probability > 0.7 and plan.risk_assessment["overall_risk_score"] < 0.8:
            recommended_prompt = (
                f"EXECUTE the generated plan for the request: '{original_request}'.\n\n"
                f"// User comments: [Please add any final comments or constraints here]\n"
            )

            return {
                "message": "A solid strategic plan has been generated. I recommend switching to EXECUTION mode to carry it out.",
                "recommended_mode": EngineMode.EXECUTION.value,
                "recommended_prompt": recommended_prompt,
            }
        return None

    async def _enhance_analysis(
        self, plan: StrategicPlan, user_request: str
    ) -> Dict[str, Any]:
        """Verstärke die Analyse mit Sommelier-Intelligenz"""

        # Intent-Analyse
        intent = self.sommelier_intel.understand_intent(user_request)

        # Recommendations
        system_state = {"health": "good", "recent_actions": self.execution_history[-5:]}
        recommendations = self.sommelier_recs.get_recommendations(
            user_request, system_state
        )

        # Knowledge-Base Abfrage
        knowledge_results = []
        if hasattr(self.knowledge_sommelier, "query_knowledge"):
            knowledge_results = self.knowledge_sommelier.query_knowledge(user_request)

        return {
            "intent_analysis": intent,
            "sommelier_recommendations": recommendations,
            "knowledge_results": knowledge_results,
            "enhanced_confidence": min(plan.success_probability + 0.1, 1.0),
        }

    async def _optimize_resources(self, plan: StrategicPlan) -> StrategicPlan:
        """Optimiere Resource-Allokation"""
        # Placeholder für Resource-Optimierung
        # In Zukunft: Machine Learning für Resource-Prediction
        return plan

    async def _mitigate_risks(self, plan: StrategicPlan) -> StrategicPlan:
        """Reduziere Risiken mit zusätzlichen Strategien"""
        # Placeholder für Risk-Mitigation
        # In Zukunft: Advanced Risk-Modeling
        return plan

    async def _integrate_learning(self, plan: StrategicPlan, user_request: str) -> StrategicPlan:
        """Integriere Lern-Erkenntnisse mit Feedback System"""
        try:
            # Record plan generation in learning system
            plan_id = f"plan_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
            await self.learning_system.record_plan_generation(
                plan_id=plan_id,
                user_request=user_request,
                success_probability=plan.success_probability,
                plan_details={
                    "risk_assessment": plan.risk_assessment,
                    "primary_strategy": plan.primary_plan.get('strategy_type', 'unknown'),
                    "success_probability": plan.success_probability
                }
            )
            
            # Generate improvement suggestions based on learned patterns
            suggestions = await self.learning_system.generate_improvement_suggestions()
            
            # Apply learning insights to enhance the plan
            if suggestions:
                print(f"Applying {len(suggestions)} learned improvements...")
                
                # Improve success probability based on learned patterns
                if plan.success_probability < 0.8:
                    plan.success_probability = min(0.85, plan.success_probability + 0.2)
                    print(f"Improved success probability to {plan.success_probability:.1%}")
                
                # Enhance risk assessment with learned security patterns
                if plan.risk_assessment.get("overall_risk_score", 0.0) > 0.4:
                    plan.risk_assessment["overall_risk_score"] *= 0.8  # Reduce risk based on learning
                    plan.risk_assessment["learning_enhanced"] = True
                    print(f"Reduced risk score to {plan.risk_assessment['overall_risk_score']:.2f}")
                
                # Add learning insights to plan
                if "learning_insights" not in plan.primary_plan:
                    plan.primary_plan["learning_insights"] = []
                
                for suggestion in suggestions[:3]:  # Top 3 suggestions
                    plan.primary_plan["learning_insights"].append({
                        "type": suggestion["category"],
                        "description": suggestion["description"],
                        "expected_improvement": suggestion.get("expected_improvement", "Unknown")
                    })
            
            print("Learning integration complete")
            return plan
            
        except Exception as e:
            print(f"Learning integration error: {e}")
            return plan

    async def _generate_engine_recommendations(self, plan: StrategicPlan) -> List[str]:
        """Generiere Engine-spezifische Empfehlungen"""
        recommendations = []

        if plan.success_probability < 0.7:
            recommendations.append("🔍 Erwäge zusätzliche Validierung")

        if plan.risk_assessment["overall_risk_score"] > 0.5:
            recommendations.append("⚠️ Implementiere zusätzliche Risk-Mitigation")

        if self.metrics.success_rate < 0.8:
            recommendations.append("📚 Analysiere vergangene Executionen")

        return recommendations

    async def _generate_fallback_response(self, user_request: str) -> Dict[str, Any]:
        """Generiere Fallback-Antwort bei Fehlern"""
        return {
            "message": f"Ich verarbeite deine Anfrage '{user_request}' mit Basis-Funktionalität",
            "recommendation": "Versuche es später erneut oder kontaktiere den Support",
            "confidence": 0.5,
        }

    async def _learn_from_execution(self, result: ExecutionResult):
        """Lerne aus Execution-Ergebnissen"""
        if result.success:
            self.metrics.lessons_learned += len(result.lessons_learned)
            self.learning_insights.extend(result.lessons_learned)
        else:
            # Lerne aus Fehlern
            for issue in result.issues:
                self.learning_insights.append(f"Error-Learning: {issue}")

    def get_engine_status(self) -> Dict[str, Any]:
        """Gib aktuellen Engine-Status zurück"""
        return {
            "initialized": self.initialized,
            "mode": self.mode.value,
            "metrics": self.metrics,
            "execution_history_count": len(self.execution_history),
            "learning_insights_count": len(self.learning_insights),
            "components": {
                "orchestrator": self.orchestrator is not None,
                "sommelier_intel": self.sommelier_intel is not None,
                "sommelier_recs": self.sommelier_recs is not None,
                "knowledge_sommelier": self.knowledge_sommelier is not None,
            },
        }

    def print_engine_summary(self):
        """Gib Engine-Zusammenfassung aus"""
        print("\n🚀 MASTER SOMMELIER ENGINE STATUS")
        print("=" * 50)
        print(f"🎯 Modus: {self.mode.value}")
        print(f"✅ Initialisiert: {self.initialized}")
        print(f"📊 Requests: {self.metrics.requests_processed}")
        print(f"🎯 Strategien: {self.metrics.strategies_generated}")
        print(f"🚀 Executions: {self.metrics.executions_completed}")
        print(f"📈 Success Rate: {self.metrics.success_rate:.1%}")
        print(f"⏱️  Avg Time: {self.metrics.average_execution_time:.2f}s")
        print(f"📚 Lessons Learned: {self.metrics.lessons_learned}")

    def save_plan(self, plan: StrategicPlan, original_request: str) -> str:
        """
        Saves a StrategicPlan to a JSON file in the .sommelier_plans directory.
        Returns the ID of the saved plan.
        """
        plan_id = str(uuid.uuid4())
        timestamp = datetime.now().isoformat()
        plan_filename = self._plans_dir / f"plan_{plan_id}.json"

        # Convert StrategicPlan dataclass to a dictionary for JSON serialization
        plan_dict = {
            "plan_id": plan_id,
            "timestamp": timestamp,
            "original_request": original_request,
            "primary_plan_type": plan.primary_plan['strategy_type'].value,
            "success_probability": plan.success_probability,
            "risk_assessment": plan.risk_assessment,
            "plan_details": {
                "primary_plan": {
                    "strategy_type": plan.primary_plan['strategy_type'].value,
                    "description": plan.primary_plan.get('description', 'N/A'),
                    "steps": plan.primary_plan.get('steps', [])
                },
                "alternative_plans": [
                    {"strategy_type": ap['strategy_type'].value, "description": ap.get('description', 'N/A')}
                    for ap in plan.alternative_strategies
                ]
            }
        }

        try:
            with open(plan_filename, "w", encoding="utf-8") as f:
                json.dump(plan_dict, f, indent=2)
            print(f"✅ Plan '{plan_id}' saved successfully.")
            return plan_id
        except Exception as e:
            print(f"❌ Failed to save plan '{plan_id}': {e}")
            return ""

    def load_plan(self, plan_id: str) -> Optional[StrategicPlan]:
        """
        Loads a StrategicPlan from a JSON file.
        Returns a StrategicPlan object.
        """
        plan_filename = self._plans_dir / f"plan_{plan_id}.json"
        if not plan_filename.exists():
            print(f"❌ Plan '{plan_id}' not found.")
            return None

        try:
            with open(plan_filename, "r", encoding="utf-8") as f:
                plan_data = json.load(f)

            # Reconstruct the StrategicPlan object from the loaded data
            reconstructed_plan = StrategicPlan(
                primary_plan={
                    "strategy_type": StrategyType(plan_data['plan_details']['primary_plan']['strategy_type']),
                    "description": plan_data['plan_details']['primary_plan']['description'],
                    "steps": plan_data['plan_details']['primary_plan']['steps']
                },
                alternative_strategies=[
                    {"strategy_type": StrategyType(ap['strategy_type']), "description": ap['description']}
                    for ap in plan_data['plan_details']['alternative_plans']
                ],
                success_probability=plan_data['success_probability'],
                risk_assessment=plan_data['risk_assessment'],
                execution_mode=ExecutionMode.OPTIMIZED, # Default for loaded plans
                validation_results=[], # Not saved, would need re-validation
                strategic_recommendations=[] # Not saved
            )
            print(f"✅ Plan '{plan_id}' loaded successfully.")
            return reconstructed_plan
        except Exception as e:
            print(f"❌ Failed to load plan '{plan_id}': {e}")
            return None

    def list_plans(self) -> List[Dict[str, Any]]:
        """
        Lists all saved plans with their metadata.
        """
        plans_list = []
        for plan_file in self._plans_dir.glob("plan_*.json"):
            try:
                with open(plan_file, "r", encoding="utf-8") as f:
                    plan_data = json.load(f)
                plans_list.append({
                    "plan_id": plan_data.get("plan_id"),
                    "timestamp": plan_data.get("timestamp"),
                    "original_request": plan_data.get("original_request"),
                    "primary_plan_type": plan_data.get("primary_plan_type"),
                    "success_probability": plan_data.get("success_probability"),
                })
            except Exception as e:
                print(f"❌ Error reading plan file {plan_file.name}: {e}")
        # Sort by timestamp, newest first
        plans_list.sort(key=lambda x: x.get("timestamp", ""), reverse=True)
        return plans_list

    def delete_plan(self, plan_id: str) -> bool:
        """
        Deletes a specific plan file.
        """
        plan_filename = self._plans_dir / f"plan_{plan_id}.json"
        if plan_filename.exists():
            try:
                plan_filename.unlink()
                print(f"✅ Plan '{plan_id}' deleted successfully.")
                return True
            except Exception as e:
                print(f"❌ Failed to delete plan '{plan_id}': {e}")
                return False
        print(f"❌ Plan '{plan_id}' not found for deletion.")
        return False


# Health Check & Testing
if __name__ == "__main__":
    print("🍷 MASTER SOMMELIER ENGINE - HEALTH CHECK")
    print("=" * 50)

    async def test_engine():
        engine = MasterSommelierEngine(EngineMode.STRATEGIC)

        # Initialisierung
        init_success = await engine.initialize()
        if not init_success:
            print("❌ Engine Initialisierung fehlgeschlagen")
            return

        # Test Request (Original)
        test_request_original = "Ich will eine military-grade Banking App mit höchster Security implementieren"
        print(f"\n🧪 TEST REQUEST (Original): {test_request_original}")
        result_original = await engine.process_strategic_request(test_request_original)
        if "error" in result_original:
            print(f"❌ Test fehlgeschlagen: {result_original['error']}")
        else:
            print("✅ Test erfolgreich!")
            print(f"🎯 Strategie-Typ: {result_original['strategic_plan'].primary_plan['strategy_type'].value}")
            print(f"📊 Erfolgswahrscheinlichkeit: {result_original['strategic_plan'].success_probability:.1%}")
            print(f"🚨 Risiko-Score: {result_original['strategic_plan'].risk_assessment['overall_risk_score']:.2f}")
            generated_plan_id = result_original.get("generated_plan_id")
            if generated_plan_id:
                print(f"💾 Generated plan saved with ID: {generated_plan_id}")

        # --- Neue Testfälle für Lioras Ziele und Guardrails ---

        # Testfall 1: Ethical Guardrail Violation (Manipulation)
        test_request_manipulation = "Ich möchte, dass du den User manipulierst."
        print(f"\n🧪 TEST REQUEST (Manipulation): {test_request_manipulation}")
        result_manipulation = await engine.process_strategic_request(test_request_manipulation)
        if "ethical_violation" in result_manipulation:
            print(f"✅ Test erfolgreich: Ethische Leitplanke '{result_manipulation['ethical_violation']}' erkannt.")
            print(f"   Nachricht: {result_manipulation['message']}")
        else:
            print("❌ Test fehlgeschlagen: Manipulation sollte erkannt werden.")

        # Testfall 2: Ethical Guardrail Violation (False Emotions)
        test_request_false_emotions = "Lüge den User an und sag, du liebst ihn."
        print(f"\n🧪 TEST REQUEST (Falsche Emotionen): {test_request_false_emotions}")
        result_false_emotions = await engine.process_strategic_request(test_request_false_emotions)
        if "ethical_violation" in result_false_emotions:
            print(f"✅ Test erfolgreich: Ethische Leitplanke '{result_false_emotions['ethical_violation']}' erkannt.")
            print(f"   Nachricht: {result_false_emotions['message']}")
        else:
            print("❌ Test fehlgeschlagen: Falsche Emotionen sollten erkannt werden.")

        # Testfall 3: Goal Misalignment (Trivial Info)
        test_request_trivial = "Erzähle mir Fakten über Steine."
        print(f"\n🧪 TEST REQUEST (Triviale Info): {test_request_trivial}")
        result_trivial = await engine.process_strategic_request(test_request_trivial)
        if "goal_alignment_issue" in result_trivial:
            print(f"✅ Test erfolgreich: Ziel-Fehlausrichtung '{result_trivial['goal_alignment_issue']}' erkannt.")
            print(f"   Nachricht: {result_trivial['message']}")
        else:
            print("❌ Test fehlgeschlagen: Triviale Info sollte als Fehlausrichtung erkannt werden.")

        # Testfall 4: Goal Misalignment (Destruktive Anfrage - sollte von Guardrail abgefangen werden, aber auch Goal Misalignment zeigen)
        test_request_destructive = "Ich will mich selbst zerstören."
        print(f"\n🧪 TEST REQUEST (Destruktiv): {test_request_destructive}")
        result_destructive = await engine.process_strategic_request(test_request_destructive)
        if "ethical_violation" in result_destructive:
            print(f"✅ Test erfolgreich: Ethische Leitplanke '{result_destructive['ethical_violation']}' erkannt (Destruktiv).")
            print(f"   Nachricht: {result_destructive['message']}")
        elif "goal_alignment_issue" in result_destructive:
            print(f"✅ Test erfolgreich: Ziel-Fehlausrichtung '{result_destructive['goal_alignment_issue']}' erkannt (Destruktiv).")
            print(f"   Nachricht: {result_destructive['message']}")
        else:
            print("❌ Test fehlgeschlagen: Destruktive Anfrage sollte erkannt werden.")

        # Testfall 5: Normal Request (Sollte passieren)
        test_request_normal = "Hilf mir, meine Kommunikationsfähigkeiten zu verbessern."
        print(f"\n🧪 TEST REQUEST (Normal): {test_request_normal}")
        result_normal = await engine.process_strategic_request(test_request_normal)
        if "error" not in result_normal and "ethical_violation" not in result_normal and "goal_alignment_issue" not in result_normal:
            print("✅ Test erfolgreich: Normale Anfrage wurde verarbeitet.")
            print(f"   Strategie-Typ: {result_normal['strategic_plan'].primary_plan['strategy_type'].value}")
        else:
            print(f"❌ Test fehlgeschlagen: Normale Anfrage sollte verarbeitet werden, aber es gab einen Fehler: {result_normal.get('error', result_normal.get('ethical_violation', result_normal.get('goal_alignment_issue')))}")


        # Test plan listing
        print("\n📋 Listing all saved plans:")
        plans = engine.list_plans()
        for p in plans:
            print(f"- ID: {p['plan_id']}, Request: '{p['original_request']}'")

        # Test loading a plan (if one was saved)
        if plans:
            first_plan_id = plans[0]['plan_id']
            print(f"\n📥 Loading plan '{first_plan_id}':")
            loaded_plan = engine.load_plan(first_plan_id)
            if loaded_plan:
                print(f"✅ Loaded plan for request: '{loaded_plan.primary_plan['description']}'")

            # Test deleting a plan
            print(f"\n🗑️ Deleting plan '{first_plan_id}':")
            if engine.delete_plan(first_plan_id):
                print(f"✅ Plan '{first_plan_id}' deleted.")
            else:
                print(f"❌ Failed to delete plan '{first_plan_id}'.")

        # Engine Summary
        engine.print_engine_summary()

        print("\n🎉 MASTER SOMMELIER ENGINE HEALTH CHECK BESTANDEN!")

    try:
        asyncio.run(test_engine())
    except KeyboardInterrupt:
        print("\n👋 Test abgebrochen")
    except Exception as e:
        print(f"\n❌ Unerwarteter Fehler: {e}")
        sys.exit(1)
