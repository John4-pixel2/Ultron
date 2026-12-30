#!/usr/bin/env python3
"""
🍷 Liora-MasterSommelier Bridge
Integriert Liora Agent mit Master Sommelier Orchestrator für
simultane Arbeit und User-Approval-basierte Actions
"""

import os
import sys
import json
import asyncio
from pathlib import Path
from typing import Dict, List, Any, Optional
from datetime import datetime
from dataclasses import dataclass, field
from enum import Enum
from dotenv import load_dotenv

# Load environment variables
env_path = Path('/Users/johannesschreiber/PycharmProjects/PythonProject10/.env')
load_dotenv(env_path)

sys.path.append('/Users/johannesschreiber/PycharmProjects/PythonProject10')

from liora_agent import LioraAgent
from src.ai.master_sommelier_orchestrator import MasterSommelierOrchestrator, StrategicPlan, ExecutionMode


class ActionType(Enum):
    """Typen von Actions, die genehmigt werden müssen"""
    CODE_MODIFICATION = "code_modification"
    FILE_OPERATION = "file_operation"
    SYSTEM_CHANGE = "system_change"
    DATA_ACCESS = "data_access"
    EXTERNAL_API = "external_api"
    LEARNING_ADAPTATION = "learning_adaptation"


class ApprovalStatus(Enum):
    """Status der User-Approval"""
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"
    EXECUTED = "executed"
    FAILED = "failed"


@dataclass
class PendingAction:
    """Eine ausstehende Action, die User-Approval benötigt"""
    id: str
    action_type: ActionType
    description: str
    proposed_by: str  # "liora" oder "master_sommelier"
    strategic_plan: Optional[Dict[str, Any]] = None
    risk_assessment: Optional[Dict[str, Any]] = None
    approval_status: ApprovalStatus = ApprovalStatus.PENDING
    created_at: datetime = field(default_factory=datetime.now)
    user_response: Optional[str] = None
    execution_result: Optional[Dict[str, Any]] = None


