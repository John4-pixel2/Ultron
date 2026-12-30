"""
🔌 MODULAR CONNECTORS - Tools bleiben unabhängig

Jedes Tool kann:
1. ALLEINE verwendet werden (standalone)
2. Über Connectors mit Unified Core verbunden werden (optional)
3. In eigenen Apps genutzt werden (public API)

Architecture:
- Tools wissen NICHT vom Core
- Core abonniert Tool-Events via Connectors
- Lose Kopplung durch Event-Bus Pattern
"""

import asyncio
import json
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Any, Callable, Set
import logging


logger = logging.getLogger(__name__)


@dataclass
class ToolEvent:
    """Event das von einem Tool gesendet wird"""
    event_type: str           # "skill_discovered", "research_complete", etc.
    tool_name: str            # Quelle des Events
    data: Dict[str, Any]      # Tool-spezifische Daten
    timestamp: datetime = field(default_factory=datetime.now)
    event_id: str = field(default_factory=lambda: f"evt_{datetime.now().timestamp()}")


class ToolConnector(ABC):
    """
    🔌 Abstrakter Connector für alle Tools
    
    Jeder Tool-spezifische Connector erbt davon.
    Tools bleiben unabhängig - nur der Connector kennt den Core.
    """
    
    def __init__(self, tool_instance: Any, unified_core: Optional[Any] = None):
        self.tool = tool_instance
        self.core = unified_core
        self.event_handlers: List[Callable[[ToolEvent], None]] = []
        self.is_connected = unified_core is not None
        
    @abstractmethod
    def connect(self) -> bool:
        """Verbinde Tool mit Unified Core"""
        pass
    
    @abstractmethod
    def disconnect(self):
        """Trenne Verbindung"""
        pass
    
    def emit_event(self, event: ToolEvent):
        """Sende Event an alle Handler (inkl. Core wenn verbunden)"""
        # Tool-Events werden geloggt (unabhängig von Core)
        self._log_event(event)
        
        # Wenn Core verbunden, forward event
        if self.core and hasattr(self.core, 'knowledge'):
            self._forward_to_core(event)
        
        # Call registered handlers
        for handler in self.event_handlers:
            try:
                handler(event)
            except Exception as e:
                logger.error(f"Event handler error: {e}")
    
    def _log_event(self, event: ToolEvent):
        """Logge Event lokal (Tool bleibt unabhängig)"""
        logger.info(f"[{event.tool_name}] {event.event_type}: {event.data.get('summary', '')}")
    
    def _forward_to_core(self, event: ToolEvent):
        """Forward Event an Unified Core"""
        # Wird von Subclasses implementiert
        pass
    
    def on_event(self, handler: Callable[[ToolEvent], None]):
        """Registriere Event-Handler (für User Apps)"""
        self.event_handlers.append(handler)


# ============================================================================
# RESEARCH LAB CONNECTOR
# ============================================================================

