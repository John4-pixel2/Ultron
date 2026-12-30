#!/usr/bin/env python3
"""
👤 Human-in-the-Loop Approval Agent
Ermöglicht User-Approval für strategische Pläne
"""

import sys
import asyncio
import json
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, asdict
from enum import Enum

# Add project root to Python path
PROJECT_ROOT = Path(__file__).parent.parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from src.ai.mission_control import Mission, MissionStatus
from src.ai.master_sommelier_orchestrator import MasterSommelierOrchestrator
from hotel.harness.audit.logger import DecisionLogger
from src.core.system_audit_orchestrator import SystemAuditOrchestrator


class ApprovalStatus(Enum):
    """Approval Status"""
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"
    MODIFIED = "modified"


@dataclass
class StrategicPlanRequest:
    """Eine strategische Plan-Anfrage"""
    request_id: str
    plan: Dict[str, Any]
    status: ApprovalStatus
    created_at: str
    updated_at: str
    user_feedback: Optional[str] = None
    approved_by: Optional[str] = None
    approved_at: Optional[str] = None


class HumanInTheLoopAgent:
    """
    👤 Human-in-the-Loop Approval Agent
    
    Kombiniert:
    - Mission Control (Tracking)
    - Master Sommelier Orchestrator (Strategie)
    - DecisionLogger (Audit)
    - SystemAuditOrchestrator (System-Tracking)
    
    Aufgaben:
    1. Strategische Pläne zur Approval vorlegen
    2. User-Feedback sammeln
    3. Approval/Reject/Modify Workflow
    4. Feedback-Loop für MasterSommelier
    """
    
    def __init__(self, workspace_path: Optional[Path] = None):
        self.workspace_path = workspace_path or Path.cwd()
        self.logger = DecisionLogger()
        self.orchestrator = SystemAuditOrchestrator()
        self.master_sommelier = MasterSommelierOrchestrator()
        self.requests_db_path = self.workspace_path / "data" / "approval_requests.json"
        self.requests: Dict[str, StrategicPlanRequest] = {}
        
        self._load_requests()
    
    def _load_requests(self):
        """Lädt Approval Requests aus JSON-Datei"""
        if self.requests_db_path.exists():
            try:
                with open(self.requests_db_path, 'r') as f:
                    data = json.load(f)
                    for request_id, request_data in data.items():
                        request_data['status'] = ApprovalStatus(request_data['status'])
                        self.requests[request_id] = StrategicPlanRequest(**request_data)
                print(f"✅ Loaded {len(self.requests)} approval requests")
            except Exception as e:
                print(f"⚠️ Could not load requests: {e}")
    
    def _save_requests(self):
        """Speichert Approval Requests in JSON-Datei"""
        self.requests_db_path.parent.mkdir(parents=True, exist_ok=True)
        
        try:
            data = {}
            for request_id, request in self.requests.items():
                request_dict = asdict(request)
                request_dict['status'] = request.status.value
                data[request_id] = request_dict
            
            with open(self.requests_db_path, 'w') as f:
                json.dump(data, f, indent=2)
            print(f"✅ Saved {len(self.requests)} approval requests")
        except Exception as e:
            print(f"❌ Could not save requests: {e}")
    
    async def submit_plan_for_approval(
        self,
        plan: Dict[str, Any],
        context: Optional[str] = None
    ) -> str:
        """
        Reicht einen strategischen Plan zur Approval ein
        
        Returns:
            request_id
        """
        with Mission("Submit plan for approval") as mission:
            mission.set_status(MissionStatus.RUNNING, "Submitting plan for approval")
            
            request_id = f"approval_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
            
            new_request = StrategicPlanRequest(
                request_id=request_id,
                plan=plan,
                status=ApprovalStatus.PENDING,
                created_at=datetime.now().isoformat(),
                updated_at=datetime.now().isoformat()
            )
            
            self.requests[request_id] = new_request
            self._save_requests()
            
            # Im Audit System tracken
            self.orchestrator.add_insight(
                name=f"Approval Request: {request_id}",
                insight=f"Plan submitted for approval. Context: {context or 'N/A'}",
                description=f"Strategic plan submitted for user approval",
                status="pending"
            )
            
            self.logger.log(
                actor="HumanInTheLoopAgent",
                zone="approval_workflow",
                action="submit_plan",
                payload=f"Submitted plan {request_id} for approval",
                result="pending"
            )
            
            mission.set_status(MissionStatus.COMPLETED_SUCCESSFULLY, "Plan submitted for approval")
            
            return request_id
    
    async def approve_plan(
        self,
        request_id: str,
        user_feedback: Optional[str] = None,
        approved_by: str = "user"
    ) -> bool:
        """
        Approvt einen strategischen Plan
        
        Returns:
            True wenn erfolgreich
        """
        if request_id not in self.requests:
            return False
        
        with Mission(f"Approve plan: {request_id}") as mission:
            mission.set_status(MissionStatus.RUNNING, "Approving plan")
            
            request = self.requests[request_id]
            request.status = ApprovalStatus.APPROVED
            request.updated_at = datetime.now().isoformat()
            request.approved_by = approved_by
            request.approved_at = datetime.now().isoformat()
            request.user_feedback = user_feedback
            
            self._save_requests()
            
            # Im Audit System tracken
            self.orchestrator.add_insight(
                name=f"Plan Approved: {request_id}",
                insight=f"Approved by {approved_by}. Feedback: {user_feedback or 'N/A'}",
                description=f"Strategic plan approved by user",
                status="approved"
            )
            
            self.logger.log(
                actor="HumanInTheLoopAgent",
                zone="approval_workflow",
                action="approve_plan",
                payload=f"Approved plan {request_id}",
                result="approved"
            )
            
            mission.set_status(MissionStatus.COMPLETED_SUCCESSFULLY, "Plan approved")
            
            return True
    
    async def reject_plan(
        self,
        request_id: str,
        user_feedback: str,
        rejected_by: str = "user"
    ) -> bool:
        """
        Rejectet einen strategischen Plan
        
        Returns:
            True wenn erfolgreich
        """
        if request_id not in self.requests:
            return False
        
        with Mission(f"Reject plan: {request_id}") as mission:
            mission.set_status(MissionStatus.RUNNING, "Rejecting plan")
            
            request = self.requests[request_id]
            request.status = ApprovalStatus.REJECTED
            request.updated_at = datetime.now().isoformat()
            request.approved_by = rejected_by
            request.approved_at = datetime.now().isoformat()
            request.user_feedback = user_feedback
            
            self._save_requests()
            
            # Im Audit System tracken
            self.orchestrator.add_insight(
                name=f"Plan Rejected: {request_id}",
                insight=f"Rejected by {rejected_by}. Feedback: {user_feedback}",
                description=f"Strategic plan rejected by user",
                status="rejected"
            )
            
            self.logger.log(
                actor="HumanInTheLoopAgent",
                zone="approval_workflow",
                action="reject_plan",
                payload=f"Rejected plan {request_id}",
                result="rejected"
            )
            
            mission.set_status(MissionStatus.COMPLETED_SUCCESSFULLY, "Plan rejected")
            
            return True
    
    async def modify_plan(
        self,
        request_id: str,
        modifications: Dict[str, Any],
        user_feedback: str,
        modified_by: str = "user"
    ) -> bool:
        """
        Modifiziert einen strategischen Plan
        
        Returns:
            True wenn erfolgreich
        """
        if request_id not in self.requests:
            return False
        
        with Mission(f"Modify plan: {request_id}") as mission:
            mission.set_status(MissionStatus.RUNNING, "Modifying plan")
            
            request = self.requests[request_id]
            request.status = ApprovalStatus.MODIFIED
            request.updated_at = datetime.now().isoformat()
            request.approved_by = modified_by
            request.approved_at = datetime.now().isoformat()
            request.user_feedback = user_feedback
            
            # Plan modifizieren
            for key, value in modifications.items():
                if key in request.plan:
                    request.plan[key] = value
            
            self._save_requests()
            
            # Im Audit System tracken
            self.orchestrator.add_insight(
                name=f"Plan Modified: {request_id}",
                insight=f"Modified by {modified_by}. Feedback: {user_feedback}",
                description=f"Strategic plan modified by user",
                status="modified"
            )
            
            self.logger.log(
                actor="HumanInTheLoopAgent",
                zone="approval_workflow",
                action="modify_plan",
                payload=f"Modified plan {request_id}",
                result="modified"
            )
            
            mission.set_status(MissionStatus.COMPLETED_SUCCESSFULLY, "Plan modified")
            
            return True
    
    def get_pending_requests(self) -> List[StrategicPlanRequest]:
        """
        Gibt alle pending Approval Requests zurück
        
        Returns:
            Liste von pending Requests
        """
        return [r for r in self.requests.values() if r.status == ApprovalStatus.PENDING]
    
    def get_request(self, request_id: str) -> Optional[StrategicPlanRequest]:
        """
        Holt einen Approval Request
        
        Returns:
            StrategicPlanRequest oder None
        """
        return self.requests.get(request_id)
    
    async def execute_approved_plan(self, request_id: str) -> Dict[str, Any]:
        """
        Führt einen approved Plan aus
        
        Returns:
            Dict mit Ergebnis
        """
        if request_id not in self.requests:
            return {"success": False, "error": "Request not found"}
        
        request = self.requests[request_id]
        
        if request.status != ApprovalStatus.APPROVED:
            return {"success": False, "error": f"Plan not approved (status: {request.status.value})"}
        
        with Mission(f"Execute approved plan: {request_id}") as mission:
            mission.set_status(MissionStatus.RUNNING, "Executing approved plan")
            
            # Hier würde der Plan tatsächlich ausgeführt werden
            # Für Demo: Simuliere Ausführung
            result = {
                "success": True,
                "request_id": request_id,
                "plan": request.plan,
                "execution_time": 1.0,
                "timestamp": datetime.now().isoformat()
            }
            
            self.logger.log(
                actor="HumanInTheLoopAgent",
                zone="plan_execution",
                action="execute_plan",
                payload=f"Executed approved plan {request_id}",
                result=str(result["success"])
            )
            
            mission.set_status(MissionStatus.COMPLETED_SUCCESSFULLY, "Plan executed")
            
            return result
    
    def get_statistics(self) -> Dict[str, Any]:
        """
        Gibt Statistiken über die Approval Requests zurück
        
        Returns:
            Dict mit Statistiken
        """
        total_requests = len(self.requests)
        if total_requests == 0:
            return {
                "total_requests": 0,
                "pending": 0,
                "approved": 0,
                "rejected": 0,
                "modified": 0
            }
        
        pending = len([r for r in self.requests.values() if r.status == ApprovalStatus.PENDING])
        approved = len([r for r in self.requests.values() if r.status == ApprovalStatus.APPROVED])
        rejected = len([r for r in self.requests.values() if r.status == ApprovalStatus.REJECTED])
        modified = len([r for r in self.requests.values() if r.status == ApprovalStatus.MODIFIED])
        
        return {
            "total_requests": total_requests,
            "pending": pending,
            "approved": approved,
            "rejected": rejected,
            "modified": modified
        }


