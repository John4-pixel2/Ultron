#!/usr/bin/env python3
"""
🧠 Pattern Recognition Agent
Erkennt und lernt aus Fehlern und Patterns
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
from collections import defaultdict

from src.ai.mission_control import Mission, MissionStatus
from src.ai.master_sommelier_orchestrator import MasterSommelierOrchestrator
from hotel.harness.audit.logger import DecisionLogger
from src.core.system_audit_orchestrator import SystemAuditOrchestrator
from src.agents.solution_persistence_agent import SolutionPersistenceAgent


@dataclass
class Pattern:
    """Ein erkanntes Pattern"""
    pattern_id: str
    name: str
    category: str  # error_pattern, success_pattern, anti_pattern
    description: str
    frequency: int
    last_seen: str
    confidence: float  # 0.0 - 1.0
    examples: List[str]
    solution_hint: Optional[str]
    created_at: str
    updated_at: str


class PatternRecognitionAgent:
    """
    🧠 Pattern Recognition Agent
    
    Kombiniert:
    - Mission Control (Tracking)
    - Master Sommelier Orchestrator (Strategie)
    - DecisionLogger (Audit)
    - SystemAuditOrchestrator (System-Tracking)
    - SolutionPersistenceAgent (Lösungen)
    
    Aufgaben:
    1. Fehler-Patterns erkennen
    2. Success-Patterns identifizieren
    3. Anti-Patterns warnen
    4. Aus Fehlern lernen
    """
    
    def __init__(self, workspace_path: Optional[Path] = None):
        self.workspace_path = workspace_path or Path.cwd()
        self.logger = DecisionLogger()
        self.orchestrator = SystemAuditOrchestrator()
        self.master_sommelier = MasterSommelierOrchestrator()
        self.solution_agent = SolutionPersistenceAgent(workspace_path)
        self.patterns_db_path = self.workspace_path / "data" / "patterns.json"
        self.patterns: Dict[str, Pattern] = {}
        self.pattern_history: List[Dict] = []
        
        self._load_patterns()
    
    def _load_patterns(self):
        """Lädt Patterns aus JSON-Datei"""
        if self.patterns_db_path.exists():
            try:
                with open(self.patterns_db_path, 'r') as f:
                    data = json.load(f)
                    for pattern_id, pattern_data in data.items():
                        self.patterns[pattern_id] = Pattern(**pattern_data)
                print(f"✅ Loaded {len(self.patterns)} patterns")
            except Exception as e:
                print(f"⚠️ Could not load patterns: {e}")
    
    def _save_patterns(self):
        """Speichert Patterns in JSON-Datei"""
        self.patterns_db_path.parent.mkdir(parents=True, exist_ok=True)
        
        try:
            data = {pattern_id: asdict(pattern) for pattern_id, pattern in self.patterns.items()}
            with open(self.patterns_db_path, 'w') as f:
                json.dump(data, f, indent=2)
            print(f"✅ Saved {len(self.patterns)} patterns")
        except Exception as e:
            print(f"❌ Could not save patterns: {e}")
    
    async def learn_from_error(
        self,
        error_message: str,
        context: str,
        solution: Optional[str] = None
    ) -> str:
        """
        Lernt aus einem Fehler
        
        Returns:
            pattern_id
        """
        with Mission(f"Learn from error: {error_message[:50]}...") as mission:
            mission.set_status(MissionStatus.RUNNING, "Analyzing error")
            
            # 1. Pattern erkennen
            pattern_id = self._detect_pattern(error_message, context)
            
            if pattern_id:
                # Pattern existiert bereits - Frequency erhöhen
                pattern = self.patterns[pattern_id]
                pattern.frequency += 1
                pattern.last_seen = datetime.now().isoformat()
                pattern.updated_at = datetime.now().isoformat()
                
                if solution and not pattern.solution_hint:
                    pattern.solution_hint = solution
                
                mission.set_status(MissionStatus.COMPLETED_SUCCESSFULLY, "Pattern updated")
            else:
                # Neues Pattern erstellen
                pattern_id = f"pattern_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
                
                new_pattern = Pattern(
                    pattern_id=pattern_id,
                    name=self._extract_pattern_name(error_message),
                    category="error_pattern",
                    description=error_message,
                    frequency=1,
                    last_seen=datetime.now().isoformat(),
                    confidence=0.5,
                    examples=[context],
                    solution_hint=solution,
                    created_at=datetime.now().isoformat(),
                    updated_at=datetime.now().isoformat()
                )
                
                self.patterns[pattern_id] = new_pattern
                
                # Lösung speichern
                if solution:
                    await self.solution_agent.store_solution(
                        problem=error_message,
                        solution=solution,
                        category="error",
                        tags=["pattern", "learned"]
                    )
                
                mission.set_status(MissionStatus.COMPLETED_SUCCESSFULLY, "New pattern created")
            
            self._save_patterns()
            
            # Im Audit System tracken
            self.orchestrator.add_insight(
                name=f"Pattern: {self.patterns[pattern_id].name}",
                insight=f"Frequency: {self.patterns[pattern_id].frequency}",
                description=f"Error pattern learned: {error_message[:50]}...",
                status="active"
            )
            
            self.logger.log(
                actor="PatternRecognitionAgent",
                zone="error_learning",
                action="learn_from_error",
                payload=f"Learned from error: {error_message[:50]}...",
                result=pattern_id
            )
            
            return pattern_id
    
    def _detect_pattern(self, error_message: str, context: str) -> Optional[str]:
        """
        Erkennt ob ein ähnliches Pattern existiert
        
        Returns:
            pattern_id oder None
        """
        error_keywords = set(error_message.lower().split())
        
        for pattern_id, pattern in self.patterns.items():
            pattern_keywords = set(pattern.description.lower().split())
            
            # Jaccard Similarity
            intersection = len(error_keywords.intersection(pattern_keywords))
            union = len(error_keywords.union(pattern_keywords))
            
            if union > 0:
                similarity = intersection / union
                if similarity > 0.5:  # Threshold für Pattern-Match
                    return pattern_id
        
        return None
    
    def _extract_pattern_name(self, error_message: str) -> str:
        """Extrahiert einen Namen aus der Fehlermeldung"""
        # Einfache Heuristik: Erste 3 Wörter
        words = error_message.split()
        return " ".join(words[:3])
    
    async def analyze_success(
        self,
        success_description: str,
        context: str
    ) -> str:
        """
        Analysiert einen Erfolg und lernt daraus
        
        Returns:
            pattern_id
        """
        with Mission(f"Analyze success: {success_description[:50]}...") as mission:
            mission.set_status(MissionStatus.RUNNING, "Analyzing success")
            
            pattern_id = f"pattern_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
            
            new_pattern = Pattern(
                pattern_id=pattern_id,
                name=self._extract_pattern_name(success_description),
                category="success_pattern",
                description=success_description,
                frequency=1,
                last_seen=datetime.now().isoformat(),
                confidence=0.7,
                examples=[context],
                solution_hint=None,
                created_at=datetime.now().isoformat(),
                updated_at=datetime.now().isoformat()
            )
            
            self.patterns[pattern_id] = new_pattern
            self._save_patterns()
            
            mission.set_status(MissionStatus.COMPLETED_SUCCESSFULLY, "Success pattern created")
            
            self.logger.log(
                actor="PatternRecognitionAgent",
                zone="success_learning",
                action="analyze_success",
                payload=f"Analyzed success: {success_description[:50]}...",
                result=pattern_id
            )
            
            return pattern_id
    
    def detect_anti_patterns(self, codebase_path: Path) -> List[Pattern]:
        """
        Erkennt Anti-Patterns im Codebase
        
        Returns:
            Liste von Anti-Patterns
        """
        anti_patterns = []
        
        # Einfache Heuristik: Suche nach "TODO", "FIXME", "HACK" in Dateien
        for file_path in codebase_path.rglob("*.py"):
            try:
                with open(file_path, 'r') as f:
                    content = f.read()
                    
                    if "TODO" in content or "FIXME" in content or "HACK" in content:
                        pattern_id = f"anti_pattern_{file_path.name}"
                        
                        anti_pattern = Pattern(
                            pattern_id=pattern_id,
                            name=f"Anti-Pattern in {file_path.name}",
                            category="anti_pattern",
                            description=f"Contains TODO/FIXME/HACK",
                            frequency=1,
                            last_seen=datetime.now().isoformat(),
                            confidence=0.8,
                            examples=[str(file_path)],
                            solution_hint="Refactor or complete the TODO/FIXME",
                            created_at=datetime.now().isoformat(),
                            updated_at=datetime.now().isoformat()
                        )
                        
                        anti_patterns.append(anti_pattern)
                        self.patterns[pattern_id] = anti_pattern
            except Exception:
                pass
        
        self._save_patterns()
        
        self.logger.log(
            actor="PatternRecognitionAgent",
            zone="anti_pattern_detection",
            action="detect_anti_patterns",
            payload=f"Found {len(anti_patterns)} anti-patterns",
            result=str(len(anti_patterns))
        )
        
        return anti_patterns
    
    def get_similar_patterns(self, description: str, category: Optional[str] = None) -> List[Pattern]:
        """
        Sucht nach ähnlichen Patterns
        
        Returns:
            Liste von ähnlichen Patterns
        """
        description_keywords = set(description.lower().split())
        
        similar_patterns = []
        for pattern in self.patterns.values():
            if category and pattern.category != category:
                continue
            
            pattern_keywords = set(pattern.description.lower().split())
            
            # Jaccard Similarity
            intersection = len(description_keywords.intersection(pattern_keywords))
            union = len(description_keywords.union(pattern_keywords))
            
            if union > 0:
                similarity = intersection / union
                if similarity > 0.3:  # Threshold
                    similar_patterns.append((pattern, similarity))
        
        # Sortieren nach Similarity
        similar_patterns.sort(key=lambda x: x[1], reverse=True)
        
        return [s[0] for s in similar_patterns]
    
    def get_top_patterns(self, category: Optional[str] = None, limit: int = 10) -> List[Pattern]:
        """
        Gibt die Top-Patterns nach Frequency zurück
        
        Returns:
            Liste von Patterns sortiert nach Frequency
        """
        patterns = self.patterns.values()
        if category:
            patterns = [p for p in patterns if p.category == category]
        
        sorted_patterns = sorted(
            patterns,
            key=lambda p: (p.frequency, p.confidence),
            reverse=True
        )
        return sorted_patterns[:limit]
    
    def get_statistics(self) -> Dict[str, Any]:
        """
        Gibt Statistiken über die Pattern Database zurück
        
        Returns:
            Dict mit Statistiken
        """
        total_patterns = len(self.patterns)
        if total_patterns == 0:
            return {
                "total_patterns": 0,
                "average_confidence": 0.0,
                "categories": {},
                "top_patterns": []
            }
        
        avg_confidence = sum(p.confidence for p in self.patterns.values()) / total_patterns
        
        categories = defaultdict(int)
        for pattern in self.patterns.values():
            categories[pattern.category] += 1
        
        top_patterns = self.get_top_patterns(limit=5)
        
        return {
            "total_patterns": total_patterns,
            "average_confidence": avg_confidence,
            "categories": dict(categories),
            "top_patterns": [{"name": p.name, "frequency": p.frequency} for p in top_patterns]
        }


async def main():
    """Demo: Pattern Recognition Agent in Aktion"""
    agent = PatternRecognitionAgent()
    
    print("🧠 Pattern Recognition Agent Demo\n")
    
    # 1. Aus Fehler lernen
    print("1. Learning from error...")
    pattern_id = await agent.learn_from_error(
        error_message="Pydantic v1/v2 conflict in dependency",
        context="ImportError in src/core/agents/master_sommelier_agent.py",
        solution="Use pydantic.v1 compatibility mode"
    )
    print(f"   Pattern learned: {pattern_id}\n")
    
    # 2. Erfolg analysieren
    print("2. Analyzing success...")
    success_pattern_id = await agent.analyze_success(
        success_description="Successfully integrated FreeLLM API",
        context="hotel/services/llm_client.py"
    )
    print(f"   Success pattern created: {success_pattern_id}\n")
    
    # 3. Ähnliche Patterns suchen
    print("3. Searching for similar patterns...")
    similar = agent.get_similar_patterns("Pydantic dependency issue")
    print(f"   Found {len(similar)} similar patterns")
    for pattern in similar[:3]:
        print(f"   - {pattern.name} (confidence: {pattern.confidence:.2f})")
    print()
    
    # 4. Statistiken
    print("4. Statistics:")
    stats = agent.get_statistics()
    print(f"   Total patterns: {stats['total_patterns']}")
    print(f"   Average confidence: {stats['average_confidence']:.2f}")
    print(f"   Categories: {stats['categories']}\n")


if __name__ == "__main__":
    asyncio.run(main())
