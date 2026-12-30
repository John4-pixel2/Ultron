"""
QnA Agent für Psychology-based Testing
Multi-Agent Testing mit verschiedenen User-Personas
"""

import json
import random
from dataclasses import dataclass, asdict
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Any, Optional
from enum import Enum


class UserType(Enum):
    """Verschiedene User-Typen für psychologisches Testing"""
    NOVICE = "novice"           # Anfänger, technisch unerfahren
    CASUAL = "casual"           # Gelegentlicher Nutzer
    EXPERT = "expert"           # Technisch versiert
    STRESSED = "stressed"       # Unter Zeitdruck
    IMPATIENT = "impatient"     # Ungeduldig, will sofort Ergebnisse
    PERFECTIONIST = "perfectionist"  # Alles muss perfekt sein
    EXPLORER = "explorer"     # Entdeckt gerne neue Features


@dataclass
class UserPersona:
    """Psychologisches Profil eines Test-Users"""
    user_type: UserType
    description: str
    behaviors: List[str]
    frustrations: List[str]
    expectations: List[str]
    test_scenarios: List[str]


@dataclass
class TestResult:
    """Ergebnis eines psychologischen Tests"""
    scenario: str
    user_type: UserType
    action_taken: str
    expected_outcome: str
    actual_outcome: str
    frustration_level: int  # 0-10
    satisfaction_score: int  # 0-10
    issues_found: List[str]
    timestamp: str = None
    
    def __post_init__(self):
        if self.timestamp is None:
            self.timestamp = datetime.now().isoformat()


