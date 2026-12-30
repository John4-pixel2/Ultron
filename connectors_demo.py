"""
🎯 CONNECTORS DEMO - Alle 3 Nutzungsmodi

Dieser Demo zeigt wie Tools standalone, connected oder in eigenen Apps genutzt werden.

Usage:
    python connectors_demo.py --mode standalone    # Tool arbeitet allein
    python connectors_demo.py --mode connected   # Tool + Core Integration
    python connectors_demo.py --mode userapp     # Eigene App mit Tools
    python connectors_demo.py --mode full        # Alle Modi hintereinander
"""

import asyncio
import argparse
import json
import sys
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Any

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / "src"))


# ============================================================================
# MOCK TOOLS (Simulieren die echten Tools für Demo)
# ============================================================================

class MockBrowserUseLab:
    """Mock für Research Lab - simuliert Framework-Analyse"""
    
    def __init__(self):
        self.analyses = []
    
    def analyze_framework(self, url: str) -> Dict[str, Any]:
        """Analysiere ein Framework (simuliert)"""
        print(f"🔬 [BrowserUseLab] Analyzing: {url}")
        
        # Simulierte Analyse
        result = {
            "url": url,
            "name": url.split("/")[-1] if "/" in url else "unknown",
            "credibility": 0.85,
            "complexity": "moderate",
            "category": "ai_framework",
            "findings": {
                "stars": 15000,
                "last_update": "2026-03-28",
                "documentation": "excellent",
                "community": "active"
            }
        }
        
        self.analyses.append(result)
        print(f"✅ [BrowserUseLab] Analysis complete: {result['name']}")
        return result
    
    def get_analyses(self) -> List[Dict]:
        """Public API: Hole alle Analysen"""
        return self.analyses


class MockSkillHarvester:
    """Mock für SkillHarvester - simuliert Skill-Extraktion"""
    
    def __init__(self):
        self.extracted_skills = []
    
    def extract_skills(self, source_code: str, source: str = "unknown") -> List[Dict]:
        """Extrahiere Skills aus Code (simuliert)"""
        print(f"🌾 [SkillHarvester] Extracting skills from: {source}")
        
        # Simulierte Skill-Extraktion
        skills = [
            {
                "name": "async_function_pattern",
                "category": "coding",
                "description": "Proper async/await usage",
                "confidence": 0.82,
                "implementation": "async def func(): await ...",
                "source": source
            },
            {
                "name": "error_handling",
                "category": "architecture",
                "description": "Try-except with specific exceptions",
                "confidence": 0.75,
                "implementation": "try: ... except SpecificError: ...",
                "source": source
            }
        ]
        
        self.extracted_skills.extend(skills)
        print(f"✅ [SkillHarvester] Extracted {len(skills)} skills")
        return skills
    
    def get_skills(self) -> List[Dict]:
        """Public API: Hole alle extrahierten Skills"""
        return self.extracted_skills


class MockAIEducator:
    """Mock für AI University - simuliert Skill-Zertifizierung"""
    
    def __init__(self):
        self.certifications = []
    
    def certify_skill(self, skill_name: str, test_code: str) -> Dict[str, Any]:
        """Zertifiziere einen Skill (simuliert)"""
        print(f"🎓 [AIEducator] Certifying skill: {skill_name}")
        
        # Simulierte Zertifizierung
        import random
        score = random.randint(75, 95)
        level = "expert" if score > 90 else "advanced" if score > 80 else "intermediate"
        
        result = {
            "skill": skill_name,
            "score": score,
            "level": level,
            "passed": score >= 70,
            "tested_at": datetime.now().isoformat()
        }
        
        self.certifications.append(result)
        print(f"✅ [AIEducator] Certified: {level} ({score}%)")
        return result
    
    def get_certifications(self) -> List[Dict]:
        """Public API: Hole alle Zertifizierungen"""
        return self.certifications


# ============================================================================
# IMPORT REAL CONNECTORS
# ============================================================================

try:
    from src.core.connectors import (
        ResearchLabConnector,
        SkillHarvesterConnector,
        AIUniversityConnector,
        ConnectorManager,
        ToolEvent
    )
    from src.core.unified_strategic_core import (
        UnifiedStrategicCore,
        UnifiedGoal,
        GoalPriority,
        SystemComponent
    )
    CONNECTORS_AVAILABLE = True
