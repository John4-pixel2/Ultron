"""
Action Pipeline - Planning, Validation und Execution von Actions
"""

import sys
import asyncio
from pathlib import Path
from typing import Dict, Any, List, Optional
from datetime import datetime
from enum import Enum

PROJECT_ROOT = Path(__file__).parent.parent.resolve()
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

try:
    from src.ai.master_sommelier_orchestrator import MasterSommelierOrchestrator
    from src.ai.consult_workflow import ConsultWorkflow
    MASTER_SOMMELIER_AVAILABLE = True
    CONSULT_WORKFLOW_AVAILABLE = True
except ImportError as e:
    print(f"⚠️ Master Sommelier nicht verfügbar: {e}")
    MASTER_SOMMELIER_AVAILABLE = False
    CONSULT_WORKFLOW_AVAILABLE = False


class ExecutionStatus(Enum):
    """Execution Status"""
    PENDING = "pending"
    PLANNED = "planned"
    VALIDATED = "validated"
    APPROVED = "approved"
    EXECUTING = "executing"
    COMPLETED = "completed"
    FAILED = "failed"
    BLOCKED = "blocked"


class ActionPipeline:
    """
    Action Pipeline für Planning, Validation und Execution
    """
    
    def __init__(self):
        if MASTER_SOMMELIER_AVAILABLE:
            self.master_sommelier = MasterSommelierOrchestrator()
            print("✅ Action Pipeline mit Master Sommelier Integration")
        else:
            self.master_sommelier = None
            print("⚠️ Action Pipeline im Standalone-Modus")
        
        if CONSULT_WORKFLOW_AVAILABLE:
            self.consult_workflow = ConsultWorkflow()
            print("✅ Action Pipeline mit Consult Workflow Integration")
        else:
            self.consult_workflow = None
            print("⚠️ Consult Workflow nicht verfügbar")
        
        self.execution_history = []
    
    async def execute(
        self,
        user_request: str,
        classification: Dict[str, Any],
        context: Dict[str, Any],
        rule_check: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Führe komplette Action Pipeline aus
        
        Args:
            user_request: User Request
            classification: Request Classification
            context: Memory Context
            rule_check: Rule Check Ergebnis
            
        Returns:
            Dict mit Execution Ergebnis
        """
        # Step 1: Action Planning
        print("   📋 Action Planning...")
        action_plan = await self._plan_actions(user_request, classification, context)
        
        # Step 2: Action Validation
        print("   🛡️ Action Validation...")
        validation_result = self._validate_actions(action_plan, rule_check)
        
        if not validation_result["valid"]:
            print(f"   ❌ Action Validation fehlgeschlagen: {validation_result['reason']}")
            return {
                "success": False,
                "status": ExecutionStatus.BLOCKED.value,
                "reason": validation_result["reason"],
                "action_plan": action_plan
            }
        
        # Step 3: Human Approval Check
        print("   👤 Human Approval Check...")
        approval_result = self._check_human_approval(rule_check, action_plan)
        
        if not approval_result["approved"]:
            print(f"   ⏸️ Action erfordert Human Approval")
            return {
                "success": False,
                "status": ExecutionStatus.PENDING.value,
                "requires_human_approval": True,
                "action_plan": action_plan,
                "approval_info": approval_result
            }
        
        # Step 4: Action Execution
        print("   ⚡ Action Execution...")
        execution_result = await self._execute_actions(action_plan, classification)
        
        # Step 5: Log Execution
        self._log_execution(user_request, action_plan, execution_result)
        
        return {
            "success": execution_result["success"],
            "status": execution_result["status"],
            "action_plan": action_plan,
            "execution_result": execution_result,
            "execution_time": execution_result.get("execution_time", 0)
        }
    
    async def _plan_actions(
        self,
        user_request: str,
        classification: Dict[str, Any],
        context: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Plane Actions basierend auf Request und Kontext"""
        # Entscheidungsfragen → Consult Workflow
        if classification.get("type") == "decision" and CONSULT_WORKFLOW_AVAILABLE:
            print("   📋 Delegiere an Consult Workflow für Entscheidungsfrage")
            try:
                # Mappe User Request zu einer der 8 Entscheidungsfragen
                question_id = self._map_to_decision_question(user_request)
                if question_id:
                    decision_result = await self.consult_workflow.consult_question(question_id)
                    return {
                        "type": "decision",
                        "decision_result": decision_result,
                        "actions": self._generate_decision_actions(decision_result),
                        "estimated_duration": "1 hour",
                        "resources": {"estimated_hours": 1, "required_skills": ["analysis"]}
                    }
                else:
                    print("   ⚠️ Keine passende Entscheidungsfrage gefunden, nutze Standard-Planung")
            except Exception as e:
                print(f"   ⚠️ Consult Workflow Fehler: {e}, nutze Standard-Planung")
        
        # Strategische Requests → Master Sommelier
        if classification.get("type") == "strategic" and MASTER_SOMMELIER_AVAILABLE:
            print("   🍷 Delegiere an Master Sommelier für strategische Planung")
            try:
                strategic_plan = await self.master_sommelier.process_user_request(user_request)
                return {
                    "type": "strategic",
                    "strategic_plan": strategic_plan,
                    "actions": self._extract_actions_from_plan(strategic_plan),
                    "estimated_duration": self._estimate_duration(strategic_plan),
                    "resources": self._estimate_resources(strategic_plan)
                }
            except Exception as e:
                print(f"   ⚠️ Master Sommelier Fehler: {e}, nutze Standard-Planung")
        
        # Standard Action Planning
        return {
            "type": "standard",
            "actions": self._generate_standard_actions(user_request, classification),
            "estimated_duration": self._estimate_standard_duration(classification),
            "resources": self._estimate_standard_resources(classification)
        }
    
    def _extract_actions_from_plan(self, strategic_plan) -> List[Dict[str, Any]]:
        """Extrahiere Actions aus Master Sommelier Plan"""
        actions = []
        
        # Aus primärer Strategie
        primary_actions = strategic_plan.primary_plan.get("actions", [])
        for action in primary_actions:
            actions.append({
                "step": len(actions) + 1,
                "action": action.get("action", str(action)),
                "priority": action.get("priority", "Medium"),
                "source": "primary_strategy"
            })
        
        # Aus alternativen Strategien (falls nötig)
        if len(actions) == 0:
            for alt in strategic_plan.alternative_strategies:
                alt_actions = alt.get("actions", [])
                for action in alt_actions:
                    actions.append({
                        "step": len(actions) + 1,
                        "action": action.get("action", str(action)),
                        "priority": action.get("priority", "Medium"),
                        "source": f"alternative_{alt['strategy_type'].value}"
                    })
        
        return actions
    
    def _generate_standard_actions(
        self,
        user_request: str,
        classification: Dict[str, Any]
    ) -> List[Dict[str, Any]]:
        """Generiere Standard Actions für operative Requests"""
        actions = []
        
        # Basierend auf Request-Typ
        if classification.get("type") == "operational":
            actions.append({
                "step": 1,
                "action": "Analyze Request Requirements",
                "priority": "High",
                "estimated_time": "5min"
            })
            actions.append({
                "step": 2,
                "action": "Implement Solution",
                "priority": "High",
                "estimated_time": "30min"
            })
            actions.append({
                "step": 3,
                "action": "Test Implementation",
                "priority": "Medium",
                "estimated_time": "10min"
            })
            actions.append({
                "step": 4,
                "action": "Deploy Changes",
                "priority": "Medium",
                "estimated_time": "5min"
            })
        
        return actions
    
    def _map_to_decision_question(self, user_request: str) -> Optional[int]:
        """Mappe User Request zu einer der 8 Entscheidungsfragen"""
        request_lower = user_request.lower()
        
        # Architecture-Entscheidungen
        if any(kw in request_lower for kw in ["microservices", "monolith", "architektur", "architecture"]):
            return 7  # Unified Orchestrator
        
        # Zeitplan-Entscheidungen
        if any(kw in request_lower for kw in ["zeit", "wochen", "timeline", "implementierung"]):
            return 1  # Implementierungs-Zeitraum
        
        # Entry Point-Entscheidungen
        if any(kw in request_lower for kw in ["entry point", "consult", "routing"]):
            return 2  # Entry Point Strategie
        
        # Automatisierungs-Entscheidungen
        if any(kw in request_lower for kw in ["automatisierung", "scheduling", "cron"]):
            return 3  # Automatisierungs-Zeiten
        
        # Governance-Entscheidungen
        if any(kw in request_lower for kw in ["rule", "enforcement", "governance"]):
            return 5  # Rule Enforcement
        
        # Human Supervision-Entscheidungen
        if any(kw in request_lower for kw in ["human", "supervision", "approval"]):
            return 6  # Human Supervision
        
        # Default: Keine direkte Zuordnung
        return None
    
    def _generate_decision_actions(self, decision_result: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Generiere Actions basierend auf Entscheidungsresult"""
        actions = []
        
        # Action 1: Review Decision
        actions.append({
            "step": 1,
            "action": "Review Agent Recommendations",
            "priority": "High",
            "estimated_time": "10min"
        })
        
        # Action 2: Document Decision
        actions.append({
            "step": 2,
            "action": "Document Decision with Trust Score",
            "priority": "High",
            "estimated_time": "5min"
        })
        
        # Action 3: Implement Decision
        if decision_result.get("trust_report", {}).get("trust_score", 0) > 0.8:
            actions.append({
                "step": 3,
                "action": "Implement Recommended Decision",
                "priority": "High",
                "estimated_time": "30min"
            })
        else:
            actions.append({
                "step": 3,
                "action": "Request Additional Analysis",
                "priority": "Medium",
                "estimated_time": "15min"
            })
        
        return actions
    
    def _estimate_duration(self, strategic_plan) -> str:
        """Schätze Dauer basierend auf strategischem Plan"""
        timeline = strategic_plan.primary_plan.get("timeline", {})
        total_days = timeline.get("total_duration_days", 1)
        return f"{total_days} days"
    
    def _estimate_standard_duration(self, classification: Dict[str, Any]) -> str:
        """Schätze Standard-Dauer"""
        complexity = classification.get("complexity", "medium")
        if complexity == "low":
            return "30min"
        elif complexity == "medium":
            return "2 hours"
        else:
            return "1 day"
    
    def _estimate_resources(self, strategic_plan) -> Dict[str, Any]:
        """Schätze Ressourcen basierend auf strategischem Plan"""
        return strategic_plan.primary_plan.get("resource_plan", {
            "estimated_hours": 4,
            "required_skills": ["development"]
        })
    
    def _estimate_standard_resources(self, classification: Dict[str, Any]) -> Dict[str, Any]:
        """Schätze Standard-Ressourcen"""
        complexity = classification.get("complexity", "medium")
        if complexity == "low":
            return {"estimated_hours": 1, "required_skills": ["development"]}
        elif complexity == "medium":
            return {"estimated_hours": 4, "required_skills": ["development", "testing"]}
        else:
            return {"estimated_hours": 8, "required_skills": ["development", "testing", "review"]}
    
    def _validate_actions(
        self,
        action_plan: Dict[str, Any],
        rule_check: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Validiere Actions gegen Rules"""
        # Rule Compliance Check
        if not rule_check.get("compliant"):
            return {
                "valid": False,
                "reason": f"Rule violations: {rule_check['violations']}"
            }
        
        # Action Plan Validation
        actions = action_plan.get("actions", [])
        if not actions:
            return {
                "valid": False,
                "reason": "No actions defined"
            }
        
        # Resource Validation
        resources = action_plan.get("resources", {})
        if not resources:
            return {
                "valid": False,
                "reason": "No resources estimated"
            }
        
        return {
            "valid": True,
            "actions_count": len(actions),
            "estimated_duration": action_plan.get("estimated_duration")
        }
    
    def _check_human_approval(
        self,
        rule_check: Dict[str, Any],
        action_plan: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Prüfe ob Human Approval erforderlich ist"""
        thresholds = rule_check.get("thresholds", {})
        
        if thresholds.get("requires_human_approval"):
            return {
                "approved": False,
                "reason": "Critical risk level requires human approval",
                "risk_level": rule_check.get("risk_level")
            }
        
        return {
            "approved": True,
            "reason": "Auto-approval based on risk assessment"
        }
    
    async def _execute_actions(
        self,
        action_plan: Dict[str, Any],
        classification: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Führe Actions aus"""
        start_time = datetime.now()
        actions = action_plan.get("actions", [])
        
        try:
            # Simuliere Action Execution
            for i, action in enumerate(actions, 1):
                print(f"   ⚡ Step {i}/{len(actions)}: {action.get('action', 'Unknown')}")
                await asyncio.sleep(0.1)  # Simulate execution time
            
            execution_time = (datetime.now() - start_time).total_seconds()
            
            return {
                "success": True,
                "status": ExecutionStatus.COMPLETED.value,
                "actions_executed": len(actions),
                "execution_time": execution_time
            }
            
        except Exception as e:
            execution_time = (datetime.now() - start_time).total_seconds()
            return {
                "success": False,
                "status": ExecutionStatus.FAILED.value,
                "error": str(e),
                "execution_time": execution_time
            }
    
    def _log_execution(
        self,
        user_request: str,
        action_plan: Dict[str, Any],
        execution_result: Dict[str, Any]
    ):
        """Logge Execution für Audit Trail"""
        log_entry = {
            "timestamp": datetime.now().isoformat(),
            "request": user_request[:100],
            "action_type": action_plan.get("type"),
            "actions_count": len(action_plan.get("actions", [])),
            "success": execution_result.get("success"),
            "status": execution_result.get("status"),
            "execution_time": execution_result.get("execution_time", 0)
        }
        
        self.execution_history.append(log_entry)
    
    def get_execution_history(self, limit: int = 50) -> List[Dict]:
        """Gibt Execution History zurück"""
        return self.execution_history[-limit:]