async def main():
    """Demo: Human-in-the-Loop Agent in Aktion"""
    agent = HumanInTheLoopAgent()
    
    print("👤 Human-in-the-Loop Approval Agent Demo\n")
    
    # 1. Plan zur Approval einreichen
    print("1. Submitting plan for approval...")
    plan = {
        "strategy_type": "balanced",
        "success_probability": 0.372,
        "risk_level": 0.57,
        "execution_mode": "learning",
        "recommendations": [
            "Überprüfe die primäre Strategie",
            "Military Grade Standards nicht erfüllt",
            "Erwäge Alternative: military_grade Strategie",
            "Aktiviere Lern-Modus"
        ]
    }
    
    request_id = await agent.submit_plan_for_approval(plan, context="Anti-Drift Check")
    print(f"   Request submitted: {request_id}\n")
    
    # 2. Pending Requests anzeigen
    print("2. Pending requests:")
    pending = agent.get_pending_requests()
    for req in pending:
        print(f"   - {req.request_id}: {req.plan.get('strategy_type', 'N/A')}")
    print()
    
    # 3. Plan approven
    print("3. Approving plan...")
    await agent.approve_plan(request_id, user_feedback="Looks good, proceed", approved_by="johannes")
    print(f"   Plan approved\n")
    
    # 4. Plan ausführen
    print("4. Executing approved plan...")
    result = await agent.execute_approved_plan(request_id)
    print(f"   Success: {result['success']}")
    print(f"   Execution time: {result['execution_time']}s\n")
    
    # 5. Statistiken
    print("5. Statistics:")
    stats = agent.get_statistics()
    print(f"   Total requests: {stats['total_requests']}")
    print(f"   Pending: {stats['pending']}")
    print(f"   Approved: {stats['approved']}")
    print(f"   Rejected: {stats['rejected']}")
    print(f"   Modified: {stats['modified']}\n")


if __name__ == "__main__":
    asyncio.run(main())