except ImportError as e:
    print(f"⚠️  Import error: {e}")
    CONNECTORS_AVAILABLE = False


# ============================================================================
# DEMO FUNCTIONS
# ============================================================================

def print_header(title: str):
    """Print formatted header"""
    width = 70
    print("\n" + "=" * width)
    print(f"  {title}")
    print("=" * width)


def print_section(title: str):
    """Print section divider"""
    print(f"\n📌 {title}")
    print("-" * 50)


def demo_standalone():
    """
    🎯 MODE 1: STANDALONE
    
    Tools arbeiten völlig unabhängig - kein Core nötig!
    """
    print_header("MODE 1: STANDALONE (Tools arbeiten allein)")
    
    print("\n💡 Konzept: Jedes Tool ist eigenständig nutzbar")
    print("   Keine Abhängigkeiten - kein Core nötig!")
    
    # Research Lab standalone
    print_section("1. Research Lab - Standalone")
    lab = MockBrowserUseLab()
    
    print("\n📝 Code:")
    print("   from research_lab import BrowserUseLab")
    print("   lab = BrowserUseLab()")
    print("   result = lab.analyze_framework('https://...')")
    
    print("\n🎬 Ausführung:")
    result = lab.analyze_framework("https://github.com/langchain-ai/langchain")
    print(f"\n📊 Resultat:")
    print(f"   Name: {result['name']}")
    print(f"   Credibility: {result['credibility']}")
    print(f"   Complexity: {result['complexity']}")
    
    # SkillHarvester standalone
    print_section("2. SkillHarvester - Standalone")
    harvester = MockSkillHarvester()
    
    print("\n📝 Code:")
    print("   from skill_harvester import SkillHarvester")
    print("   harvester = SkillHarvester()")
    print("   skills = harvester.extract_skills(code, 'my_file.py')")
    
    print("\n🎬 Ausführung:")
    code_sample = "async def fetch(): try: ... except: ..."
    skills = harvester.extract_skills(code_sample, "example.py")
    
    print(f"\n📊 Extrahierte Skills:")
    for skill in skills:
        print(f"   • {skill['name']} ({skill['category']}, {skill['confidence']:.0%} conf)")
    
    # AI University standalone
    print_section("3. AI University - Standalone")
    university = MockAIEducator()
    
    print("\n📝 Code:")
    print("   from ai_university import AIEducator")
    print("   edu = AIEducator()")
    print("   cert = edu.certify_skill('async_pattern', test_code)")
    
    print("\n🎬 Ausführung:")
    cert = university.certify_skill("async_function_pattern", "async def test(): pass")
    
    print(f"\n📊 Zertifizierung:")
    print(f"   Skill: {cert['skill']}")
    print(f"   Level: {cert['level']}")
    print(f"   Score: {cert['score']}%")
    
    # Summary
    print_section("STANDALONE MODE - Zusammenfassung")
    print("\n✅ Vorteile:")
    print("   • Keine Setup-Kosten (kein Core nötig)")
    print("   • Tool arbeitet sofort")
    print("   • Einfache Integration in existierende Apps")
    print("   • Keine Kopplung - Tool bleibt unabhängig")
    
    print("\n📦 Public APIs genutzt:")
    print(f"   • lab.get_analyses() → {len(lab.get_analyses())} Analysen")
    print(f"   • harvester.get_skills() → {len(harvester.get_skills())} Skills")
    print(f"   • university.get_certifications() → {len(university.get_certifications())} Certs")
    
    return {"lab": lab, "harvester": harvester, "university": university}