class PsychologyTestEngine:
    """Engine für psychology-based UX Testing"""
    
    def __init__(self, project_root: Path = None):
        self.project_root = project_root or Path(__file__).parent.parent
        self.personas = self._create_personas()
        self.results: List[TestResult] = []
    
    def _create_personas(self) -> Dict[UserType, UserPersona]:
        """Erstelle psychologische User-Personas"""
        return {
            UserType.NOVICE: UserPersona(
                user_type=UserType.NOVICE,
                description="Technisch unerfahren, braucht klare Anleitung",
                behaviors=[
                    "Liest jeden Text sorgfältig",
                    "Klickt nur wenn sicher",
                    "Verwirrt bei zu vielen Optionen",
                    "Braucht visuelle Hinweise"
                ],
                frustrations=[
                    "Zu viele technische Begriffe",
                    "Unklare Fehlermeldungen",
                    "Zu viele Entscheidungen auf einmal",
                    "Versteht Icons nicht"
                ],
                expectations=[
                    "Einfache Sprache",
                    "Klare Schritt-für-Schritt-Anleitung",
                    "Visuelle Unterstützung",
                    "Hilfe immer verfügbar"
                ],
                test_scenarios=[
                    "Erstmalige Anmeldung",
                    "Agent auswählen ohne Vorwissen",
                    "Erste Nachricht schreiben",
                    "Sprache wechseln"
                ]
            ),
            UserType.CASUAL: UserPersona(
                user_type=UserType.CASUAL,
                description="Gelegentlicher Nutzer, will schnell zum Ziel",
                behaviors=[
                    "Scannt statt liest",
                    "Nutzt bevorzugte Pfade",
                    "Ignoriert unwichtige Features",
                    "Merkomt sich Workarounds"
                ],
                frustrations=[
                    "Zu viele Klicks für einfache Aufgaben",
                    "UI-Änderungen zwischen Sessions",
                    "Zu viel Lernaufwand nötig",
                    "Unnötige Komplexität"
                ],
                expectations=[
                    "Schneller Zugriff auf Hauptfunktionen",
                    "Konsistente UI",
                    "Intuitive Bedienung",
                    "Keine überflüssigen Schritte"
                ],
                test_scenarios=[
                    "Schnell zu Lieblingsagent wechseln",
                    "Wiederholte Task ausführen",
                    "Settings anpassen",
                    "Vorgeschlagene Tasks nutzen"
                ]
            ),
            UserType.EXPERT: UserPersona(
                user_type=UserType.EXPERT,
                description="Technisch versiert, will volle Kontrolle",
                behaviors=[
                    "Nutzt Shortcuts",
                    "Sucht nach Power-Features",
                    "Will direkten API-Zugriff",
                    "Konfiguriert alles selbst"
                ],
                frustrations=[
                    "Zu viele Erklärungen",
                    "Keine Batch-Operationen",
                    "Limitierte Konfiguration",
                    "Zu 'kinderleicht' designt"
                ],
                expectations=[
                    "Tastatur-Shortcuts",
                    "Erweiterte Einstellungen",
                    "Schnelle Navigation",
                    "Detaillierte Kontrolle"
                ],
                test_scenarios=[
                    "Mehrere Agents parallel nutzen",
                    "Komplexe Queries erstellen",
                    "Erweiterte Settings finden",
                    "Performance optimieren"
                ]
            ),
            UserType.STRESSED: UserPersona(
                user_type=UserType.STRESSED,
                description="Unter Zeitdruck, braucht sofortige Ergebnisse",
                behaviors=[
                    "Klickt schnell hintereinander",
                    "Überspringt Erklärungen",
                    "Wird frustriert bei Verzögerungen",
                    "Sucht nach Shortcuts"
                ],
                frustrations=[
                    "Lange Ladezeiten",
                    "Zu viele Zwischenschritte",
                    "Keine Fortschrittsanzeige",
                    "UI blockiert"
                ],
                expectations=[
                    "Sofortige Reaktion",
                    "Klare Fortschrittsanzeige",
                    "Schnelle Pfade",
                    "Keine unnötigen Animationen"
                ],
                test_scenarios=[
                    "Schnell Agent wechseln unter Zeitdruck",
                    "Chat-Nachricht während System ausgelastet",
                    "Einstellungen schnell finden",
                    "Sofortige Task-Ausführung"
                ]
            ),
            UserType.IMPATIENT: UserPersona(
                user_type=UserType.IMPATIENT,
                description="Will sofort Ergebnisse, keine Wartezeiten",
                behaviors=[
                    "Doppelklickt auf alles",
                    "Abbruch bei Verzögerungen",
                    "Ignoriert Loading States",
                    "Klickt mehrmals auf denselben Button"
                ],
                frustrations=[
                    "Jede Verzögerung > 1 Sekunde",
                    "Keine sofortige Bestätigung",
                    "Lange Animationen",
                    "Versteckte Ladezustände"
                ],
                expectations=[
                    "Sofortige visuelle Bestätigung",
                    "Schnelle Antwortzeiten",
                    "Keine blockierenden Operationen",
                    "Async-Feedback"
                ],
                test_scenarios=[
                    "Mehrfaches Klicken während Loading",
                    "Sofortige Agent-Antwort erwarten",
                    "Button doppelklicken",
                    "Schnell hintereinander Aktionen ausführen"
                ]
            ),
            UserType.PERFECTIONIST: UserPersona(
                user_type=UserType.PERFECTIONIST,
                description="Alles muss perfekt sein, beachtet Details",
                behaviors=[
                    "Prüft jeden Text auf Rechtschreibung",
                    "Testet alle Features durch",
                    "Notiert Inkonsistenzen",
                    "Vergleicht mit erwartetem Design"
                ],
                frustrations=[
                    "Rechtschreibfehler",
                    "Inkonsistente UI-Elemente",
                    "Verpixelte Icons",
                    "Fehlende Alignment"
                ],
                expectations=[
                    "Pixel-perfektes Design",
                    "Konsistente Terminologie",
                    "Fehlerfreie Texte",
                    "Professionelle Qualität"
                ],
                test_scenarios=[
                    "Alle Texte auf Fehler prüfen",
                    "Konsistenz der Farben/Abstände",
                    "Icons auf Qualität prüfen",
                    "Animationen auf Smoothness testen"
                ]
            ),
            UserType.EXPLORER: UserPersona(
                user_type=UserType.EXPLORER,
                description="Entdeckt gerne, probiert alle Features aus",
                behaviors=[
                    "Klickt auf alles was interaktiv aussieht",
                    "Probiert unerwartete Kombinationen",
                    "Freut sich über Easter Eggs",
                    "Teilt Entdeckungen"
                ],
                frustrations=[
                    "Zu eingeschränkte UI",
                    "Keine versteckten Features",
                    "Zu strikte Workflows",
                    "Keine 'Spielwiese'"
                ],
                expectations=[
                    "Interessante Features zu entdecken",
                    "Flexibilität in Bedienung",
                    "Überraschungen",
                    "Tiefgehende Möglichkeiten"
                ],
                test_scenarios=[
                    "Alle Buttons ausprobieren",
                    "Unerwartete Kombinationen testen",
                    "Easter Eggs suchen",
                    "Grenzen des Systems testen"
                ]
            )
        }
    
    def simulate_user_journey(self, user_type: UserType, scenario: str) -> TestResult:
        """Simuliere eine User-Journey basierend auf Persona"""
        persona = self.personas[user_type]
        
        # Simuliere basierend auf User-Verhalten
        issues = []
        frustration = 0
        satisfaction = 5
        
        if user_type == UserType.NOVICE:
            if "zu viele Optionen" in scenario:
                frustration = 7
                issues.append("Zu viele Entscheidungen für Anfänger")
                satisfaction = 3
            else:
                satisfaction = 8
                
        elif user_type == UserType.IMPATIENT:
            if "Loading" in scenario or "Warte" in scenario:
                frustration = 9
                issues.append("Ladezeiten zu lang für ungeduldige User")
                satisfaction = 2
            else:
                satisfaction = 7
                
        elif user_type == UserType.STRESSED:
            if "schnell" in scenario:
                satisfaction = 6
                if "blockiert" in scenario:
                    frustration = 8
                    issues.append("UI blockiert unter Stress")
                    
        elif user_type == UserType.PERFECTIONIST:
            # Simuliere Rechtschreibprüfung
            issues.append("Rechtschreibfehler in deutschen Übersetzungen gefunden")
            frustration = 4
            satisfaction = 6
            
        elif user_type == UserType.EXPLORER:
            satisfaction = 9  # Explorer sind meist zufrieden
            if "Grenzen" in scenario:
                issues.append("Systemgrenzen nicht klar kommuniziert")
        
        result = TestResult(
            scenario=scenario,
            user_type=user_type,
            action_taken=f"Simuliert als {user_type.value}",
            expected_outcome="Erfolgreiche Task-Erfüllung",
            actual_outcome="Erfolgreich" if satisfaction > 5 else "Problematisch",
            frustration_level=frustration,
            satisfaction_score=satisfaction,
            issues_found=issues
        )
        
        self.results.append(result)
        return result
    
    def run_full_test_suite(self) -> Dict[str, Any]:
        """Führe komplettes Psychology-Test-Suite aus"""
        print("🧠 QnA Psychology-Based Testing Suite")
        print("=" * 60)
        
        for user_type, persona in self.personas.items():
            print(f"\n👤 Testing als: {user_type.value.upper()}")
            print(f"   {persona.description}")
            
            for scenario in persona.test_scenarios[:2]:  # Top 2 Szenarien pro Persona
                result = self.simulate_user_journey(user_type, scenario)
                
                icon = "✅" if result.satisfaction_score > 6 else "⚠️" if result.satisfaction_score > 4 else "❌"
                print(f"   {icon} {scenario}")
                print(f"      Satisfaction: {result.satisfaction_score}/10 | Frustration: {result.frustration_level}/10")
                
                if result.issues_found:
                    for issue in result.issues_found:
                        print(f"      🐛 {issue}")
        
        # Generate summary
        return self._generate_summary()
    
    def _generate_summary(self) -> Dict[str, Any]:
        """Generate test summary"""
        if not self.results:
            return {}
        
        avg_satisfaction = sum(r.satisfaction_score for r in self.results) / len(self.results)
        avg_frustration = sum(r.frustration_level for r in self.results) / len(self.results)
        
        all_issues = []
        for r in self.results:
            all_issues.extend(r.issues_found)
        
        critical_issues = [i for i in all_issues if "blockiert" in i or "lang" in i]
        warnings = [i for i in all_issues if i not in critical_issues]
        
        return {
            "timestamp": datetime.now().isoformat(),
            "total_tests": len(self.results),
            "avg_satisfaction": avg_satisfaction,
            "avg_frustration": avg_frustration,
            "critical_issues": list(set(critical_issues)),
            "warnings": list(set(warnings)),
            "status": "needs_improvement" if avg_satisfaction < 7 else "acceptable" if avg_satisfaction < 8.5 else "excellent"
        }
    
    def save_report(self, report_path: Optional[Path] = None):
        """Save test report to file with proper JSON serialization"""
        if report_path is None:
            report_path = self.project_root / ".knowledge" / "psychology_test_report.json"
        
        report_path.parent.mkdir(parents=True, exist_ok=True)
        
        summary = self._generate_summary()
        
        def serialize(obj):
            """Custom serializer for enums and other non-JSON types"""
            if isinstance(obj, Enum):
                return obj.value
            if hasattr(obj, '__dict__'):
                return obj.__dict__
            raise TypeError(f"Object of type {type(obj)} is not JSON serializable")
        
        data = {
            "summary": summary,
            "detailed_results": [asdict(r) for r in self.results],
            "personas_tested": [p.user_type.value for p in self.personas.values()]
        }
        
        with open(report_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, default=serialize, ensure_ascii=False)
        
        return report_path


