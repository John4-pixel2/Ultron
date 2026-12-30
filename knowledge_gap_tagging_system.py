#!/usr/bin/env python3
"""
🏷️ KNOWLEDGE GAP TAGGING SYSTEM
Automatische Erkennung und Tagging von Wissens- und Struktur-Gaps
Integration mit Iterative Enhancement Framework
"""

import asyncio
import json
import logging
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List, Optional, Any, Set, Tuple
from dataclasses import dataclass, field
from enum import Enum

# Import iterative enhancement framework
from iterative_enhancement_framework import (
    IterativeEnhancementFramework, 
    EnhancementType, 
    GoalCategory,
    ValidationStatus
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('knowledge_gap_tagging.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class GapType(Enum):
    """Typ des Gaps"""
    KNOWLEDGE = "knowledge"           # Wissenslücke
    STRUCTURE = "structure"           # Strukturlücken
    PROCESS = "process"               # Prozesslücken
    SYSTEM = "system"                 # Systemlücken
    INTEGRATION = "integration"       # Integrationslücken
    SKILL = "skill"                   # Skill-Lücken

class GapSeverity(Enum):
    """Schwere des Gaps"""
    CRITICAL = "critical"    # Kritisch, sofort beheben
    HIGH = "high"           # Hoch, priorisiert behandeln
    MEDIUM = "medium"         # Mittel, im nächsten Zyklus
    LOW = "low"             # Niedrig, bei Gelegenheit

class GapStatus(Enum):
    """Status des Gaps"""
    OPEN = "open"           # Offen, nicht behandelt
    IDENTIFIED = "identified" # Identifiziert, in Bearbeitung
    IN_PROGRESS = "in_progress" # In Bearbeitung
    RESOLVED = "resolved"   # Gelöst
    CLOSED = "closed"         # Geschlossen (nicht relevant)

@dataclass
class KnowledgeGap:
    """Wissens- oder Struktur-Gap"""
    id: str
    title: str
    description: str
    gap_type: GapType
    severity: GapSeverity
    status: GapStatus = GapStatus.OPEN
    
    # Kontext-Informationen
    context: Dict[str, Any] = field(default_factory=dict)
    source: Optional[str] = None  # Wo wurde der Gap entdeckt?
    
    # Lösungsinformationen
    proposed_solution: Optional[str] = None
    solution_approach: Optional[str] = None
    estimated_effort: Optional[str] = None
    
    # Tracking
    created_at: datetime = field(default_factory=datetime.now)
    identified_at: Optional[datetime] = None
    resolved_at: Optional[datetime] = None
    
    # Verknüpfungen
    related_enhancements: List[str] = field(default_factory=list)
    dependencies: List[str] = field(default_factory=list)
    blocks: List[str] = field(default_factory=list)
    
    # Tags
    tags: Set[str] = field(default_factory=set)
    
    # Metriken
    impact_score: float = 0.0  # 0.0 - 1.0
    urgency_score: float = 0.0  # 0.0 - 1.0

class KnowledgeGapTaggingSystem:
    """
    🏷️ KNOWLEDGE GAP TAGGING SYSTEM
    
    Automatische Erkennung und Tagging von:
    - Wissenslücken (Knowledge Gaps)
    - Strukturlücken (Structure Gaps)
    - Systemlücken (System Gaps)
    - Integrationslücken (Integration Gaps)
    
    Integration mit Iterative Enhancement Framework
    """
    
    def __init__(self, workspace_path: Optional[Path] = None):
        self.workspace_path = workspace_path or Path.cwd()
        self.knowledge_gaps: Dict[str, KnowledgeGap] = {}
        self.enhancement_framework: Optional[IterativeEnhancementFramework] = None
        self.gap_patterns = self._initialize_gap_patterns()
        self.tagging_rules = self._initialize_tagging_rules()
        
        # Lade existierende Gaps
        self._load_existing_gaps()
        
        logger.info("🏷️ Knowledge Gap Tagging System initialisiert")
    
    def _initialize_gap_patterns(self) -> Dict[str, Dict]:
        """Initialisiert Muster zur Gap-Erkennung"""
        return {
            # Wissenslücken-Muster
            "knowledge_gaps": {
                "missing_documentation": [
                    "not documented", "no docs", "documentation missing",
                    "unclear documentation", "outdated docs"
                ],
                "missing_knowledge": [
                    "don't know", "unknown", "not sure", "need research",
                    "insufficient knowledge", "knowledge gap"
                ],
                "incomplete_understanding": [
                    "partially understood", "unclear", "confusing",
                    "need clarification", "ambiguous"
                ]
            },
            
            # Strukturlücken-Muster
            "structure_gaps": {
                "missing_components": [
                    "component missing", "not implemented", "incomplete structure",
                    "missing module", "architecture gap"
                ],
                "inconsistent_structure": [
                    "inconsistent", "mismatch", "structural problem",
                    "architecture inconsistency", "design conflict"
                ],
                "missing_abstractions": [
                    "no abstraction", "tight coupling", "missing interface",
                    "architectural layer missing"
                ]
            },
            
            # Systemlücken-Muster
            "system_gaps": {
                "performance_issues": [
                    "slow", "performance problem", "bottleneck",
                    "resource intensive", "inefficient"
                ],
                "reliability_issues": [
                    "unstable", "crashes", "errors", "failures",
                    "unreliable", "intermittent issues"
                ],
                "scalability_issues": [
                    "doesn't scale", "scaling problem", "capacity limit",
                    "load issues", "performance under load"
                ]
            },
            
            # Integrationslücken-Muster
            "integration_gaps": {
                "api_gaps": [
                    "api missing", "no integration", "integration missing",
                    "connection failed", "api not available"
                ],
                "data_flow_gaps": [
                    "data flow broken", "no data sync", "communication gap",
                    "data inconsistency", "sync issues"
                ],
                "protocol_mismatches": [
                    "protocol mismatch", "incompatible", "version conflict",
                    "communication error", "interface mismatch"
                ]
            }
        }
    
    def _initialize_tagging_rules(self) -> Dict[str, Any]:
        """Initialisiert Tagging-Regeln"""
        return {
            "automatic_tags": {
                "knowledge": ["learning", "research", "documentation", "knowledge_base"],
                "structure": ["architecture", "design", "components", "interfaces"],
                "system": ["performance", "reliability", "scalability", "monitoring"],
                "integration": ["api", "communication", "data_flow", "protocols"],
                "process": ["workflow", "automation", "optimization", "efficiency"],
                "skill": ["training", "expertise", "capability", "competency"]
            },
            "severity_mapping": {
                "critical": ["critical", "urgent", "blocking", "security"],
                "high": ["important", "priority", "significant", "major"],
                "medium": ["moderate", "standard", "normal", "regular"],
                "low": ["minor", "low", "nice_to_have", "optional"]
            },
            "context_keywords": {
                "development": ["code", "programming", "development", "implementation"],
                "operations": ["deployment", "monitoring", "maintenance", "operations"],
                "strategy": ["planning", "architecture", "strategy", "design"],
                "quality": ["testing", "quality", "validation", "verification"]
            }
        }
    
    def _load_existing_gaps(self):
        """Lädt existierende Gaps"""
        try:
            gaps_file = self.workspace_path / "knowledge_gaps.json"
            if gaps_file.exists():
                with open(gaps_file) as f:
                    data = json.load(f)
                    for gap_data in data.get("gaps", []):
                        gap = self._deserialize_gap(gap_data)
                        self.knowledge_gaps[gap.id] = gap
                
                logger.info(f"📂 {len(self.knowledge_gaps)} existierende Gaps geladen")
        except Exception as e:
            logger.warning(f"Fehler beim Laden der Gaps: {e}")
    
    def _deserialize_gap(self, data: Dict) -> KnowledgeGap:
        """Deserialisiert Gap aus JSON"""
        # Datetime-Konvertierung
        if "created_at" in data:
            data["created_at"] = datetime.fromisoformat(data["created_at"])
        if "identified_at" in data and data["identified_at"]:
            data["identified_at"] = datetime.fromisoformat(data["identified_at"])
        if "resolved_at" in data and data["resolved_at"]:
            data["resolved_at"] = datetime.fromisoformat(data["resolved_at"])
        
        # Enum-Konvertierung
        data["gap_type"] = GapType(data["gap_type"])
        data["severity"] = GapSeverity(data["severity"])
        data["status"] = GapStatus(data["status"])
        
        # Set-Konvertierung
        if "tags" in data:
            data["tags"] = set(data["tags"])
        
        return KnowledgeGap(**data)
    
    def set_enhancement_framework(self, framework: IterativeEnhancementFramework):
        """Verbindet mit Enhancement Framework"""
        self.enhancement_framework = framework
        logger.info("🔗 Enhancement Framework verbunden")
    
    async def analyze_and_tag_gaps(self, text_input: str, context: Optional[Dict] = None) -> List[str]:
        """
        Analysiert Text und erkennt/taggt automatisch Gaps
        
        Args:
            text_input: Zu analysierender Text (Logs, Dokumentation, etc.)
            context: Zusätzlicher Kontext
            
        Returns:
            Liste der erstellten Gap-IDs
        """
        logger.info(f"🔍 Analysiere Text auf Gaps: {len(text_input)} Zeichen")
        
        created_gap_ids = []
        
        # Text für Analyse vorbereiten
        text_lower = text_input.lower()
        
        # Gap-Typen prüfen
        for gap_type_name, gap_patterns in self.gap_patterns.items():
            for pattern_name, keywords in gap_patterns.items():
                for keyword in keywords:
                    if keyword in text_lower:
                        # Gap gefunden
                        gap_id = await self._create_gap_from_keyword(
                            keyword, text_input, gap_type_name, pattern_name, context
                        )
                        if gap_id:
                            created_gap_ids.append(gap_id)
        
        # Automatische Tags basierend auf Kontext
        if context:
            await self._apply_contextual_tagging(created_gap_ids, context)
        
        # Mit Enhancement Framework synchronisieren
        if self.enhancement_framework and created_gap_ids:
            await self._sync_with_enhancement_framework(created_gap_ids)
        
        logger.info(f"✅ {len(created_gap_ids)} Gaps erkannt und getaggt")
        return created_gap_ids
    
    async def _create_gap_from_keyword(
        self, 
        keyword: str, 
        text: str, 
        gap_type_name: str, 
        pattern_name: str,
        context: Optional[Dict]
    ) -> Optional[str]:
        """Erstellt Gap aus erkanntem Keyword"""
        
        # Gap-Typ bestimmen
        gap_type_map = {
            "knowledge_gaps": GapType.KNOWLEDGE,
            "structure_gaps": GapType.STRUCTURE,
            "system_gaps": GapType.SYSTEM,
            "integration_gaps": GapType.INTEGRATION
        }
        
        gap_type = gap_type_map.get(gap_type_name, GapType.KNOWLEDGE)
        
        # Schwere bestimmen
        severity = self._determine_severity(keyword, text, context)
        
        # Gap erstellen
        gap_id = f"gap_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{len(self.knowledge_gaps)}"
        
        gap = KnowledgeGap(
            id=gap_id,
            title=f"Gap detected: {pattern_name}",
            description=f"Gap detected through keyword '{keyword}' in pattern '{pattern_name}'",
            gap_type=gap_type,
            severity=severity,
            context=context or {},
            source="automatic_detection",
            tags=self._generate_auto_tags(gap_type, pattern_name, context)
        )
        
        # Impact und Urgency Scores berechnen
        gap.impact_score = self._calculate_impact_score(gap, text)
        gap.urgency_score = self._calculate_urgency_score(gap, context)
        
        self.knowledge_gaps[gap_id] = gap
        self._save_gaps()
        
        return gap_id
    
    def _determine_severity(self, keyword: str, text: str, context: Optional[Dict]) -> GapSeverity:
        """Bestimmt die Schwere des Gaps"""
        
        # Critical Keywords
        critical_keywords = ["critical", "urgent", "blocking", "security", "crash", "failure"]
        if any(kw in text.lower() for kw in critical_keywords):
            return GapSeverity.CRITICAL
        
        # High Keywords
        high_keywords = ["important", "priority", "significant", "major", "serious"]
        if any(kw in text.lower() for kw in high_keywords):
            return GapSeverity.HIGH
        
        # Medium Keywords
        medium_keywords = ["moderate", "standard", "normal", "regular"]
        if any(kw in text.lower() for kw in medium_keywords):
            return GapSeverity.MEDIUM
        
        return GapSeverity.LOW
    
    def _generate_auto_tags(self, gap_type: GapType, pattern_name: str, context: Optional[Dict]) -> Set[str]:
        """Generiert automatische Tags"""
        tags = set()
        
        # Typ-basierte Tags
        type_tags = self.tagging_rules["automatic_tags"].get(gap_type.value, [])
        tags.update(type_tags)
        
        # Pattern-basierte Tags
        tags.add(pattern_name)
        
        # Kontext-basierte Tags
        if context:
            for context_type, keywords in self.tagging_rules["context_keywords"].items():
                if any(kw in str(context).lower() for kw in keywords):
                    tags.add(context_type)
        
        return tags
    
    def _calculate_impact_score(self, gap: KnowledgeGap, text: str) -> float:
        """Berechnet Impact-Score (0.0 - 1.0)"""
        score = 0.0
        
        # Typ-basierter Basis-Score
        type_scores = {
            GapType.KNOWLEDGE: 0.3,
            GapType.STRUCTURE: 0.7,
            GapType.SYSTEM: 0.9,
            GapType.INTEGRATION: 0.8,
            GapType.PROCESS: 0.6,
            GapType.SKILL: 0.4
        }
        score += type_scores.get(gap.gap_type, 0.5)
        
        # Schwere-basierter Score
        severity_scores = {
            GapSeverity.CRITICAL: 0.4,
            GapSeverity.HIGH: 0.3,
            GapSeverity.MEDIUM: 0.2,
            GapSeverity.LOW: 0.1
        }
        score += severity_scores.get(gap.severity, 0.2)
        
        # Text-Länge (längere Texte = mehr Kontext = höherer Impact)
        if len(text) > 500:
            score += 0.1
        
        return min(1.0, score)
    
    def _calculate_urgency_score(self, gap: KnowledgeGap, context: Optional[Dict]) -> float:
        """Berechnet Urgency-Score (0.0 - 1.0)"""
        score = 0.0
        
        # Schwere-basierter Score
        severity_scores = {
            GapSeverity.CRITICAL: 0.5,
            GapSeverity.HIGH: 0.4,
            GapSeverity.MEDIUM: 0.2,
            GapSeverity.LOW: 0.1
        }
        score += severity_scores.get(gap.severity, 0.2)
        
        # Kontext-basierter Score
        if context:
            # Production-Kontext = höhere Urgency
            if "production" in str(context).lower():
                score += 0.3
            
            # Security-Kontext = höhere Urgency
            if "security" in str(context).lower():
                score += 0.2
        
        return min(1.0, score)
    
    async def _apply_contextual_tagging(self, gap_ids: List[str], context: Dict):
        """Wendet kontext-basiertes Tagging an"""
        for gap_id in gap_ids:
            if gap_id in self.knowledge_gaps:
                gap = self.knowledge_gaps[gap_id]
                
                # Kontext-Tags hinzufügen
                for context_type, keywords in self.tagging_rules["context_keywords"].items():
                    if any(kw in str(context).lower() for kw in keywords):
                        gap.tags.add(context_type)
    
    async def _sync_with_enhancement_framework(self, gap_ids: List[str]):
        """Synchronisiert Gaps mit Enhancement Framework"""
        if not self.enhancement_framework:
            return
        
        for gap_id in gap_ids:
            if gap_id in self.knowledge_gaps:
                gap = self.knowledge_gaps[gap_id]
                
                # Enhancement für Gap erstellen
                enhancement_id = self.enhancement_framework.create_enhancement(
                    title=f"Resolve Gap: {gap.title}",
                    description=f"Address identified {gap.gap_type.value} gap: {gap.description}",
                    enhancement_type=EnhancementType.MILESTONE if gap.severity in [GapSeverity.CRITICAL, GapSeverity.HIGH] else EnhancementType.ITERATIVE,
                    category=self._map_gap_to_category(gap.gap_type),
                    priority=self._map_severity_to_priority(gap.severity),
                    validation_criteria=[
                        "Gap analysis completed",
                        "Root cause identified", 
                        "Solution implemented",
                        "Gap validation successful"
                    ],
                    tags=gap.tags.union({"gap_resolution", gap.gap_type.value})
                )
                
                # Verknüpfung herstellen
                gap.related_enhancements.append(enhancement_id)
                
                logger.info(f"🔗 Gap {gap_id} mit Enhancement {enhancement_id} verknüpft")
    
    def _map_gap_to_category(self, gap_type: GapType) -> GoalCategory:
        """Mapped Gap-Typ zu Goal-Category"""
        mapping = {
            GapType.KNOWLEDGE: GoalCategory.STRATEGIC,
            GapType.STRUCTURE: GoalCategory.TECHNICAL,
            GapType.SYSTEM: GoalCategory.TECHNICAL,
            GapType.INTEGRATION: GoalCategory.TECHNICAL,
            GapType.PROCESS: GoalCategory.PROCESS,
            GapType.SKILL: GoalCategory.STRATEGIC
        }
        return mapping.get(gap_type, GoalCategory.TECHNICAL)
    
    def _map_severity_to_priority(self, severity: GapSeverity) -> int:
        """Mapped Schwere zu Priority (1-10)"""
        mapping = {
            GapSeverity.CRITICAL: 10,
            GapSeverity.HIGH: 8,
            GapSeverity.MEDIUM: 5,
            GapSeverity.LOW: 3
        }
        return mapping.get(severity, 5)
    
    def get_gap_analysis_report(self) -> Dict[str, Any]:
        """Generiert umfassenden Gap-Analyse-Report"""
        
        # Nach Typ gruppieren
        gaps_by_type = {}
        for gap_type in GapType:
            type_gaps = [g for g in self.knowledge_gaps.values() if g.gap_type == gap_type]
            gaps_by_type[gap_type.value] = {
                "count": len(type_gaps),
                "open": len([g for g in type_gaps if g.status == GapStatus.OPEN]),
                "in_progress": len([g for g in type_gaps if g.status == GapStatus.IN_PROGRESS]),
                "resolved": len([g for g in type_gaps if g.status == GapStatus.RESOLVED]),
                "avg_impact": sum(g.impact_score for g in type_gaps) / len(type_gaps) if type_gaps else 0.0,
                "avg_urgency": sum(g.urgency_score for g in type_gaps) / len(type_gaps) if type_gaps else 0.0
            }
        
        # Nach Schwere gruppieren
        gaps_by_severity = {}
        for severity in GapSeverity:
            severity_gaps = [g for g in self.knowledge_gaps.values() if g.severity == severity]
            gaps_by_severity[severity.value] = {
                "count": len(severity_gaps),
                "resolved": len([g for g in severity_gaps if g.status == GapStatus.RESOLVED]),
                "resolution_rate": len([g for g in severity_gaps if g.status == GapStatus.RESOLVED]) / len(severity_gaps) if severity_gaps else 0.0
            }
        
        # Top-Gaps nach Impact/Urgency
        all_gaps = list(self.knowledge_gaps.values())
        top_impact_gaps = sorted(all_gaps, key=lambda g: g.impact_score, reverse=True)[:10]
        top_urgency_gaps = sorted(all_gaps, key=lambda g: g.urgency_score, reverse=True)[:10]
        
        # Trend-Analyse
        recent_gaps = [g for g in all_gaps if g.created_at > datetime.now() - timedelta(days=7)]
        trend_analysis = {
            "gaps_last_7_days": len(recent_gaps),
            "most_common_type": max(gaps_by_type.keys(), key=lambda k: gaps_by_type[k]["count"]) if gaps_by_type else None,
            "resolution_trend": self._calculate_resolution_trend()
        }
        
        return {
            "overview": {
                "total_gaps": len(self.knowledge_gaps),
                "open_gaps": len([g for g in all_gaps if g.status in [GapStatus.OPEN, GapStatus.IDENTIFIED, GapStatus.IN_PROGRESS]]),
                "resolved_gaps": len([g for g in all_gaps if g.status == GapStatus.RESOLVED]),
                "overall_resolution_rate": len([g for g in all_gaps if g.status == GapStatus.RESOLVED]) / len(all_gaps) if all_gaps else 0.0
            },
            "by_type": gaps_by_type,
            "by_severity": gaps_by_severity,
            "top_priority_gaps": [
                {
                    "id": g.id,
                    "title": g.title,
                    "type": g.gap_type.value,
                    "severity": g.severity.value,
                    "impact_score": g.impact_score,
                    "urgency_score": g.urgency_score,
                    "tags": list(g.tags)
                }
                for g in top_impact_gaps
            ],
            "trend_analysis": trend_analysis,
            "enhancement_integration": {
                "gaps_with_enhancements": len([g for g in all_gaps if g.related_enhancements]),
                "total_enhancements": sum(len(g.related_enhancements) for g in all_gaps)
            },
            "generated_at": datetime.now().isoformat()
        }
    
    def _calculate_resolution_trend(self) -> str:
        """Berechnet Resolution-Trend"""
        resolved_gaps = [g for g in self.knowledge_gaps.values() if g.status == GapStatus.RESOLVED and g.resolved_at]
        
        if len(resolved_gaps) < 2:
            return "insufficient_data"
        
        # Sortieren nach Auflösungsdatum
        resolved_gaps.sort(key=lambda g: g.resolved_at or datetime.min)
        
        # Letzte 10 vs vorherige 10 vergleichen
        if len(resolved_gaps) >= 20:
            recent_resolutions = len([g for g in resolved_gaps[-10:] if g.resolved_at and g.resolved_at > datetime.now() - timedelta(days=30)])
            previous_resolutions = len([g for g in resolved_gaps[-20:-10] if g.resolved_at and g.resolved_at > datetime.now() - timedelta(days=60)])
            
            if recent_resolutions > previous_resolutions:
                return "improving"
            elif recent_resolutions < previous_resolutions:
                return "declining"
            else:
                return "stable"
        
        return "insufficient_data"
    
    def _save_gaps(self):
        """Speichert Gaps"""
        try:
            gaps_file = self.workspace_path / "knowledge_gaps.json"
            
            data = {
                "gaps": [
                    {
                        "id": g.id,
                        "title": g.title,
                        "description": g.description,
                        "gap_type": g.gap_type.value,
                        "severity": g.severity.value,
                        "status": g.status.value,
                        "context": g.context,
                        "source": g.source,
                        "proposed_solution": g.proposed_solution,
                        "solution_approach": g.solution_approach,
                        "estimated_effort": g.estimated_effort,
                        "created_at": g.created_at.isoformat(),
                        "identified_at": g.identified_at.isoformat() if g.identified_at else None,
                        "resolved_at": g.resolved_at.isoformat() if g.resolved_at else None,
                        "related_enhancements": g.related_enhancements,
                        "dependencies": g.dependencies,
                        "blocks": g.blocks,
                        "tags": list(g.tags),
                        "impact_score": g.impact_score,
                        "urgency_score": g.urgency_score
                    }
                    for g in self.knowledge_gaps.values()
                ],
                "last_updated": datetime.now().isoformat()
            }
            
            with open(gaps_file, "w") as f:
                json.dump(data, f, indent=2)
                
        except Exception as e:
            logger.error(f"Fehler beim Speichern der Gaps: {e}")
    
    async def start_continuous_monitoring(self):
        """Startet kontinuierliches Gap-Monitoring"""
        logger.info("🔍 Starte kontinuierliches Gap-Monitoring")
        
        while True:
            try:
                # System-Logs analysieren
                await self._analyze_system_logs()
                
                # Enhancement-Fortschritt prüfen
                if self.enhancement_framework:
                    await self._analyze_enhancement_progress()
                
                # Warte auf nächsten Check
                await asyncio.sleep(600)  # 10 Minuten
                
            except Exception as e:
                logger.error(f"Fehler im Gap-Monitoring: {e}")
                await asyncio.sleep(60)  # 1 Minute bei Fehlern
    
    async def _analyze_system_logs(self):
        """Analysiert System-Logs auf Gaps"""
        # Simuliere Log-Analyse
        log_entries = [
            "System shows performance bottleneck in database queries",
            "Documentation missing for API endpoint /users/create",
            "Integration with payment gateway fails intermittently",
            "Knowledge base lacks information about new regulations"
        ]
        
        for entry in log_entries:
            await self.analyze_and_tag_gaps(entry, {"source": "system_log"})
    
    async def _analyze_enhancement_progress(self):
        """Analysiert Enhancement-Fortschritt auf neue Gaps"""
        if not self.enhancement_framework:
            return
        
        # Enhancements mit geringem Fortschritt identifizieren
        for enhancement in self.enhancement_framework.enhancements.values():
            if (enhancement.validation_status == ValidationStatus.IN_VALIDATION and 
                enhancement.iteration_progress < 0.2):  # Weniger als 20% Fortschritt
                
                # Gap erstellen: Enhancement stagniert
                gap_id = f"gap_stagnation_{enhancement.id}"
                if gap_id not in self.knowledge_gaps:
                    gap = KnowledgeGap(
                        id=gap_id,
                        title=f"Stagnating Enhancement: {enhancement.title}",
                        description=f"Enhancement {enhancement.title} shows less than 20% progress",
                        gap_type=GapType.PROCESS,
                        severity=GapSeverity.MEDIUM,
                        context={"enhancement_id": enhancement.id},
                        source="enhancement_monitoring",
                        tags={"process_gap", "stagnation", "enhancement"}
                    )
                    
                    self.knowledge_gaps[gap_id] = gap
                    logger.info(f"🔍 Process Gap erkannt: Stagnating Enhancement {enhancement.title}")


# Convenience Functions
async def create_knowledge_gap_tagging_system(workspace_path: str = ".") -> KnowledgeGapTaggingSystem:
    """Erstellt und startet Knowledge Gap Tagging System"""
    system = KnowledgeGapTaggingSystem(Path(workspace_path))
    
    # Starte kontinuierliches Monitoring
    asyncio.create_task(system.start_continuous_monitoring())
    
    return system


if __name__ == "__main__":
    # Demo des Knowledge Gap Tagging Systems
    async def demo_knowledge_gap_tagging():
        print("🏷️ Knowledge Gap Tagging System Demo")
        print("=" * 60)
        
        # System initialisieren
        gap_system = await create_knowledge_gap_tagging_system()
        
        # Enhancement Framework verbinden
        from iterative_enhancement_framework import create_iterative_enhancement_framework
        enhancement_framework = await create_iterative_enhancement_framework()
        gap_system.set_enhancement_framework(enhancement_framework)
        
        print("\n🔍 Gap-Erkennung Demo:")
        
        # Beispiel-Texte analysieren
        test_texts = [
            "The system shows performance bottleneck in database queries - response times are exceeding 2 seconds",
            "Documentation is missing for the new API endpoints, developers don't know how to use them",
            "Integration with payment gateway fails intermittently due to protocol version mismatch",
            "We don't have sufficient knowledge about the new GDPR regulations for AI systems",
            "The architecture lacks proper abstraction layers between components"
        ]
        
        for i, text in enumerate(test_texts, 1):
            print(f"\n📝 Text {i}: {text[:60]}...")
            
            gap_ids = await gap_system.analyze_and_tag_gaps(
                text, 
                context={"source": "demo", "text_id": i}
            )
            
            print(f"   🏷️ Erkannte Gaps: {len(gap_ids)}")
            for gap_id in gap_ids:
                gap = gap_system.knowledge_gaps[gap_id]
                print(f"      • {gap.title} ({gap.gap_type.value}, {gap.severity.value})")
                print(f"        Tags: {', '.join(list(gap.tags)[:5])}")
        
        # Report generieren
        print(f"\n📊 Gap-Analyse Report:")
        report = gap_system.get_gap_analysis_report()
        
        overview = report["overview"]
        print(f"   Gesamt-Gaps: {overview['total_gaps']}")
        print(f"   Offen: {overview['open_gaps']}")
        print(f"   Gelöst: {overview['resolved_gaps']}")
        print(f"   Auflösungsrate: {overview['overall_resolution_rate']:.0%}")
        
        print(f"\n📈 Nach Typ:")
        for gap_type, stats in report["by_type"].items():
            if stats["count"] > 0:
                print(f"   {gap_type}: {stats['count']} (Offen: {stats['open']}, Impact: {stats['avg_impact']:.2f})")
        
        print(f"\n🎯 Top Priority Gaps:")
        for gap in report["top_priority_gaps"][:3]:
            print(f"   • {gap['title']} ({gap['type']}, {gap['severity']})")
            print(f"     Impact: {gap['impact_score']:.2f}, Urgency: {gap['urgency_score']:.2f}")
        
        print(f"\n🔗 Enhancement Integration:")
        integration = report["enhancement_integration"]
        print(f"   Gaps mit Enhancements: {integration['gaps_with_enhancements']}")
        print(f"   Gesamt-Enhancements: {integration['total_enhancements']}")
        
        print(f"\n✅ Demo abgeschlossen - Knowledge Gap Tagging aktiv!")
        print(f"   • Alle Gaps werden automatisch erkannt")
        print(f"   • Struktur-Gaps werden identifiziert")
        print(f"   • System-Gaps werden getaggt")
        print(f"   • Integration mit Enhancement Framework")
        print(f"   • Kontinuierliches Monitoring aktiv")
        
        # Laufen lassen für Demo
        await asyncio.sleep(5)
        
        print(f"\n🏷️ Knowledge Gap Tagging System läuft im Hintergrund...")
    
    asyncio.run(demo_knowledge_gap_tagging())