def demo_connected():
    """
    🔌 MODE 2: CONNECTED
    
    Tools + Unified Core Integration
    Events fließen automatisch in Knowledge Graph
    """
    if not CONNECTORS_AVAILABLE:
        print("❌ Connectors nicht verfügbar - Demo überspringen")
        return None
    
    print_header("MODE 2: CONNECTED (Tool + Core Integration)")
    
    print("\n💡 Konzept: Tools arbeiten normal, aber Events gehen an Core")
    print("   Transparent - Tool merkt nicht, dass Core existiert!")
    
    # Initialize Core
    print_section("1. Unified Core initialisieren")
    core = UnifiedStrategicCore()
    core.initialize_all_systems()
    print("✅ Unified Core ready")
    
    # Create Manager
    print_section("2. Connector Manager erstellen")
    manager = ConnectorManager(core)
    print("✅ ConnectorManager ready")
    
    # Connect Research Lab
    print_section("3. Research Lab verbinden")
    lab = MockBrowserUseLab()
    connector_lab = manager.connect_research_lab(lab)
    print("✅ ResearchLab connected → Events → Core")
    
    print("\n📝 Code:")
    print("   manager = ConnectorManager(core)")
    print("   connector = manager.connect_research_lab(lab)")
    print("   # Jetzt sendet lab Events an Core!")
    
    # Execute - Event automatically forwarded
    print("\n🎬 Ausführung:")
    print("   lab.analyze_framework('https://github.com/...')")
    print("   ↓ (automatisch)")
    print("   Event → Connector → Core → Knowledge Graph")
    
    result = lab.analyze_framework("https://github.com/openai/openai-python")
    
    # Check Knowledge Graph
    print("\n📊 Knowledge Graph Status:")
    print(f"   Research Findings: {len(core.knowledge._research)}")
    for finding_id, finding in core.knowledge._research.items():
        print(f"   • {finding.title} (from {finding.discovered_by})")
    
    # Connect SkillHarvester
    print_section("4. SkillHarvester verbinden")
    harvester = MockSkillHarvester()
    connector_harvester = manager.connect_skill_harvester(harvester)
    print("✅ SkillHarvester connected → Events → Core")
    
    # Extract skills - Events forwarded
    print("\n🎬 Ausführung:")
    skills = harvester.extract_skills("code sample", "test.py")
    
    print("\n📊 Knowledge Graph - Skills:")
    print(f"   Total Skills: {len(core.knowledge._skills)}")
    for skill_id, skill in list(core.knowledge._skills.items())[:3]:
        print(f"   • {skill.name} ({skill.confidence:.0%} conf)")
    
    # Connect AI University
    print_section("5. AI University verbinden")
    university = MockAIEducator()
    connector_uni = manager.connect_ai_university(university)
    print("✅ AI University connected → Events → Core")
    
    # Certify skill
    print("\n🎬 Ausführung:")
    university.certify_skill("error_handling", "test code")
    
    # Summary
    print_section("CONNECTED MODE - Zusammenfassung")
    
    print("\n🔗 Verbindungs-Status:")
    status = manager.get_status()
    for name, connected in status.items():
        icon = "✅" if connected else "❌"
        print(f"   {icon} {name}: {'connected' if connected else 'disconnected'}")
    
    print("\n🗄️  Knowledge Graph beinhaltet jetzt:")
    print(f"   • {len(core.knowledge._research)} Research Findings")
    print(f"   • {len(core.knowledge._skills)} Skills")
    print(f"   • Alles aus Tool-Aktivitäten (automatisch!)")
    
    print("\n✅ Vorteile:")
    print("   • Single Source of Truth")
    print("   • Tool arbeitet normal - merkt nichts vom Core")
    print("   • Events fließen transparent")
    print("   • Knowledge Graph wächst automatisch")
    
    return {"core": core, "manager": manager, "tools": [lab, harvester, university]}