class ResearchLabConnector(ToolConnector):
    """
    🔬 Connector für Research Lab
    
    Ermöglicht:
    - Standalone: lab = BrowserUseLab()  ← Works alone
    - Connected:  connector = ResearchLabConnector(lab, core)
    - User App:   connector.on_event(my_handler)
    """
    
    def __init__(self, research_lab: Any, unified_core: Optional[Any] = None):
        super().__init__(research_lab, unified_core)
        self.discovered_frameworks: List[Dict] = []
        
    def connect(self) -> bool:
        """Verbinde Research Lab mit Core"""
        if not self.core:
            logger.warning("No Unified Core provided")
            return False
        
        # Wrap research methods to capture events
        self._wrap_research_method()
        
        self.is_connected = True
        logger.info("🔬 ResearchLab connected to Unified Core")
        return True
    
    def disconnect(self):
        """Trenne Verbindung"""
        self.is_connected = False
        self.core = None
        logger.info("🔬 ResearchLab disconnected")
    
    def _wrap_research_method(self):
        """Wrapper um Research-Methoden für Event-Capture"""
        if hasattr(self.tool, 'analyze_framework'):
            original_method = self.tool.analyze_framework
            
            def wrapped_analyze(*args, **kwargs):
                result = original_method(*args, **kwargs)
                
                # Emit event
                event = ToolEvent(
                    event_type="framework_analyzed",
                    tool_name="research_lab",
                    data={
                        "framework": kwargs.get('url', args[0] if args else 'unknown'),
                        "result": result,
                        "summary": f"Framework analysis complete"
                    }
                )
                self.emit_event(event)
                
                return result
            
            self.tool.analyze_framework = wrapped_analyze
    
    def _forward_to_core(self, event: ToolEvent):
        """Forward Research Events an Core"""
        if event.event_type == "framework_analyzed" and self.core:
            try:
                from .unified_strategic_core import ResearchFinding
                
                finding = ResearchFinding(
                    finding_id=f"research_{event.timestamp.timestamp()}",
                    title=event.data.get("framework", "Unknown"),
                    category="framework",
                    summary=event.data.get("summary", ""),
                    details=event.data.get("result", {}),
                    discovered_by="research_lab"
                )
                self.core.knowledge.add_finding(finding)
            except Exception as e:
                logger.error(f"Failed to forward to core: {e}")
    
    # Public API für User Apps
    def get_discovered_frameworks(self) -> List[Dict]:
        """Public API: Hole alle entdeckten Frameworks"""
        return self.discovered_frameworks
    
    def subscribe_to_discoveries(self, callback: Callable[[Dict], None]):
        """Public API: Abonniere neue Entdeckungen"""
        def handler(event: ToolEvent):
            if event.event_type == "framework_analyzed":
                callback(event.data)
        self.on_event(handler)


# ============================================================================
# SKILL HARVESTER CONNECTOR
# ============================================================================

class SkillHarvesterConnector(ToolConnector):
    """
    🌾 Connector für SkillHarvester
    
    Ermöglicht:
    - Standalone: harvester = SkillHarvester()  ← Works alone
    - Connected:  connector = SkillHarvesterConnector(harvester, core)
    - User App:   connector.on_skill_extracted(my_handler)
    """
    
    def __init__(self, skill_harvester: Any, unified_core: Optional[Any] = None):
        super().__init__(skill_harvester, unified_core)
        self.extracted_skills: List[Dict] = []
        
    def connect(self) -> bool:
        """Verbinde SkillHarvester mit Core"""
        if not self.core:
            logger.warning("No Unified Core provided")
            return False
        
        self._wrap_extraction_methods()
        
        self.is_connected = True
        logger.info("🌾 SkillHarvester connected to Unified Core")
        return True
    
    def disconnect(self):
        """Trenne Verbindung"""
        self.is_connected = False
        self.core = None
        logger.info("🌾 SkillHarvester disconnected")
    
    def _wrap_extraction_methods(self):
        """Wrapper um Extraction-Methoden"""
        if hasattr(self.tool, 'extract_skills'):
            original_extract = self.tool.extract_skills
            
            def wrapped_extract(*args, **kwargs):
                skills = original_extract(*args, **kwargs)
                
                # Emit event for each skill
                for skill in skills:
                    event = ToolEvent(
                        event_type="skill_extracted",
                        tool_name="skill_harvester",
                        data={
                            "skill_name": skill.get('name', 'unknown'),
                            "skill": skill,
                            "source": kwargs.get('source', 'unknown'),
                            "summary": f"Skill extracted: {skill.get('name', '')}"
                        }
                    )
                    self.emit_event(event)
                    self.extracted_skills.append(skill)
                
                return skills
            
            self.tool.extract_skills = wrapped_extract
    
    def _forward_to_core(self, event: ToolEvent):
        """Forward Skill Events an Core"""
        if event.event_type == "skill_extracted" and self.core:
            try:
                from .unified_strategic_core import Skill, SystemComponent
                
                skill_data = event.data.get("skill", {})
                skill = Skill(
                    skill_id=f"skill_{event.timestamp.timestamp()}",
                    name=skill_data.get("name", "Unknown"),
                    category=skill_data.get("category", "general"),
                    description=skill_data.get("description", ""),
                    source=SystemComponent.SKILL_HARVESTER,
                    source_reference=event.data.get("source", "unknown"),
                    confidence=skill_data.get("confidence", 0.5),
                    implementation=skill_data.get("implementation")
                )
                self.core.knowledge.add_skill(skill)
            except Exception as e:
                logger.error(f"Failed to forward skill to core: {e}")
    
    # Public API für User Apps
    def get_extracted_skills(self) -> List[Dict]:
        """Public API: Hole alle extrahierten Skills"""
        return self.extracted_skills
    
    def on_skill_extracted(self, callback: Callable[[Dict], None]):
        """Public API: Abonniere neue Skills"""
        def handler(event: ToolEvent):
            if event.event_type == "skill_extracted":
                callback(event.data.get("skill", {}))
        self.on_event(handler)
    
    def export_skills_to_json(self, path: str):
        """Public API: Exportiere Skills als JSON"""
        with open(path, 'w') as f:
            json.dump(self.extracted_skills, f, indent=2)


