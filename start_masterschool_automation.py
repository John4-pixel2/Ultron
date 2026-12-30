#!/usr/bin/env python3
"""
🚀 START MASTERSCHOOL AUTOMATION
=================================
Terminal-basierte Beobachtung → User-Auswahl → Automatisierung mit Confirmation
"""

import os
import json
import time
import logging
import sys
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass
import hashlib

PROJECT_ROOT = Path(__file__).resolve().parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from masterschool_vision_debug import resolve_masterschool_login_url, wait_for_browser_state

# Selenium
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.action_chains import ActionChains

# Setup Logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('start_automation.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

@dataclass
class CourseElement:
    """Kurs-Element mit Automatisierungs-Info"""
    element_id: str
    element_text: str
    element_selector: str
    element_type: str
    action_type: str
    confidence: float
    user_confirmed: bool
    automation_ready: bool

class StartMasterschoolAutomation:
    """
    🚀 Einfache Masterschool Automation
    
    Workflow:
    1. Terminal: Beobachtung starten
    2. User: Element auswählen 
    3. System: Erkennt und fragt "Möchtest Du das?"
    4. User: Bestätigt mit "ja" oder wählt "Learning Journey"
    5. System: Folgt den Anweisungen und automatisiert
    """
    
    def __init__(self):
        self.workspace_path = Path.cwd()
        self.current_driver = None
        self.session_id = datetime.now().strftime("%Y%m%d_%H%M%S")
        self.discovered_elements = []
        self.automation_steps = []
    
    def setup_driver(self) -> bool:
        """Setup Driver"""
        try:
            chrome_options = Options()
            chrome_options.add_argument("--disable-blink-features=AutomationControlled")
            chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
            chrome_options.add_experimental_option('useAutomationExtension', False)
            chrome_options.add_argument("--disable-gpu")
            chrome_options.add_argument("--no-sandbox")
            chrome_options.add_argument("--disable-dev-shm-usage")
            chrome_options.add_argument("--window-size=1920,1080")
            
            import subprocess
            result = subprocess.run(['which', 'chromedriver'], capture_output=True, text=True)
            if result.returncode == 0:
                chromedriver_path = result.stdout.strip()
                service = Service(chromedriver_path)
                self.current_driver = webdriver.Chrome(service=service, options=chrome_options)
                self.current_driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
                logger.info("✅ Driver initialisiert")
                return True
        except Exception as e:
            logger.error(f"❌ Driver Setup Fehler: {e}")
            return False
    
    def login_to_masterschool(self) -> bool:
        """Login zu Masterschool über konfigurierte Login-URL."""
        try:
            login_url = resolve_masterschool_login_url()
            if not login_url:
                logger.error(
                    "Keine Login-URL konfiguriert — MASTERSCHOOL_LOGIN_URL setzen "
                    "oder zuerst scripts.masterschool.auth ausführen."
                )
                return False

            self.current_driver.get(login_url)
            state = wait_for_browser_state(self.current_driver, timeout=10.0, poll=0.2)
            page_state = state.get("state")
            if page_state in ("dashboard", "course", "quiz"):
                logger.info("Login erfolgreich: Zustand %s", page_state)
                return True
            logger.error(
                "Login nicht abgeschlossen: Zustand %s (%s)",
                page_state,
                ", ".join(state.get("evidence") or []) or "keine Belege",
            )
            return False
        except Exception as e:
            logger.error(f"Login Fehler: {e}")
            return False
    
    def discover_elements(self) -> List[CourseElement]:
        """Entdecke interaktive Elemente"""
        try:
            elements = []
            
            # Verschiedene Selektoren
            selectors = [
                ("course", "a[href*='course'], a[href*='unit'], a[href*='lesson']"),
                ("lesson", ".lesson-content, .content-body"),
                ("quiz", ".quiz-question, .question-content"),
                ("progress", ".progress-bar, .continue-btn"),
                ("navigation", ".next-btn, .prev-btn, .navigation")
            ]
            
            for element_type, selector in selectors:
                try:
                    found_elements = self.current_driver.find_elements(By.CSS_SELECTOR, selector)
                    
                    for i, element in enumerate(found_elements):
                        try:
                            text = element.text.strip()
                            if not text or len(text) < 2:
                                continue
                            
                            rect = element.rect
                            if rect["width"] < 10 or rect["height"] < 10:
                                continue
                            
                            course_element = CourseElement(
                                element_id=f"{element_type}_{i}",
                                element_text=text,
                                element_selector=selector,
                                element_type=element_type,
                                action_type="click",
                                confidence=0.8,
                                user_confirmed=False,
                                automation_ready=False
                            )
                            
                            elements.append(course_element)
                            
                        except Exception as e:
                            continue
                            
                except Exception as e:
                    continue
            
            return elements
            
        except Exception as e:
            logger.error(f"❌ Element Discovery Fehler: {e}")
            return []
    
    def start_terminal_observation(self):
        """Starte Terminal-basierte Beobachtung"""
        try:
            print(f"\n🚀 MASTERSCHOOL AUTOMATION START")
            print(f"=" * 40)
            print(f"🎯 Ziel: Kurse verstehen und automatisieren")
            
            # Seite analysieren
            elements = self.discover_elements()
            
            if not elements:
                print(f"❌ Keine Elemente gefunden")
                return False
            
            print(f"\n🔍 {len(elements)} Elemente gefunden:")
            
            # Elemente anzeigen
            for i, element in enumerate(elements[:10], 1):
                print(f"   {i}. 📝 {element.element_text[:50]}")
                print(f"      🎯 Typ: {element.element_type}")
            
            # User zur Auswahl bitten
            return self.ask_user_selection(elements)
            
        except Exception as e:
            logger.error(f"❌ Terminal Observation Fehler: {e}")
            return False
    
    def ask_user_selection(self, elements: List[CourseElement]) -> bool:
        """Frage User zur Auswahl"""
        try:
            print(f"\n💬 TERMINAL FRAGE:")
            print(f"🤖 Welches Element möchtest du automatisieren?")
            print(f"📝 Options:")
            print(f"   • Enter Nummer (1-{len(elements)})")
            print(f"   • Enter 'learning journey' für kompletten Workflow")
            print(f"   • Enter 'quit' zum Beenden")
            
            user_input = input(f"\n👆 Deine Wahl: ").strip()
            
            if user_input.lower() == 'quit':
                return False
            elif user_input.lower() == 'learning journey':
                return self.execute_learning_journey(elements)
            elif user_input.isdigit():
                index = int(user_input) - 1
                if 0 <= index < len(elements):
                    return self.execute_element_automation(elements[index])
            
            print(f"❌ Ungültige Auswahl")
            return self.ask_user_selection(elements)
            
        except (EOFError, KeyboardInterrupt):
            return False
    
    def execute_element_automation(self, element: CourseElement) -> bool:
        """Führe Automation für einzelnes Element aus"""
        try:
            print(f"\n🤖 ELEMENT ERKANNT:")
            print(f"📍 Element: {element.element_text}")
            print(f"🎯 Typ: {element.element_type}")
            
            # System fragt um Bestätigung
            confirmation = input(f"\n🤖 Möchtest du das automatisieren? (ja/nein): ").strip().lower()
            
            if confirmation in ['ja', 'yes', 'j', 'y']:
                print(f"✅ Bestätigt! Starte Automation...")
                
                # Element finden und klicken
                elements = self.current_driver.find_elements(By.CSS_SELECTOR, element.element_selector)
                if elements:
                    target_element = elements[0]
                    
                    # Scrollen und klicken
                    self.current_driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", target_element)
                    time.sleep(1)
                    
                    target_element.click()
                    print(f"✅ Element geklickt")
                    
                    # Warten auf Ergebnis
                    time.sleep(3)
                    
                    new_url = self.current_driver.current_url
                    print(f"📊 Ergebnis: {new_url}")
                    
                    # Step speichern
                    self.automation_steps.append({
                        "element": element.element_text,
                        "type": element.element_type,
                        "url": new_url,
                        "timestamp": datetime.now().isoformat()
                    })
                    
                    print(f"✅ Automation Step gespeichert!")
                    return True
                else:
                    print(f"❌ Element nicht gefunden")
                    return False
            else:
                print(f"⏭️ Übersprungen")
                return self.start_terminal_observation()
                
        except Exception as e:
            logger.error(f"❌ Element Automation Fehler: {e}")
            return False
    
    def execute_learning_journey(self, elements: List[CourseElement]) -> bool:
        """Führe komplette Learning Journey aus"""
        try:
            print(f"\n🚀 LEARNING JOURNEY AUTOMATION")
            print(f"🎯 Ziel: Kompletten Kurs automatisieren")
            
            # Workflow-Elemente auswählen
            workflow_elements = []
            
            # Course Element
            course_elements = [el for el in elements if el.element_type == "course"]
            if course_elements:
                workflow_elements.append(course_elements[0])
            
            # Lesson Element
            lesson_elements = [el for el in elements if el.element_type == "lesson"]
            if lesson_elements:
                workflow_elements.append(lesson_elements[0])
            
            # Quiz Element
            quiz_elements = [el for el in elements if el.element_type == "quiz"]
            if quiz_elements:
                workflow_elements.append(quiz_elements[0])
            
            # Progress Element
            progress_elements = [el for el in elements if el.element_type == "progress"]
            if progress_elements:
                workflow_elements.append(progress_elements[0])
            
            if not workflow_elements:
                print(f"❌ Keine Workflow-Elemente gefunden")
                return False
            
            print(f"📋 Workflow mit {len(workflow_elements)} Schritten:")
            for i, element in enumerate(workflow_elements, 1):
                print(f"   {i}. {element.element_text}")
            
            # Bestätigung
            confirmation = input(f"\n🤖 Learning Journey starten? (ja/nein): ").strip().lower()
            
            if confirmation not in ['ja', 'yes', 'j', 'y']:
                print(f"⏭️ Learning Journey abgebrochen")
                return False
            
            # Führe Workflow aus
            successful_steps = 0
            
            for i, element in enumerate(workflow_elements, 1):
                print(f"\n🔄 Step {i}/{len(workflow_elements)}: {element.element_text}")
                
                step_success = self.execute_single_step(element)
                
                if step_success:
                    successful_steps += 1
                    print(f"✅ Step {i} erfolgreich")
                else:
                    print(f"❌ Step {i} fehlgeschlagen")
                
                time.sleep(1)
            
            # Zusammenfassung
            success_rate = (successful_steps / len(workflow_elements)) * 100
            
            print(f"\n🎉 LEARNING JOURNEY COMPLETE!")
            print(f"✅ Successful Steps: {successful_steps}/{len(workflow_elements)}")
            print(f"📈 Success Rate: {success_rate:.1f}%")
            
            return success_rate >= 60
            
        except Exception as e:
            logger.error(f"❌ Learning Journey Fehler: {e}")
            return False
    
    def execute_single_step(self, element: CourseElement) -> bool:
        """Führe einzelnen Schritt aus"""
        try:
            elements = self.current_driver.find_elements(By.CSS_SELECTOR, element.element_selector)
            if elements:
                target_element = elements[0]
                
                self.current_driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", target_element)
                time.sleep(1)
                
                target_element.click()
                time.sleep(2)
                
                return True
            else:
                return False
                
        except Exception as e:
            logger.error(f"❌ Single Step Fehler: {e}")
            return False
    
    def save_session(self):
        """Speichere Session"""
        try:
            session_data = {
                "session_id": self.session_id,
                "timestamp": datetime.now().isoformat(),
                "discovered_elements": len(self.discovered_elements),
                "automation_steps": self.automation_steps
            }
            
            session_file = self.workspace_path / f"automation_{self.session_id}.json"
            with open(session_file, 'w', encoding='utf-8') as f:
                json.dump(session_data, f, indent=2, ensure_ascii=False)
            
            logger.info(f"💾 Session gespeichert: {session_file}")
            
        except Exception as e:
            logger.error(f"❌ Session Save Fehler: {e}")
    
    def run_automation_session(self) -> Dict[str, Any]:
        """Führe komplette Automation Session durch"""
        logger.info("🚀 Starte Masterschool Automation Session")
        
        try:
            # Setup und Login
            if not self.setup_driver():
                return {"success": False, "error": "Driver setup failed"}
            
            if not self.login_to_masterschool():
                return {"success": False, "error": "Login failed"}
            
            # Starte Terminal Observation
            session_success = self.start_terminal_observation()
            
            # Session speichern
            self.save_session()
            
            # Zusammenfassung
            print(f"\n🎉 SESSION COMPLETE!")
            print(f"🔍 Entdeckte Elemente: {len(self.discovered_elements)}")
            print(f"🤖 Automation Steps: {len(self.automation_steps)}")
            
            return {
                "success": session_success,
                "discovered_elements": len(self.discovered_elements),
                "automation_steps": len(self.automation_steps)
            }
            
        except Exception as e:
            logger.error(f"❌ Automation Session Fehler: {e}")
            return {"success": False, "error": str(e)}
        
        finally:
            if self.current_driver:
                self.current_driver.quit()

def main():
    """Main Execution"""
    print("🚀 START MASTERSCHOOL AUTOMATION")
    print("=" * 35)
    
    automation = StartMasterschoolAutomation()
    
    # Run Session
    result = automation.run_automation_session()
    
    if result["success"]:
        print(f"\n✅ AUTOMATION SUCCESSFUL!")
        print(f"🔍 Discovered Elements: {result['discovered_elements']}")
        print(f"🤖 Automation Steps: {result['automation_steps']}")
        
        print(f"\n🎯 NÄCHSTE SCHRITTE:")
        print(f"   ✅ Mit 'python3 start_masterschool_automation.py' neu starten")
        print(f"   ✅ Andere Elemente ausprobieren")
        print(f"   ✅ Learning Journey für komplette Automation")
        
    else:
        print(f"\n❌ AUTOMATION FAILED!")
        print(f"Error: {result.get('error', 'Unknown error')}")

if __name__ == "__main__":
    main()