def demo_userapp():
    """
    🏗️ MODE 3: USER APP
    
    Eigene App nutzt Tools + eigene Event-Handler
    Mit oder ohne Core - gleiche API!
    """
    print_header("MODE 3: USER APP (Eigene Anwendung)")
    
    print("\n💡 Konzept: Du baust deine eigene App mit den Tools")
    print("   Eigene Event-Handler - eigene Logik!")
    
    class MyFrameworkDiscoveryApp:
        """
        Beispiel: Eigene App für Framework-Discovery
        Nutzt Research Lab + eigene Handler
        """
        
        def __init__(self, use_core=False):
            print("\n🔧 Initialisiere MyFrameworkDiscoveryApp...")
            
            # Tools
            self.lab = MockBrowserUseLab()
            self.harvester = MockSkillHarvester()
            
            # Discovery Log
            self.discoveries = []
            self.skill_count = 0
            
            # Optional: Connect to Core
            if use_core and CONNECTORS_AVAILABLE:
                print("   Mode: WITH Core integration")
                from src.core.unified_strategic_core import UnifiedStrategicCore
                from src.core.connectors import ConnectorManager
                
                self.core = UnifiedStrategicCore()
                self.core.initialize_all_systems()
                
                self.manager = ConnectorManager(self.core)
                self.lab_connector = self.manager.connect_research_lab(self.lab)
                self.skill_connector = self.manager.connect_skill_harvester(self.harvester)
                
                # Aber wir fügen auch EIGENE Handler hinzu!
                self._setup_custom_handlers()
            else:
                print("   Mode: STANDALONE (no Core)")
                if CONNECTORS_AVAILABLE:
                    from src.core.connectors import ResearchLabConnector, SkillHarvesterConnector
                    
                    # Connectors ohne Core
                    self.lab_connector = ResearchLabConnector(self.lab)
                    self.skill_connector = SkillHarvesterConnector(self.harvester)
                    
                    self._setup_custom_handlers()
                else:
                    # Direkt auf Tools
                    self.lab_connector = None
                    self.skill_connector = None
            
            print("✅ App ready")
        
        def _setup_custom_handlers(self):
            """Eigene Event-Handler registrieren"""
            
            def on_framework_discovered(event_data):
                """Eigener Handler: Framework entdeckt"""
                framework = event_data.get('framework', 'unknown')
                print(f"\n🔔 [MY APP] New framework discovered: {framework}")
                self.discoveries.append({
                    "name": framework,
                    "found_at": datetime.now().isoformat(),
                    "action": "Added to watchlist"
                })
            
            def on_skill_extracted(skill_data):
                """Eigener Handler: Skill extrahiert"""
                skill_name = skill_data.get('name', 'unknown')
                print(f"\n🔔 [MY APP] New skill learned: {skill_name}")
                self.skill_count += 1
            
            # Registriere eigene Handler
            if self.lab_connector:
                self.lab_connector.subscribe_to_discoveries(on_framework_discovered)
            if self.skill_connector:
                self.skill_connector.on_skill_extracted(on_skill_extracted)
        
        def analyze_trending_frameworks(self, urls: List[str]):
            """Eigene Business-Logik"""
            print(f"\n🚀 Analyzing {len(urls)} trending frameworks...")
            
            for url in urls:
                # Tool ausführen → Triggert eigene Handler
                self.lab.analyze_framework(url)
            
            print(f"\n✅ Analysis complete!")
            print(f"   Discoveries: {len(self.discoveries)}")
            print(f"   My Actions: Watchlist updated")
        
        def extract_best_practices(self, code_samples: List[str]):
            """Extrahiere Best Practices"""
            print(f"\n🚀 Extracting practices from {len(code_samples)} samples...")
            
            for code in code_samples:
                self.harvester.extract_skills(code, "sample")
            
            print(f"\n✅ Extraction complete!")
            print(f"   Skills found: {self.skill_count}")
        
        def generate_report(self):
            """Eigener Report"""
            print("\n📊 MY APP REPORT:")
            print(f"   Frameworks tracked: {len(self.discoveries)}")
            for d in self.discoveries:
                print(f"     • {d['name']}: {d['action']}")
            print(f"   Skills catalogued: {self.skill_count}")
            print(f"   App-specific metrics: ✅ Available")
    
    # Run User App - STANDALONE
    print_section("User App - STANDALONE Mode")
    
    print("\n📝 Code:")
    print("   app = MyFrameworkDiscoveryApp(use_core=False)")
    print("   app.analyze_trending_frameworks(urls)")
    print("   app.generate_report()")
    
    print("\n🎬 Ausführung:")
    app_standalone = MyFrameworkDiscoveryApp(use_core=False)
    
    urls = [
        "https://github.com/crewai/crewai",
        "https://github.com/joaomdmoura/crewai-tools"
    ]
    app_standalone.analyze_trending_frameworks(urls)
    
    code_samples = ["async def test(): pass", "def validate(): try: pass except: pass"]
    app_standalone.extract_best_practices(code_samples)
    
    app_standalone.generate_report()
    
    # Run User App - WITH CORE
    if CONNECTORS_AVAILABLE:
        print_section("User App - WITH CORE Mode")
        
        print("\n📝 Code:")
        print("   app = MyFrameworkDiscoveryApp(use_core=True)")
        print("   # Gleiche API, aber Events gehen auch an Core!")
        
        print("\n🎬 Ausführung:")
        app_connected = MyFrameworkDiscoveryApp(use_core=True)
        
        urls = ["https://github.com/microsoft/autogen"]
        app_connected.analyze_trending_frameworks(urls)
        
        app_connected.generate_report()
        
        print("\n🗄️  CORE Knowledge Graph hat jetzt auch:")
        print(f"   • Research findings: {len(app_connected.core.knowledge._research)}")
        print(f"   • Skills: {len(app_connected.core.knowledge._skills)}")
    
    # Summary
    print_section("USER APP MODE - Zusammenfassung")
    
    print("\n✅ Vorteile:")
    print("   • Eigene Business-Logik")
    print("   • Eigene Event-Handler")
    print("   • Eigene Reports/Metrics")
    print("   • Optional: Core-Integration für 'Single Source of Truth'")
    print("   • Gleiche API mit oder ohne Core!")
    
    print("\n🔄 Flexibilität:")
    print("   Standalone  → App arbeitet allein")
    print("   Connected   → App + Core Integration")
    print("   Migration   → Einfach use_core=True setzen!")
    
    return {"app_standalone": app_standalone}