# ============================================================================
# AI UNIVERSITY CONNECTOR
# ============================================================================

class AIUniversityConnector(ToolConnector):
    """
    🎓 Connector für AI University
    
    Ermöglicht:
    - Standalone: university = AIEducator()  ← Works alone
    - Connected:  connector = AIUniversityConnector(university, core)
    - User App:   connector.on_certification(my_handler)
    """
    
    def __init__(self, ai_university: Any, unified_core: Optional[Any] = None):
        super().__init__(ai_university, unified_core)
        self.certifications: List[Dict] = []
        
    def connect(self) -> bool:
        """Verbinde AI University mit Core"""
        if not self.core:
            logger.warning("No Unified Core provided")
            return False
        
        self._wrap_certification_methods()
        
        self.is_connected = True
        logger.info("🎓 AI University connected to Unified Core")
        return True
    
    def disconnect(self):
        """Trenne Verbindung"""
        self.is_connected = False
        self.core = None
        logger.info("🎓 AI University disconnected")
    
    def _wrap_certification_methods(self):
        """Wrapper um Certification-Methoden"""
        if hasattr(self.tool, 'certify_skill'):
            original_certify = self.tool.certify_skill
            
            def wrapped_certify(*args, **kwargs):
                result = original_certify(*args, **kwargs)
                
                event = ToolEvent(
                    event_type="skill_certified",
                    tool_name="ai_university",
                    data={
                        "skill": kwargs.get('skill_name', args[0] if args else 'unknown'),
                        "level": result.get('level', 'beginner'),
                        "score": result.get('score', 0),
                        "summary": f"Skill certified: {result.get('level', 'unknown')}"
                    }
                )
                self.emit_event(event)
                self.certifications.append(result)
                
                return result
            
            self.tool.certify_skill = wrapped_certify
    
    def _forward_to_core(self, event: ToolEvent):
        """Forward Certification Events an Core"""
        if event.event_type == "skill_certified" and self.core:
            # Update skill confidence based on certification
            skill_name = event.data.get("skill", "")
            score = event.data.get("score", 0)
            
            # Find skill in knowledge graph
            for skill_id, skill in self.core.knowledge._skills.items():
                if skill.name == skill_name:
                    # Boost confidence based on certification score
                    skill.confidence = min(0.95, skill.confidence + (score / 100) * 0.1)
                    self.core.knowledge._save_all()
                    break
    
    # Public API für User Apps
    def get_certifications(self) -> List[Dict]:
        """Public API: Hole alle Zertifizierungen"""
        return self.certifications
    
    def on_certification(self, callback: Callable[[Dict], None]):
        """Public API: Abonniere neue Zertifizierungen"""
        def handler(event: ToolEvent):
            if event.event_type == "skill_certified":
                callback(event.data)
        self.on_event(handler)