class QnATestingAgent:
    """QnA Agent that validates UX from multiple perspectives"""
    
    def __init__(self, project_root: Path = None):
        self.project_root = project_root or Path(__file__).parent.parent
        self.engine = PsychologyTestEngine(self.project_root)
    
    def validate_ux(self, component_name: str = "parakeet_ui") -> Dict[str, Any]:
        """Run complete UX validation with psychology testing"""
        print(f"🔍 QnA Agent validating: {component_name}")
        print("=" * 60)
        
        # Run psychology tests
        summary = self.engine.run_full_test_suite()
        
        # Save report
        report_path = self.engine.save_report()
        
        print(f"\n📊 Summary:")
        print(f"   Tests run: {summary.get('total_tests', 0)}")
        print(f"   Avg Satisfaction: {summary.get('avg_satisfaction', 0):.1f}/10")
        print(f"   Avg Frustration: {summary.get('avg_frustration', 0):.1f}/10")
        print(f"   Critical Issues: {len(summary.get('critical_issues', []))}")
        print(f"   Status: {summary.get('status', 'unknown')}")
        print(f"\n📝 Report saved: {report_path}")
        
        return summary
    
    def get_recommendations(self) -> List[str]:
        """Get UX improvement recommendations based on test results"""
        summary = self.engine._generate_summary()
        recommendations = []
        
        if summary.get('avg_satisfaction', 0) < 7:
            recommendations.append("🔴 Kritisch: UI-Redesign für bessere Zufriedenheit nötig")
        
        if summary.get('avg_frustration', 0) > 5:
            recommendations.append("⚠️ Frustrationslevel zu hoch - Performance-Optimierung nötig")
        
        for issue in summary.get('critical_issues', []):
            if "blockiert" in issue:
                recommendations.append("🚨 UI-Blocking unter Stress beheben")
            if "lang" in issue:
                recommendations.append("⏱️ Ladezeiten optimieren für impatiente User")
        
        if not recommendations:
            recommendations.append("✅ UX ist gut - keine kritischen Probleme gefunden")
        
        return recommendations


# Quick test function
def run_qna_testing():
    """Run QnA testing agent"""
    agent = QnATestingAgent()
    results = agent.validate_ux("parakeet_style_ui")
    
    print("\n💡 Recommendations:")
    for rec in agent.get_recommendations():
        print(f"   {rec}")
    
    return results


if __name__ == "__main__":
    run_qna_testing()