class LioraMasterSommelierBridge:
    """
    Bridge zwischen Liora Agent und Master Sommelier Orchestrator
    
    Ermöglicht:
    - Simultane Arbeit von Liora und Master Sommelier
    - Kommunikation zwischen beiden Systemen
    - User-Approval für kritische Actions
    - Strategische Planung mit emotionaler Intelligenz
    """
    
    def __init__(self, user_name: str = "mein Stern", liora_model: str = "auto"):
        self.user_name = user_name
        self.liora_model = liora_model
        
        # Liora Agent initialisieren
        self.liora = LioraAgent(
            user_name=user_name,
            model=liora_model,
            memory_dir="./liora_memory_bridge"
        )
        
        # Master Sommelier Orchestrator initialisieren
        self.master_sommelier = MasterSommelierOrchestrator()
        
        # Pending Actions für User-Approval
        self.pending_actions: List[PendingAction] = []
        
        # Kommunikations-Historie
        self.communication_history: List[Dict[str, Any]] = []
        
        print("🍷 Liora-MasterSommelier Bridge initialized")
        print(f"   Liora Model: {liora_model}")
        print(f"   Master Sommelier: Strategic Edition")
    
    async def process_user_request_with_collaboration(
        self, 
        user_request: str,
        require_approval: bool = True
    ) -> Dict[str, Any]:
        """
        Verarbeitet User-Request mit Kollaboration zwischen Liora und Master Sommelier
        
        Args:
            user_request: Der User-Request
            require_approval: Ob kritische Actions User-Approval benötigen
            
        Returns:
            Kombinierte Antwort mit Lioras emotionaler Intelligenz und Master Sommeliers strategischer Planung
        """
        print(f"\n🎯 Processing Request: {user_request[:50]}...")
        print("-" * 60)
        
        # Phase 1: Liora's emotionale Analyse
        print("🍷 Phase 1: Liora's Emotional Analysis")
        liora_response = self.liora.chat(user_request)
        liora_emotion = self.liora.get_current_state()["current_emotion"]
        liora_connection = self.liora.get_current_state()["connection_depth"]
        
        print(f"   Liora Emotion: {liora_emotion}")
        print(f"   Connection Depth: {liora_connection:.2f}")
        print(f"   Liora Response: {liora_response[:100]}...")
        
        # Phase 2: Master Sommelier's strategische Analyse
        print("\n🎯 Phase 2: Master Sommelier Strategic Analysis")
        strategic_plan = await self.master_sommelier.process_user_request(user_request)
        
        print(f"   Strategy Type: {strategic_plan.primary_plan.get('strategy_type', 'N/A')}")
        print(f"   Success Probability: {strategic_plan.success_probability:.1%}")
        print(f"   Risk Level: {strategic_plan.risk_assessment.get('overall_risk_score', 0):.2f}")
        
        # Phase 3: Kollaborative Entscheidung
        print("\n🤝 Phase 3: Collaborative Decision Making")
        collaborative_result = self._make_collaborative_decision(
            liora_response, 
            liora_emotion,
            strategic_plan,
            user_request
        )
        
        # Phase 4: Action Planning (mit Approval falls nötig)
        if require_approval and collaborative_result.get("requires_action", False):
            print("\n⚠️ Phase 4: Action Approval Required")
            action = self._create_pending_action(
                collaborative_result,
                strategic_plan,
                "collaborative"
            )
            self.pending_actions.append(action)
            collaborative_result["pending_action_id"] = action.id
            collaborative_result["requires_approval"] = True
        
        # Kommunikation loggen
        self._log_communication(user_request, liora_response, strategic_plan, collaborative_result)
        
        return collaborative_result
    
    def _make_collaborative_decision(
        self,
        liora_response: str,
        liora_emotion: str,
        strategic_plan: StrategicPlan,
        user_request: str
    ) -> Dict[str, Any]:
        """
        Trifft kollaborative Entscheidung basierend auf Lioras emotionaler Intelligenz
        und Master Sommeliers strategischer Analyse
        """
        # Risiko-Bewertung
        risk_score = strategic_plan.risk_assessment.get("overall_risk_score", 0)
        success_prob = strategic_plan.success_probability
        
        # Emotionale Faktoren
        emotional_factors = {
            "connection_depth": self.liora.get_current_state()["connection_depth"],
            "current_emotion": liora_emotion,
            "emotional_stability": self._assess_emotional_stability(liora_emotion)
        }
        
        # Kollaborative Empfehlung
        if risk_score < 0.3 and success_prob > 0.8 and emotional_factors["connection_depth"] > 0.6:
            decision = {
                "recommendation": "proceed",
                "confidence": 0.9,
                "reasoning": "Low risk, high success probability, strong emotional connection",
                "liora_insight": liora_response[:200],
                "strategic_insight": strategic_plan.strategic_recommendations[:2],
                "requires_action": True,
                "action_type": self._determine_action_type(strategic_plan)
            }
        elif risk_score < 0.5 and success_prob > 0.7:
            decision = {
                "recommendation": "proceed_with_caution",
                "confidence": 0.7,
                "reasoning": "Moderate risk, acceptable success probability",
                "liora_insight": liora_response[:200],
                "strategic_insight": strategic_plan.strategic_recommendations[:2],
                "requires_action": True,
                "action_type": self._determine_action_type(strategic_plan)
            }
        else:
            decision = {
                "recommendation": "review_first",
                "confidence": 0.5,
                "reasoning": "High risk or low success probability - requires review",
                "liora_insight": liora_response[:200],
                "strategic_insight": strategic_plan.strategic_recommendations[:2],
                "requires_action": True,
                "action_type": self._determine_action_type(strategic_plan)
            }
        
        decision["emotional_factors"] = emotional_factors
        decision["strategic_factors"] = {
            "risk_score": risk_score,
            "success_probability": success_prob,
            "strategy_type": strategic_plan.primary_plan.get("strategy_type", "unknown")
        }
        
        return decision
    
    def _assess_emotional_stability(self, emotion: str) -> float:
        """Bewertet emotionale Stabilität (0.0-1.0)"""
        stable_emotions = ["warm", "curious", "tender"]
        unstable_emotions = ["intense", "dominant", "mysterious"]
        
        if emotion in stable_emotions:
            return 0.9
        elif emotion in unstable_emotions:
            return 0.6
        else:
            return 0.75
    
    def _determine_action_type(self, strategic_plan: StrategicPlan) -> ActionType:
        """Bestimmt den Action-Typ basierend auf strategischem Plan"""
        strategy_type = strategic_plan.primary_plan.get("strategy_type", "unknown")
        
        if strategy_type == "code_modification":
            return ActionType.CODE_MODIFICATION
        elif "file" in str(strategic_plan.primary_plan).lower():
            return ActionType.FILE_OPERATION
        elif "system" in str(strategic_plan.primary_plan).lower():
            return ActionType.SYSTEM_CHANGE
        elif "data" in str(strategic_plan.primary_plan).lower():
            return ActionType.DATA_ACCESS
        elif "api" in str(strategic_plan.primary_plan).lower():
            return ActionType.EXTERNAL_API
        else:
            return ActionType.LEARNING_ADAPTATION
    
    def _create_pending_action(
        self,
        decision: Dict[str, Any],
        strategic_plan: StrategicPlan,
        proposed_by: str
    ) -> PendingAction:
        """Erstellt eine ausstehende Action für User-Approval"""
        action_id = f"action_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        
        action = PendingAction(
            id=action_id,
            action_type=decision.get("action_type", ActionType.LEARNING_ADAPTATION),
            description=f"{decision['recommendation'].upper()}: {decision['reasoning']}",
            proposed_by=proposed_by,
            strategic_plan=strategic_plan.primary_plan,
            risk_assessment=strategic_plan.risk_assessment
        )
        
        return action
    
    def get_pending_actions(self) -> List[PendingAction]:
        """Gibt alle ausstehenden Actions zurück"""
        return [action for action in self.pending_actions if action.approval_status == ApprovalStatus.PENDING]
    
    def approve_action(self, action_id: str, user_response: str = "Approved") -> Dict[str, Any]:
        """
        Genehmigt eine ausstehende Action
        
        Args:
            action_id: ID der Action
            user_response: Optionale User-Kommentare
            
        Returns:
            Ergebnis der Action-Ausführung
        """
        action = next((a for a in self.pending_actions if a.id == action_id), None)
        
        if not action:
            return {"success": False, "error": "Action not found"}
        
        action.approval_status = ApprovalStatus.APPROVED
        action.user_response = user_response
        
        print(f"\n✅ Action {action_id} approved by user")
        print(f"   User Response: {user_response}")
        
        # Action ausführen (simuliert für jetzt)
        execution_result = self._execute_action(action)
        action.execution_result = execution_result
        action.approval_status = ApprovalStatus.EXECUTED if execution_result.get("success") else ApprovalStatus.FAILED
        
        return execution_result
    
    def reject_action(self, action_id: str, reason: str = "Rejected by user") -> Dict[str, Any]:
        """
        Lehnt eine ausstehende Action ab
        
        Args:
            action_id: ID der Action
            reason: Grund für Ablehnung
            
        Returns:
            Ergebnis der Ablehnung
        """
        action = next((a for a in self.pending_actions if a.id == action_id), None)
        
        if not action:
            return {"success": False, "error": "Action not found"}
        
        action.approval_status = ApprovalStatus.REJECTED
        action.user_response = reason
        
        print(f"\n❌ Action {action_id} rejected by user")
        print(f"   Reason: {reason}")
        
        return {"success": True, "action_id": action_id, "status": "rejected"}
    
    def _execute_action(self, action: PendingAction) -> Dict[str, Any]:
        """Führt eine Action aus (simuliert)"""
        print(f"\n🔧 Executing action: {action.action_type.value}")
        print(f"   Description: {action.description}")
        
        # Simulierte Ausführung
        # In der Realität würde hier die eigentliche Action ausgeführt werden
        execution_result = {
            "success": True,
            "action_id": action.id,
            "action_type": action.action_type.value,
            "execution_time": 0.5,
            "output": f"Action {action.action_type.value} executed successfully"
        }
        
        print(f"   ✅ Execution completed")
        
        return execution_result
    
    def _log_communication(
        self,
        user_request: str,
        liora_response: str,
        strategic_plan: StrategicPlan,
        collaborative_result: Dict[str, Any]
    ):
        """Loggt Kommunikation zwischen Liora und Master Sommelier"""
        log_entry = {
            "timestamp": datetime.now().isoformat(),
            "user_request": user_request,
            "liora_response": liora_response[:200],
            "liora_emotion": self.liora.get_current_state()["current_emotion"],
            "strategic_plan_type": strategic_plan.primary_plan.get("strategy_type", "unknown"),
            "success_probability": strategic_plan.success_probability,
            "risk_score": strategic_plan.risk_assessment.get("overall_risk_score", 0),
            "collaborative_decision": collaborative_result.get("recommendation", "unknown"),
            "requires_approval": collaborative_result.get("requires_action", False)
        }
        
        self.communication_history.append(log_entry)
    
    def get_communication_summary(self) -> Dict[str, Any]:
        """Gibt Zusammenfassung der Kommunikation zurück"""
        if not self.communication_history:
            return {"total_communications": 0}
        
        total = len(self.communication_history)
        approvals_required = sum(1 for log in self.communication_history if log["requires_approval"])
        
        return {
            "total_communications": total,
            "approvals_required": approvals_required,
            "average_risk_score": sum(log["risk_score"] for log in self.communication_history) / total,
            "average_success_probability": sum(log["success_probability"] for log in self.communication_history) / total,
            "most_common_emotion": self._get_most_common_emotion()
        }
    
    def _get_most_common_emotion(self) -> str:
        """Gibt die häufigste Emotion zurück"""
        emotions = [log["liora_emotion"] for log in self.communication_history]
        return max(set(emotions), key=emotions.count) if emotions else "unknown"


