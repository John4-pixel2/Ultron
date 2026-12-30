"""
Request Classifier - Klassifiziert User Requests in strategisch vs. operativ
"""

import re
from typing import Dict, Any, List
from enum import Enum


class RequestType(Enum):
    """Request-Typen"""
    STRATEGIC = "strategic"      # Strategische Entscheidungen, System Design
    OPERATIONAL = "operational"  # Operative Tasks, Code Changes
    DECISION = "decision"        # Entscheidungsfragen (für Consult Workflow)
    CODE_MODIFICATION = "code_modification"  # Direkte Code-Änderungen


class Complexity(Enum):
    """Komplexitäts-Level"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


class Priority(Enum):
    """Prioritäts-Level"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


class RequestClassifier:
    """
    Klassifiziert User Requests basierend auf Inhalt und Kontext
    """
    
    def __init__(self):
        # Strategische Keywords
        self.strategic_keywords = [
            "strategie", "architektur", "design", "entscheidung", "plan",
            "roadmap", "vision", "integration", "system", "framework",
            "strategy", "architecture", "decision", "plan", "roadmap"
        ]
        
        # Operative Keywords
        self.operational_keywords = [
            "implementiere", "code", "funktion", "fix", "bug",
            "optimiere", "refactor", "test", "deploy",
            "implement", "function", "optimize", "refactor"
        ]
        
        # Entscheidungs-Keywords
        self.decision_keywords = [
            "soll", "sollen", "wie", "welcher", "welche", "wann",
            "should", "which", "when", "how"
        ]
        
        # Code-Modifikations-Keywords
        self.code_mod_keywords = [
            "implementiere methode", "greife auf datei zu", "ändere code",
            "modifizieren", "implementiere die methode",
            "implement method", "access file", "modify code"
        ]
    
    def classify(self, user_request: str) -> Dict[str, Any]:
        """
        Klassifiziere User Request
        
        Args:
            user_request: Natural Language Request
            
        Returns:
            Dict mit classification metadata
        """
        request_lower = user_request.lower()
        
        # Bestimme Request Type
        request_type = self._determine_request_type(request_lower)
        
        # Bestimme Complexity
        complexity = self._determine_complexity(user_request)
        
        # Bestimme Priority
        priority = self._determine_priority(user_request)
        
        # Berechne Confidence
        confidence = self._calculate_confidence(request_type, request_lower)
        
        return {
            "type": request_type.value,
            "complexity": complexity.value,
            "priority": priority.value,
            "confidence": confidence,
            "keywords_found": self._extract_keywords(request_lower),
            "original_request": user_request
        }
    
    def _determine_request_type(self, request_lower: str) -> RequestType:
        """Bestimme den Request Type"""
        # Code Modifikation hat höchste Priorität
        if any(keyword in request_lower for keyword in self.code_mod_keywords):
            return RequestType.CODE_MODIFICATION
        
        # Entscheidungsfragen
        if any(keyword in request_lower for keyword in self.decision_keywords):
            return RequestType.DECISION
        
        # Strategische Requests
        strategic_count = sum(1 for kw in self.strategic_keywords if kw in request_lower)
        operational_count = sum(1 for kw in self.operational_keywords if kw in request_lower)
        
        if strategic_count > operational_count:
            return RequestType.STRATEGIC
        elif operational_count > strategic_count:
            return RequestType.OPERATIONAL
        else:
            # Default: Operational bei Unklarheit
            return RequestType.OPERATIONAL
    
    def _determine_complexity(self, user_request: str) -> Complexity:
        """Bestimme die Komplexität"""
        factors = {
            "length": len(user_request.split()),
            "technical_terms": len([w for w in user_request.split() if w.lower() in ["api", "database", "security", "performance"]]),
            "multiple_actions": len(re.findall(r'und|and|&', user_request.lower()))
        }
        
        score = factors["length"] * 0.1 + factors["technical_terms"] * 0.3 + factors["multiple_actions"] * 0.2
        
        if score < 2:
            return Complexity.LOW
        elif score < 5:
            return Complexity.MEDIUM
        else:
            return Complexity.HIGH
    
    def _determine_priority(self, user_request: str) -> Priority:
        """Bestimme die Priorität"""
        urgent_keywords = ["urgent", "kritisch", "critical", "sofort", "asap"]
        high_keywords = ["wichtig", "important", "priority", "security"]
        
        request_lower = user_request.lower()
        
        if any(kw in request_lower for kw in urgent_keywords):
            return Priority.HIGH
        elif any(kw in request_lower for kw in high_keywords):
            return Priority.HIGH
        elif "security" in request_lower or "compliance" in request_lower:
            return Priority.HIGH
        else:
            return Priority.MEDIUM
    
    def _calculate_confidence(self, request_type: RequestType, request_lower: str) -> float:
        """Berechne Confidence der Klassifikation"""
        # Basis-Confidence
        confidence = 0.7
        
        # Bonus für klare Keywords
        if request_type == RequestType.CODE_MODIFICATION:
            confidence += 0.2
        elif request_type == RequestType.DECISION:
            confidence += 0.15
        elif request_type == RequestType.STRATEGIC:
            confidence += 0.1
        
        return min(confidence, 1.0)
    
    def _extract_keywords(self, request_lower: str) -> List[str]:
        """Extrahiere gefundene Keywords"""
        found = []
        
        for keyword in self.strategic_keywords + self.operational_keywords + self.decision_keywords:
            if keyword in request_lower:
                found.append(keyword)
        
        return found