# ============================================================================
# CONNECTOR MANAGER - Einfache Verwaltung aller Connectoren
# ============================================================================

class ConnectorManager:
    """
    📦 Verwaltet alle Tool-Connectoren
    
    Einfache API für User Apps:
        manager = ConnectorManager(core)  # oder ohne core für standalone
        manager.connect_research_lab(lab)
        manager.connect_skill_harvester(harvester)
    """
    
    def __init__(self, unified_core: Optional[Any] = None):
        self.core = unified_core
        self.connectors: Dict[str, ToolConnector] = {}
        
    def connect_research_lab(self, research_lab: Any) -> ResearchLabConnector:
        """Verbinde Research Lab"""
        connector = ResearchLabConnector(research_lab, self.core)
        connector.connect()
        self.connectors["research_lab"] = connector
        return connector
    
    def connect_skill_harvester(self, skill_harvester: Any) -> SkillHarvesterConnector:
        """Verbinde SkillHarvester"""
        connector = SkillHarvesterConnector(skill_harvester, self.core)
        connector.connect()
        self.connectors["skill_harvester"] = connector
        return connector
    
    def connect_ai_university(self, ai_university: Any) -> AIUniversityConnector:
        """Verbinde AI University"""
        connector = AIUniversityConnector(ai_university, self.core)
        connector.connect()
        self.connectors["ai_university"] = connector
        return connector
    
    def get_connector(self, name: str) -> Optional[ToolConnector]:
        """Hole Connector by name"""
        return self.connectors.get(name)
    
    def disconnect_all(self):
        """Trenne alle Verbindungen"""
        for name, connector in self.connectors.items():
            connector.disconnect()
        self.connectors.clear()
    
    def get_status(self) -> Dict[str, bool]:
        """Status aller Connectoren"""
        return {name: conn.is_connected for name, conn in self.connectors.items()}


# ============================================================================
# USAGE EXAMPLES - Wie User Apps die Tools nutzen
# ============================================================================

"""
📝 USAGE EXAMPLES:

## 1. STANDALONE (Tool arbeitet allein)
```python
from research_lab.browser_use_lab import BrowserUseLab

lab = BrowserUseLab()
result = lab.analyze_framework("https://github.com/langchain-ai/langchain")
print(result)  # Tool arbeitet völlig unabhängig
```

## 2. CONNECTED (Tool sendet Events an Core)
```python
from research_lab.browser_use_lab import BrowserUseLab
from src.core.connectors import ConnectorManager
from src.core.unified_strategic_core import UnifiedStrategicCore

# Core initialisieren
core = UnifiedStrategicCore()

# Tool und Manager
core = UnifiedStrategicCore()
manager = ConnectorManager(core)

lab = BrowserUseLab()
connector = manager.connect_research_lab(lab)

# Jetzt arbeitet lab normal, aber Events gehen auch an Core
result = lab.analyze_framework("https://github.com/...")
# → Event wird automatisch an Core weitergeleitet
```

## 3. USER APP (Eigene App nutzt Tool + Events)
```python
from research_lab.browser_use_lab import BrowserUseLab
from src.core.connectors import ResearchLabConnector

# Tool + Connector (ohne Core - nur für eigene App)
lab = BrowserUseLab()
connector = ResearchLabConnector(lab)  # Kein Core = standalone mode

# Eigener Event-Handler
def on_discovery(data):
    print(f"New framework discovered: {data['framework']}")
    # Eigene Logik hier...

connector.subscribe_to_discoveries(on_discovery)

# Jetzt arbeitet lab und ruft deinen Handler auf
lab.analyze_framework("https://github.com/...")
```
"""
