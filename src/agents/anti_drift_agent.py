#!/usr/bin/env python3
"""
🚫 Anti-Drift System Agent
Verhindert Coding Drift durch tägliche strategische Checks
"""

import sys
import asyncio
from pathlib import Path

# Add project root to Python path
PROJECT_ROOT = Path(__file__).parent.parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from datetime import datetime
from typing import Dict, List, Optional, Any
from dataclasses import dataclass

from src.ai.mission_control import Mission, MissionStatus
from src.ai.master_sommelier_orchestrator import MasterSommelierOrchestrator
from hotel.harness.audit.logger import DecisionLogger
from src.core.system_audit_orchestrator import SystemAuditOrchestrator


@dataclass
class StrategicGoal:
    """Strategisches Ziel"""
    goal_id: str
    description: str
    priority: str  # critical, high, medium, low
    status: str  # pending, in_progress, completed
    created_at: str
    updated_at: str


class AntiDriftAgent:
    """
    🚫 Anti-Drift System Agent
    
    Kombiniert:
    - Mission Control (Tracking)
    - Master Sommelier Orchestrator (Strategie)
    - DecisionLogger (Audit)
    - SystemAuditOrchestrator (System-Tracking)
    
    Aufgaben:
    1. Daily Strategic Check
    2. Coding Drift Detection
    3. Priority Queue Management
    4. Mock Elimination
    """
    
    def __init__(self, workspace_path: Optional[Path] = None):
        self.workspace_path = workspace_path or Path.cwd()
        self.logger = DecisionLogger()
        self.orchestrator = SystemAuditOrchestrator()
        self.master_sommelier = MasterSommelierOrchestrator()
        self.strategic_goals: Dict[str, StrategicGoal] = {}
        self.drift_history: List[Dict] = []
        
        # Primäres Ziel aus STRATEGIC_FOCUS_ANALYSIS.md
        self.primary_goal = "Production-Ready Masterschool Integration"
        
    async def daily_strategic_check(self) -> Dict[str, Any]:
        """
        Führt täglichen strategischen Check durch
        
        Returns:
            Dict mit drift_detected, alignment_score, recommendations
        """
        with Mission("Daily Strategic Check") as mission:
            mission.set_status(MissionStatus.RUNNING, "Starting strategic check")
            
            self.logger.log(
                actor="AntiDriftAgent",
                zone="strategic_check",
                action="start_daily_check",
                payload=f"Checking alignment with primary goal: {self.primary_goal}",
                result="started"
            )
            
            # 1. Aktuelle Aufgaben analysieren
            current_tasks = await self._analyze_current_tasks()
            
            # 2. Alignment mit primärem Ziel prüfen
            alignment_score = self._check_alignment(current_tasks)
            
            # 3. Drift erkennen
            drift_detected = alignment_score < 0.7
            
            if drift_detected:
                mission.set_status(MissionStatus.REVIEWING_STATUS, "Drift detected")
                
                self.logger.log(
                    actor="AntiDriftAgent",
                    zone="strategic_check",
                    action="drift_detected",
                    payload=f"Alignment score: {alignment_score:.2f}",
                    result="drift_detected"
                )
                
                # 4. Master Sommelier um alternative Strategien fragen
                # Note: MasterSommelierOrchestrator has process_user_request, not create_strategic_plan
                plan = await self.master_sommelier.process_user_request(
                    f"Correct drift detected. Current alignment: {alignment_score:.2f}. Primary goal: {self.primary_goal}"
                )
                
                recommendations = plan.get("strategic_recommendations", []) if isinstance(plan, dict) else []
                
                # 5. Drift in History speichern
                self.drift_history.append({
                    "timestamp": datetime.now().isoformat(),
                    "alignment_score": alignment_score,
                    "current_tasks": current_tasks,
                    "recommendations": recommendations
                })
                
                mission.set_status(MissionStatus.COMPLETED_WITH_WARNINGS, "Drift detected, recommendations provided")
                
                return {
                    "drift_detected": True,
                    "alignment_score": alignment_score,
                    "current_tasks": current_tasks,
                    "recommendations": recommendations,
                    "status": "drift_detected"
                }
            else:
                mission.set_status(MissionStatus.COMPLETED_SUCCESSFULLY, "No drift detected")
                
                self.logger.log(
                    actor="AntiDriftAgent",
                    zone="strategic_check",
                    action="drift_check_complete",
                    payload=f"Alignment score: {alignment_score:.2f}",
                    result="no_drift"
                )
                
                return {
                    "drift_detected": False,
                    "alignment_score": alignment_score,
                    "current_tasks": current_tasks,
                    "recommendations": [],
                    "status": "aligned"
                }
    
    async def _analyze_current_tasks(self) -> List[str]:
        """Analysiert aktuelle Aufgaben"""
        # Hier könnte man die aktuellen TODOs, Git-Branches, etc. analysieren
        # Für jetzt: Dummy-Daten
        return [
            "Fix Pydantic Conflict",
            "Dashboard Import Error fixen",
            "FreeLLM Keys konfigurieren"
        ]
    
    def _check_alignment(self, current_tasks: List[str]) -> float:
        """
        Prüft Alignment mit primärem Ziel
        
        Returns:
            Alignment Score (0.0 - 1.0)
        """
        # Einfache Heuristik: Wenn Aufgaben direkt zum Ziel beitragen, high alignment
        goal_keywords = ["masterschool", "integration", "production", "dashboard", "login"]
        
        aligned_tasks = 0
        for task in current_tasks:
            if any(keyword in task.lower() for keyword in goal_keywords):
                aligned_tasks += 1
        
        alignment_score = aligned_tasks / len(current_tasks) if current_tasks else 0.0
        return alignment_score
    
    def add_strategic_goal(self, description: str, priority: str = "high") -> str:
        """
        Fügt ein strategisches Ziel hinzu
        
        Returns:
            goal_id
        """
        goal_id = f"goal_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        
        goal = StrategicGoal(
            goal_id=goal_id,
            description=description,
            priority=priority,
            status="pending",
            created_at=datetime.now().isoformat(),
            updated_at=datetime.now().isoformat()
        )
        
        self.strategic_goals[goal_id] = goal
        
        # Im Audit System tracken
        self.orchestrator.add_insight(
            name=f"Strategic Goal: {description}",
            insight=f"Priority: {priority}, Status: {goal.status}",
            description=f"Strategic goal added: {description}",
            status="active"
        )
        
        self.logger.log(
            actor="AntiDriftAgent",
            zone="goal_management",
            action="add_goal",
            payload=f"Added goal: {description}",
            result=goal_id
        )
        
        return goal_id
    
    def update_goal_status(self, goal_id: str, status: str) -> bool:
        """
        Aktualisiert den Status eines Ziels
        
        Returns:
            True wenn erfolgreich
        """
        if goal_id not in self.strategic_goals:
            return False
        
        self.strategic_goals[goal_id].status = status
        self.strategic_goals[goal_id].updated_at = datetime.now().isoformat()
        
        self.logger.log(
            actor="AntiDriftAgent",
            zone="goal_management",
            action="update_goal_status",
            payload=f"Updated goal {goal_id} to {status}",
            result="success"
        )
        
        return True
    
    def get_priority_queue(self) -> List[StrategicGoal]:
        """
        Gibt die Priority Queue zurück (sortiert nach Priorität)
        
        Returns:
            Liste der Ziele sortiert nach Priorität
        """
        priority_order = {"critical": 0, "high": 1, "medium": 2, "low": 3}
        
        sorted_goals = sorted(
            self.strategic_goals.values(),
            key=lambda g: (priority_order.get(g.priority, 99), g.created_at)
        )
        
        return sorted_goals
    
    def check_for_mocks(self, codebase_path: Path) -> List[str]:
        """
        Prüft auf unnötige Mocks und Simulationen
        
        Returns:
            Liste von Dateien mit Mocks
        """
        mock_files = []
        
        # Einfache Heuristik: Suche nach "mock" in Dateinamen
        for file_path in codebase_path.rglob("*.py"):
            if "mock" in file_path.name.lower() or "simulation" in file_path.name.lower():
                mock_files.append(str(file_path))
        
        self.logger.log(
            actor="AntiDriftAgent",
            zone="mock_check",
            action="scan_for_mocks",
            payload=f"Found {len(mock_files)} mock/simulation files",
            result=str(len(mock_files))
        )
        
        return mock_files