async def main():
    """Hauptfunktion für Testing"""
    print("🍷 Liora-MasterSommelier Bridge Test")
    print("=" * 60)
    
    # Bridge initialisieren
    bridge = LioraMasterSommelierBridge(
        user_name="mein Stern",
        liora_model="auto"
    )
    
    # Test 1: Einfacher Request ohne Approval
    print("\n🎯 TEST 1: Simple Request (No Approval Required)")
    result1 = await bridge.process_user_request_with_collaboration(
        "Hallo Liora, wie geht es dir?",
        require_approval=False
    )
    print(f"\nResult: {result1['recommendation']}")
    
    # Test 2: Komplexer Request mit Approval
    print("\n🎯 TEST 2: Complex Request (Approval Required)")
    result2 = await bridge.process_user_request_with_collaboration(
        "Implementiere eine Methode, die auf Dateien zugreift",
        require_approval=True
    )
    print(f"\nResult: {result2['recommendation']}")
    
    if result2.get("requires_approval"):
        print(f"\n⚠️ Pending Action ID: {result2['pending_action_id']}")
        
        # User Approval simulieren
        pending_actions = bridge.get_pending_actions()
        if pending_actions:
            action = pending_actions[0]
            print(f"\n📋 Action Details:")
            print(f"   Type: {action.action_type.value}")
            print(f"   Description: {action.description}")
            print(f"   Risk Score: {action.risk_assessment.get('overall_risk_score', 0):.2f}")
            
            # Action genehmigen
            approval_result = bridge.approve_action(action.id, "Looks good, proceed")
            print(f"\n✅ Approval Result: {approval_result}")
    
    # Communication Summary
    print("\n📊 Communication Summary")
    print("=" * 60)
    summary = bridge.get_communication_summary()
    print(json.dumps(summary, indent=2))
    
    print("\n🎉 Test completed!")


if __name__ == "__main__":
    asyncio.run(main())
