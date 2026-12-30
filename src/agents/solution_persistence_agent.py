#!/usr/bin/env python3
"""
💾 Solution Persistence Agent
Speichert Lösungen dauerhaft und verhindert Knowledge Loss
"""

import sys
import asyncio
import json
from pathlib import Path

# Add project root to Python path
PROJECT_ROOT = Path(__file__).parent.parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from datetime import datetime
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, asdict

from src.ai.mission_control import Mission, MissionStatus
from src.ai.master_sommelier_orchestrator import MasterSommelierOrchestrator
from hotel.harness.audit.logger import DecisionLogger
from src.core.system_audit_orchestrator import SystemAuditOrchestrator


@dataclass
class Solution:
    """Eine gespeicherte Lösung"""
    solution_id: str
    problem: str
    solution: str
    category: str  # bug, feature, optimization, etc.
    success_rate: float  # 0.0 - 1.0
    usage_count: int
    created_at: str
    updated_at: str
    tags: List[str]
    metadata: Dict[str, Any]


class SolutionPersistenceAgent:
    """
    💾 Solution Persistence Agent
    
    Kombiniert:
    - Mission Control (Tracking)
    - Master Sommelier Orchestrator (Strategie)
    - DecisionLogger (Audit)
    - SystemAuditOrchestrator (System-Tracking)
    
    Aufgaben:
    1. Lösungen persistent speichern
    2. Problem → Solution Mapping
    3. Success Rate Tracking
    4. Pattern Recognition Vorbereitung
    """
    
    def __init__(self, workspace_path: Optional[Path] = None):
        self.workspace_path = workspace_path or Path.cwd()
        self.logger = DecisionLogger()
        self.orchestrator = SystemAuditOrchestrator()
        self.master_sommelier = MasterSommelierOrchestrator()
        self.solutions_db_path = self.workspace_path / "data" / "solutions.json"
        self.solutions: Dict[str, Solution] = {}
        
        self._load_solutions()
    
    def _load_solutions(self):
        """Lädt Lösungen aus JSON-Datei"""
        if self.solutions_db_path.exists():
            try:
                with open(self.solutions_db_path, 'r') as f:
                    data = json.load(f)
                    for solution_id, solution_data in data.items():
                        self.solutions[solution_id] = Solution(**solution_data)
                print(f"✅ Loaded {len(self.solutions)} solutions")
            except Exception as e:
                print(f"⚠️ Could not load solutions: {e}")
    
    def _save_solutions(self):
        """Speichert Lösungen in JSON-Datei"""
        self.solutions_db_path.parent.mkdir(parents=True, exist_ok=True)
        
        try:
            data = {solution_id: asdict(solution) for solution_id, solution in self.solutions.items()}
            with open(self.solutions_db_path, 'w') as f:
                json.dump(data, f, indent=2)
            print(f"✅ Saved {len(self.solutions)} solutions")
        except Exception as e:
            print(f"❌ Could not save solutions: {e}")
    
    async def store_solution(
        self,
        problem: str,
        solution: str,
        category: str = "bug",
        tags: Optional[List[str]] = None,
        metadata: Optional[Dict[str, Any]] = None
    ) -> str:
        """
        Speichert eine Lösung
        
        Returns:
            solution_id
        """
        with Mission(f"Store solution for: {problem}") as mission:
            mission.set_status(MissionStatus.RUNNING, "Storing solution")
            
            solution_id = f"solution_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
            
            new_solution = Solution(
                solution_id=solution_id,
                problem=problem,
                solution=solution,
                category=category,
                success_rate=0.0,
                usage_count=0,
                created_at=datetime.now().isoformat(),
                updated_at=datetime.now().isoformat(),
                tags=tags or [],
                metadata=metadata or {}
            )
            
            self.solutions[solution_id] = new_solution
            self._save_solutions()
            
            # Im Audit System tracken
            self.orchestrator.add_insight(
                name=f"Solution: {problem}",
                insight=solution,
                description=f"Solution stored for problem: {problem}",
                status="active"
            )
            
            self.logger.log(
                actor="SolutionPersistenceAgent",
                zone="solution_storage",
                action="store_solution",
                payload=f"Stored solution for: {problem}",
                result=solution_id
            )
            
            mission.set_status(MissionStatus.COMPLETED_SUCCESSFULLY, "Solution stored")
            
            return solution_id
    
    def get_solution(self, problem: str) -> Optional[Solution]:
        """
        Holt eine Lösung für ein Problem
        
        Returns:
            Solution oder None
        """
        # Einfache String-Matching Suche
        for solution in self.solutions.values():
            if problem.lower() in solution.problem.lower():
                # Usage Count erhöhen
                solution.usage_count += 1
                solution.updated_at = datetime.now().isoformat()
                self._save_solutions()
                
                self.logger.log(
                    actor="SolutionPersistenceAgent",
                    zone="solution_retrieval",
                    action="get_solution",
                    payload=f"Retrieved solution for: {problem}",
                    result=solution.solution_id
                )
                
                return solution
        
        return None
    
    def update_success_rate(self, solution_id: str, success: bool) -> bool:
        """
        Aktualisiert die Success Rate einer Lösung
        
        Returns:
            True wenn erfolgreich
        """
        if solution_id not in self.solutions:
            return False
        
        solution = self.solutions[solution_id]
        
        # Einfache moving average
        if solution.usage_count == 0:
            solution.success_rate = 1.0 if success else 0.0
        else:
            current_success = solution.success_rate * solution.usage_count
            new_success = current_success + (1 if success else 0)
            solution.success_rate = new_success / (solution.usage_count + 1)
        
        solution.updated_at = datetime.now().isoformat()
        self._save_solutions()
        
        self.logger.log(
            actor="SolutionPersistenceAgent",
            zone="solution_update",
            action="update_success_rate",
            payload=f"Updated success rate for {solution_id}",
            result=str(solution.success_rate)
        )
        
        return True
    
    def get_solutions_by_category(self, category: str) -> List[Solution]:
        """
        Gibt alle Lösungen einer Kategorie zurück
        
        Returns:
            Liste von Lösungen
        """
        return [s for s in self.solutions.values() if s.category == category]
    
    def get_top_solutions(self, limit: int = 10) -> List[Solution]:
        """
        Gibt die Top-Lösungen nach Success Rate zurück
        
        Returns:
            Liste von Lösungen sortiert nach Success Rate
        """
        sorted_solutions = sorted(
            self.solutions.values(),
            key=lambda s: (s.success_rate, s.usage_count),
            reverse=True
        )
        return sorted_solutions[:limit]
    
    async def search_similar_problems(self, problem: str) -> List[Solution]:
        """
        Sucht nach ähnlichen Problemen
        
        Returns:
            Liste von ähnlichen Lösungen
        """
        # Einfache Keyword-basierte Suche
        problem_keywords = set(problem.lower().split())
        
        similar_solutions = []
        for solution in self.solutions.values():
            solution_keywords = set(solution.problem.lower().split())
            
            # Jaccard Similarity
            intersection = len(problem_keywords.intersection(solution_keywords))
            union = len(problem_keywords.union(solution_keywords))
            
            if union > 0:
                similarity = intersection / union
                if similarity > 0.3:  # Threshold
                    similar_solutions.append((solution, similarity))
        
        # Sortieren nach Similarity
        similar_solutions.sort(key=lambda x: x[1], reverse=True)
        
        return [s[0] for s in similar_solutions]
    
    def get_statistics(self) -> Dict[str, Any]:
        """
        Gibt Statistiken über die Solution Database zurück
        
        Returns:
            Dict mit Statistiken
        """
        total_solutions = len(self.solutions)
        if total_solutions == 0:
            return {
                "total_solutions": 0,
                "average_success_rate": 0.0,
                "total_usage": 0,
                "categories": {}
            }
        
        avg_success_rate = sum(s.success_rate for s in self.solutions.values()) / total_solutions
        total_usage = sum(s.usage_count for s in self.solutions.values())
        
        categories = {}
        for solution in self.solutions.values():
            if solution.category not in categories:
                categories[solution.category] = 0
            categories[solution.category] += 1
        
        return {
            "total_solutions": total_solutions,
            "average_success_rate": avg_success_rate,
            "total_usage": total_usage,
            "categories": categories
        }


