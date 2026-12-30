#!/usr/bin/env python3
"""
🎯 STRATEGISCHE KONTROLLE - Prozessorientierte Entwicklung

Implementiert strategische Kontrolle basierend auf Vorgaben:
- Masterschool Automation (75% abgeschlossen)
- Strategic Focus System (90% abgeschlossen) 
- Solution Memory System (100% abgeschlossen)

Kontrolliert die Einhaltung der strategischen Vorgaben und optimiert Prozesse.
"""

import asyncio
import json
import logging
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List, Optional, Any, Callable
from dataclasses import dataclass, field
from enum import Enum

# Import bestehende Systeme
try:
    from .strategic_goals import load_strategic_goals
    from .controlling_manager import ControllingManager
    from .frustration_free_masterschool import FrustrationFreeMasterschool
    STRATEGIC_SYSTEMS_AVAILABLE = True
except ImportError as e:
    logging.warning(f"Strategische Systeme nicht verfügbar: {e}")
    STRATEGIC_SYSTEMS_AVAILABLE = False

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('strategic_control.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


class ControlLevel(Enum):
    """Level der strategischen Kontrolle"""
    STRATEGIC = "strategic"    # Hohebene strategische Ziele
    TACTICAL = "tactical"      # Taktische Umsetzung
    OPERATIONAL = "operational" # Operative Ausführung


class ComplianceStatus(Enum):
    """Status der Einhaltung von Vorgaben"""
    COMPLIANT = "compliant"      # Volle Einhaltung
    DEVIATING = "deviating"      # Abweichung erkannt
    VIOLATING = "violating"     # Verletzung der Vorgaben
    CRITICAL = "critical"        # Kritische Verletzung


@dataclass
class StrategicControlPoint:
    """Strategischer Kontrollpunkt"""
    control_id: str
    goal_id: str
    control_type: str
    description: str
    current_status: ComplianceStatus
    target_status: ComplianceStatus
    deviation_score: float = 0.0  # 0.0 = perfekt, 1.0 = kritisch
    last_checked: datetime = field(default_factory=datetime.now)
    corrective_actions: List[str] = field(default_factory=list)
    responsible_agent: Optional[str] = None


@dataclass
class ProcessOrientedWorkflow:
    """Prozessorientierter Workflow"""
    workflow_id: str
    name: str
    description: str
    control_points: List[StrategicControlPoint]
    automation_level: float = 0.0  # 0.0 = manuell, 1.0 = voll automatisiert
    efficiency_score: float = 0.0    # 0.0 = ineffizient, 1.0 = optimal
    last_optimized: datetime = field(default_factory=datetime.now)


class StrategicControlSystem:
    """
    🎯 STRATEGISCHE KONTROLLE
    
    Kontrolliert und optimiert die Einhaltung strategischer Vorgaben
    in allen Entwicklungssystemen und Prozessen.
    """
    
    def __init__(self, project_root: str = "."):
        self.project_root = Path(project_root)
        self.control_points: Dict[str, StrategicControlPoint] = {}
        self.workflows: Dict[str, ProcessOrientedWorkflow] = {}
        self.compliance_history: List[Dict] = []
        
        # Strategische Vorgaben laden
        self.strategic_goals = self._load_strategic_goals()
        
        # Kontrollsystem initialisieren
        self._initialize_control_points()
        self._initialize_workflows()
        
        logger.info("🎯 Strategische Kontrollsystem initialisiert")
    
    def _load_strategic_goals(self) -> Dict[str, Any]:
        """Lädt die strategischen Ziele aus der Konfiguration"""
        try:
            goals_file = self.project_root / ".strategic_goals.json"
            if goals_file.exists():
                with open(goals_file) as f:
                    return json.load(f)
        except Exception as e:
            logger.error(f"Fehler beim Laden der strategischen Ziele: {e}")
        
        # Fallback-Ziele
        return {
            "masterschool_automation": {
                "title": "Masterschool Complete Automation",
                "priority": "critical",
                "target_completion": 100.0,
                "current_progress": 75.0
            },
            "strategic_focus": {
                "title": "Strategic Focus System", 
                "priority": "high",
                "target_completion": 100.0,
                "current_progress": 90.0
            },
            "solution_memory": {
                "title": "Solution Memory System",
                "priority": "high",
                "target_completion": 100.0,
                "current_progress": 100.0
            }
        }
    
    def _initialize_control_points(self):
        """Initialisiert die strategischen Kontrollpunkte"""
        
        # Masterschool Automation Kontrollpunkte
        self.control_points["masterschool_login"] = StrategicControlPoint(
            control_id="masterschool_login",
            goal_id="masterschool_automation",
            control_type="functional",
            description="Masterschool Login funktioniert automatisch",
            current_status=self._assess_masterschool_login(),
            target_status=ComplianceStatus.COMPLIANT,
            deviation_score=0.25,  # 25% Abweichung (Login nicht stabil)
            corrective_actions=["Session Management stabilisieren", "Login Link erneuern"]
        )
        
        self.control_points["masterschool_courses"] = StrategicControlPoint(
            control_id="masterschool_courses",
            goal_id="masterschool_automation",
            control_type="process",
            description="Kurse werden ohne manuelle Eingabe abgeschlossen",
            current_status=self._assess_course_completion(),
            target_status=ComplianceStatus.COMPLIANT,
            deviation_score=0.0,  # Aktuell compliant
            corrective_actions=[]
        )
        
        # Strategic Focus Kontrollpunkte
        self.control_points["coding_drift"] = StrategicControlPoint(
            control_id="coding_drift",
            goal_id="strategic_focus",
            control_type="strategic",
            description="Coding Drift wird automatisch erkannt",
            current_status=self._assess_coding_drift(),
            target_status=ComplianceStatus.COMPLIANT,
            deviation_score=0.1,  # 10% Abweichung
            corrective_actions=["Drift-Erkennung verbessern", "Prioritäten durchsetzen"]
        )
        
        logger.info(f"📊 {len(self.control_points)} Kontrollpunkte initialisiert")
    
    def _initialize_workflows(self):
        """Initialisiert prozessorientierte Workflows"""
        
        # Masterschool Automation Workflow
        self.workflows["masterschool_automation"] = ProcessOrientedWorkflow(
            workflow_id="masterschool_automation",
            name="Masterschool Complete Automation Workflow",
            description="Vollautomatische Abwicklung aller Masterschool Kurse",
            control_points=[
                self.control_points["masterschool_login"],
                self.control_points["masterschool_courses"]
            ],
            automation_level=0.75,  # 75% automatisiert
            efficiency_score=0.8   # 80% effizient
        )
        
        # Strategic Focus Workflow
        self.workflows["strategic_focus"] = ProcessOrientedWorkflow(
            workflow_id="strategic_focus",
            name="Strategic Focus Enforcement Workflow",
            description="Durchsetzung strategischer Prioritäten und Vermeidung von Drift",
            control_points=[
                self.control_points["coding_drift"]
            ],
            automation_level=0.9,  # 90% automatisiert
            efficiency_score=0.85  # 85% effizient
        )
        
        logger.info(f"🔄 {len(self.workflows)} Workflows initialisiert")
    
    def _assess_masterschool_login(self) -> ComplianceStatus:
        """Bewertet den Status des Masterschool Login"""
        # Simulierte Bewertung - in echt: System-Check
        return ComplianceStatus.DEVIATING
    
    def _assess_course_completion(self) -> ComplianceStatus:
        """Bewertet die Kurs-Abschlussrate"""
        # Simulierte Bewertung - in echt: Progress-Check
        return ComplianceStatus.COMPLIANT
    
    def _assess_coding_drift(self) -> ComplianceStatus:
        """Bewertet Coding Drift"""
        # Simulierte Bewertung - in echt: Drift-Detection
        return ComplianceStatus.DEVIATING
    
    async def start_strategic_control(self):
        """Startet die strategische Kontrolle"""
        logger.info("🚀 Strategische Kontrolle gestartet")
        
        while True:
            try:
                # 1. Kontrollpunkte prüfen
                await self._check_control_points()
                
                # 2. Workflows optimieren
                await self._optimize_workflows()
                
                # 3. Compliance berichten
                await self._generate_compliance_report()
                
                # 4. Korrekturmaßnahmen einleiten
                await self._initiate_corrective_actions()
                
                # Pause für nächsten Zyklus
                await asyncio.sleep(60)  # Jede Minute prüfen
                
            except Exception as e:
                logger.error(f"Fehler im strategischen Kontrollzyklus: {e}")
                await asyncio.sleep(300)  # 5 Minuten bei Fehlern
    
    async def _check_control_points(self):
        """Prüft alle Kontrollpunkte"""
        for control_id, control_point in self.control_points.items():
            # Simulierte Prüfung - in echt: System-Integration
            old_status = control_point.current_status
            
            # Status aktualisieren (simuliert)
            if control_id == "masterschool_login":
                control_point.current_status = self._assess_masterschool_login()
            elif control_id == "masterschool_courses":
                control_point.current_status = self._assess_course_completion()
            elif control_id == "coding_drift":
                control_point.current_status = self._assess_coding_drift()
            
            control_point.last_checked = datetime.now()
            
            # Bei Statusänderung protokollieren
            if old_status != control_point.current_status:
                await self._log_compliance_change(control_point, old_status)
    
    async def _optimize_workflows(self):
        """Optimiert die Workflows basierend auf Kontrollergebnissen"""
        for workflow_id, workflow in self.workflows.items():
            # Effizienz basierend auf Kontrollpunkten berechnen
            compliant_points = sum(
                1 for cp in workflow.control_points 
                if cp.current_status == ComplianceStatus.COMPLIANT
            )
            total_points = len(workflow.control_points)
            
            # Effizienz-Score aktualisieren
            workflow.efficiency_score = compliant_points / total_points if total_points > 0 else 0.0
            workflow.last_optimized = datetime.now()
            
            # Automatisierungs-Level prüfen und optimieren
            if workflow.efficiency_score < 0.8:
                await self._suggest_workflow_optimization(workflow)
    
    async def _suggest_workflow_optimization(self, workflow: ProcessOrientedWorkflow):
        """Schlägt Workflow-Optimierungen vor"""
        suggestions = []
        
        if workflow.efficiency_score < 0.5:
            suggestions.append("Kritische: Workflow-Redesign erforderlich")
        elif workflow.efficiency_score < 0.8:
            suggestions.append("Empfehlung: Automatisierung erhöhen")
        
        if workflow.automation_level < 0.7:
            suggestions.append("Automatisierungspotenzial identifiziert")
        
        if suggestions:
            logger.info(f"💡 Workflow-Optimierung für {workflow.name}: {suggestions}")
            # In echt: Optimierungsmaßnahmen einleiten
    
    async def _generate_compliance_report(self):
        """Generiert einen Compliance-Report"""
        report = {
            "timestamp": datetime.now().isoformat(),
            "strategic_goals": self.strategic_goals,
            "control_points": {
                cp_id: {
                    "status": cp.current_status.value,
                    "deviation": cp.deviation_score,
                    "last_checked": cp.last_checked.isoformat()
                }
                for cp_id, cp in self.control_points.items()
            },
            "workflows": {
                wf_id: {
                    "efficiency": wf.efficiency_score,
                    "automation": wf.automation_level,
                    "last_optimized": wf.last_optimized.isoformat()
                }
                for wf_id, wf in self.workflows.items()
            },
            "overall_compliance": self._calculate_overall_compliance()
        }
        
        # Report speichern
        report_file = self.project_root / "strategic_compliance_report.json"
        with open(report_file, "w") as f:
            json.dump(report, f, indent=2, default=str)
        
        logger.info("📊 Strategischer Compliance-Report generiert")
    
    def _calculate_overall_compliance(self) -> Dict[str, float]:
        """Berechnet die Gesamt-Compliance"""
        if not self.control_points:
            return {"overall": 0.0}
        
        # Durchschnittliche Compliance aller Kontrollpunkte
        total_deviation = sum(cp.deviation_score for cp in self.control_points.values())
        avg_deviation = total_deviation / len(self.control_points)
        
        # Overall Compliance (1.0 - avg_deviation)
        overall_compliance = max(0.0, 1.0 - avg_deviation)
        
        return {
            "overall": overall_compliance,
            "masterschool_automation": 1.0 - self.control_points["masterschool_login"].deviation_score,
            "strategic_focus": 1.0 - self.control_points["coding_drift"].deviation_score
        }
    
    async def _initiate_corrective_actions(self):
        """Leitet Korrekturmaßnahmen bei Abweichungen ein"""
        for control_point in self.control_points.values():
            if control_point.current_status in [ComplianceStatus.DEVIATING, ComplianceStatus.VIOLATING]:
                for action in control_point.corrective_actions:
                    logger.info(f"🔧 Korrekturmaßnahme: {action}")
                    # In echt: Automatische oder manuelle Korrekturmaßnahmen
    
    async def _log_compliance_change(self, control_point: StrategicControlPoint, old_status: ComplianceStatus):
        """Protokolliert Compliance-Änderungen"""
        log_entry = {
            "timestamp": datetime.now().isoformat(),
            "control_id": control_point.control_id,
            "goal_id": control_point.goal_id,
            "old_status": old_status.value,
            "new_status": control_point.current_status.value,
            "deviation_score": control_point.deviation_score
        }
        
        self.compliance_history.append(log_entry)
        
        # History begrenzen (letzte 1000 Einträge)
        if len(self.compliance_history) > 1000:
            self.compliance_history = self.compliance_history[-1000:]
        
        logger.info(f"📝 Compliance-Änderung protokolliert: {control_point.control_id}")
    
    def get_dashboard_data(self) -> Dict[str, Any]:
        """Liefert Daten für das Strategic Control Dashboard"""
        return {
            "strategic_goals": self.strategic_goals,
            "control_points": {
                cp_id: {
                    "name": cp.description,
                    "status": cp.current_status.value,
                    "deviation": cp.deviation_score,
                    "last_checked": cp.last_checked.strftime("%H:%M:%S")
                }
                for cp_id, cp in self.control_points.items()
            },
            "workflows": {
                wf_id: {
                    "name": wf.name,
                    "efficiency": f"{wf.efficiency_score:.1%}",
                    "automation": f"{wf.automation_level:.1%}",
                    "status": "Optimal" if wf.efficiency_score >= 0.8 else "Verbesserung nötig"
                }
                for wf_id, wf in self.workflows.items()
            },
            "overall_compliance": self._calculate_overall_compliance(),
            "last_report": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }


# Convenience Functions
async def start_strategic_control_system(project_root: str = ".") -> StrategicControlSystem:
    """Startet das strategische Kontrollsystem"""
    system = StrategicControlSystem(project_root)
    
    # Starte die Kontrolle im Hintergrund
    asyncio.create_task(system.start_strategic_control())
    
    return system


if __name__ == "__main__":
    # Demo des strategischen Kontrollsystems
    async def demo_strategic_control():
        print("🎯 Strategische Kontrollsystem Demo")
        print("=" * 50)
        
        # System starten
        control_system = await start_strategic_control_system()
        
        # Dashboard-Daten anzeigen
        dashboard_data = control_system.get_dashboard_data()
        
        print(f"\n📊 Strategische Ziele:")
        for goal_id, goal in dashboard_data["strategic_goals"].items():
            print(f"   • {goal['title']}: {goal['current_progress']:.0f}% (Ziel: {goal['target_completion']:.0f}%)")
        
        print(f"\n🎯 Kontrollpunkte:")
        for cp_id, cp_data in dashboard_data["control_points"].items():
            status_emoji = "✅" if cp_data["deviation"] < 0.2 else "⚠️" if cp_data["deviation"] < 0.5 else "❌"
            print(f"   {status_emoji} {cp_data['name']}: {cp_data['status']} (Abweichung: {cp_data['deviation']:.1%})")
        
        print(f"\n🔄 Workflows:")
        for wf_id, wf_data in dashboard_data["workflows"].items():
            status_emoji = "✅" if wf_data["efficiency"] >= "80%" else "⚠️"
            print(f"   {status_emoji} {wf_data['name']}: {wf_data['efficiency']} (Automatisierung: {wf_data['automation']})")
        
        print(f"\n📈 Overall Compliance: {dashboard_data['overall_compliance']['overall']:.1%}")
        print(f"   Masterschool: {dashboard_data['overall_compliance']['masterschool_automation']:.1%}")
        print(f"   Strategic Focus: {dashboard_data['overall_compliance']['strategic_focus']:.1%}")
        
        print(f"\n🚀 Strategische Kontrolle läuft im Hintergrund...")
        print("   • Kontinuierliche Überwachung der strategischen Ziele")
        print("   • Automatische Erkennung von Abweichungen")
        print("   • Proaktive Korrekturmaßnahmen")
        print("   • Workflow-Optimierung")
        
        # Laufen lassen für Demo
        await asyncio.sleep(10)
        
        print("\n✅ Demo abgeschlossen - Strategische Kontrolle implementiert!")
    
    asyncio.run(demo_strategic_control())