async def main():
    """Demo: Anti-Drift Agent in Aktion"""
    agent = AntiDriftAgent()
    
    print("🚫 Anti-Drift System Agent Demo\n")
    
    # 1. Strategisches Ziel hinzufügen
    print("1. Adding strategic goal...")
    goal_id = agent.add_strategic_goal(
        "Production-Ready Masterschool Integration",
        priority="critical"
    )
    print(f"   Goal added: {goal_id}\n")
    
    # 2. Daily Strategic Check
    print("2. Running daily strategic check...")
    result = await agent.daily_strategic_check()
    print(f"   Drift detected: {result['drift_detected']}")
    print(f"   Alignment score: {result['alignment_score']:.2f}")
    print(f"   Status: {result['status']}\n")
    
    # 3. Priority Queue anzeigen
    print("3. Priority queue:")
    for goal in agent.get_priority_queue():
        print(f"   - [{goal.priority}] {goal.description} ({goal.status})")
    print()
    
    # 4. Mock Check
    print("4. Checking for mocks...")
    mock_files = agent.check_for_mocks(Path.cwd())
    print(f"   Found {len(mock_files)} mock/simulation files")
    if mock_files:
        for file in mock_files[:5]:  # Zeige nur erste 5
            print(f"   - {file}")
    print()


if __name__ == "__main__":
    asyncio.run(main())