def demo_full():
    """
    🎭 FULL DEMO: Alle Modi hintereinander
    """
    print_header("🎭 FULL DEMO: Alle 3 Modi")
    
    print("\nDiese Demo zeigt die komplette Architektur:")
    print("   1. Standalone  → Tools allein")
    print("   2. Connected   → Tools + Core")
    print("   3. User App    → Eigene App")
    
    input("\n⏎ Drücke Enter für Mode 1: STANDALONE...")
    demo_standalone()
    
    input("\n⏎ Drücke Enter für Mode 2: CONNECTED...")
    demo_connected()
    
    input("\n⏎ Drücke Enter für Mode 3: USER APP...")
    demo_userapp()
    
    # Final Summary
    print_header("DEMO COMPLETE - Architektur-Zusammenfassung")
    
    print("\n📦 ARCHITEKTUR:")
    print("""
    ┌─────────────────────────────────────────────────────────┐
    │  🎯 USER APPS (Eigene Anwendungen)                       │
    │  • Nutzen Tools standalone                              │
    │  • Eigene Event-Handler                                 │
    │  • Eigene Business-Logik                                │
    └─────────────────────────────────────────────────────────┘
                            │
                            ▼ (optional)
    ┌─────────────────────────────────────────────────────────┐
    │  🔌 CONNECTORS (Lose Kopplung)                        │
    │  • Tool-Events abonnieren                               │
    │  • Forward an Core (wenn verbunden)                     │
    │  • Tools merken nichts!                                 │
    └─────────────────────────────────────────────────────────┘
                            │
                            ▼ (optional)
    ┌─────────────────────────────────────────────────────────┐
    │  🧠 UNIFIED CORE (Single Source of Truth)               │
    │  • Sammelt Events aus allen Tools                       │
    │  • Knowledge Graph wächst automatisch                   │
    │  • Dashboard zeigt alles                                │
    └─────────────────────────────────────────────────────────┘
    """)
    
    print("\n✅ ERGEBNIS:")
    print("   • Tools: Völlig unabhängig nutzbar")
    print("   • Integration: Optional, transparent")
    print("   • User Apps: Volle Kontrolle + eigene Logik")
    print("   • Core: 'Single Source of Truth' wenn gewünscht")
    
    print("\n🚀 BEREIT FÜR PRODUKTION!")


def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(description="Connectors Demo")
    parser.add_argument(
        "--mode",
        choices=["standalone", "connected", "userapp", "full"],
        default="full",
        help="Demo mode"
    )
    
    args = parser.parse_args()
    
    try:
        if args.mode == "standalone":
            demo_standalone()
        elif args.mode == "connected":
            demo_connected()
        elif args.mode == "userapp":
            demo_userapp()
        else:
            demo_full()
    
    except KeyboardInterrupt:
        print("\n\n🛑 Demo unterbrochen")
    except Exception as e:
        print(f"\n\n❌ Fehler: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