async def main():
    """Demo: Solution Persistence Agent in Aktion"""
    agent = SolutionPersistenceAgent()
    
    print("💾 Solution Persistence Agent Demo\n")
    
    # 1. Lösung speichern
    print("1. Storing solution...")
    solution_id = await agent.store_solution(
        problem="Pydantic v1/v2 conflict",
        solution="Use pydantic.v1 compatibility mode or migrate to v2",
        category="bug",
        tags=["pydantic", "dependency", "conflict"],
        metadata={"files_affected": 5}
    )
    print(f"   Solution stored: {solution_id}\n")
    
    # 2. Lösung abrufen
    print("2. Retrieving solution...")
    solution = agent.get_solution("Pydantic conflict")
    if solution:
        print(f"   Found solution: {solution.solution}")
        print(f"   Success rate: {solution.success_rate:.2f}")
        print(f"   Usage count: {solution.usage_count}\n")
    
    # 3. Success Rate aktualisieren
    print("3. Updating success rate...")
    agent.update_success_rate(solution_id, success=True)
    print(f"   Updated success rate\n")
    
    # 4. Statistiken
    print("4. Statistics:")
    stats = agent.get_statistics()
    print(f"   Total solutions: {stats['total_solutions']}")
    print(f"   Average success rate: {stats['average_success_rate']:.2f}")
    print(f"   Total usage: {stats['total_usage']}")
    print(f"   Categories: {stats['categories']}\n")


if __name__ == "__main__":
    asyncio.run(main())
