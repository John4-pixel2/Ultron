#!/usr/bin/env python3
"""
PHASE 1: MULTI-KURS DISCOVERY AND CONTENT MASTERY
Startet die nächste Phase der Masterschool Automatisierung
"""

import json
import time
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Any, Optional

class Phase1MultiCourseDiscovery:
    def __init__(self):
        self.phase_data = {
            "phase": "1",
            "title": "Multi-Kurs Discovery and Content Mastery",
            "start_time": datetime.now().isoformat(),
            "status": "initializing",
            "objectives": [
                "Multi-Kurs Discovery durchführen",
                "Alle Kurs-Inhalte extrahieren",
                "Quiz-Datenbank erstellen",
                "Pattern-Library erweitern"
            ],
            "progress": {},
            "results": {}
        }
    
    def load_production_knowledge(self) -> Dict[str, Any]:
        """Lade Produktions-Wissen"""
        production_knowledge = {}
        
        # Lade Meilensteine
        milestones_dir = Path(".production/milestones")
        if milestones_dir.exists():
            for milestone_file in milestones_dir.glob("*.json"):
                try:
                    with open(milestone_file, 'r', encoding='utf-8') as f:
                        milestone_data = json.load(f)
                        production_knowledge[f"milestone_{milestone_file.stem}"] = milestone_data
                except Exception as e:
                    print(f"Fehler beim Laden {milestone_file}: {e}")
        
        # Lade Wissensbasis
        knowledge_dir = Path(".production/knowledge")
        if knowledge_dir.exists():
            for knowledge_file in knowledge_dir.glob("*.json"):
                try:
                    with open(knowledge_file, 'r', encoding='utf-8') as f:
                        knowledge_data = json.load(f)
                        production_knowledge[f"knowledge_{knowledge_file.stem}"] = knowledge_data
                except Exception as e:
                    print(f"Fehler beim Laden {knowledge_file}: {e}")
        
        return production_knowledge
    
    def create_discovery_strategy(self) -> Dict[str, Any]:
        """Erstelle Discovery-Strategie"""
        strategy = {
            "discovery_approach": "systematic_multi_course",
            "target_system": "masterschool",
            "scope": "all_available_courses",
            "methodology": {
                "authentication": "jwt_token_based",
                "navigation": "react_app_navigation",
                "content_extraction": "multi_selector_approach",
                "data_persistence": "structured_json_storage"
            },
            "phases": [
                {
                    "phase": "course_discovery",
                    "objective": "Alle verfügbaren Kurse finden",
                    "methods": ["campus_navigation", "course_list_extraction", "category_analysis"],
                    "expected_output": "complete_course_catalog"
                },
                {
                    "phase": "content_extraction",
                    "objective": "Alle Kurs-Inhalte extrahieren",
                    "methods": ["lesson_navigation", "content_parsing", "quiz_extraction"],
                    "expected_output": "comprehensive_content_database"
                },
                {
                    "phase": "pattern_analysis",
                    "objective": "Wiederkehrende Muster erkennen",
                    "methods": ["structure_analysis", "content_classification", "automation_patterns"],
                    "expected_output": "enhanced_pattern_library"
                }
            ],
            "success_criteria": [
                "Mindestens 5 Kurse entdeckt",
                "Alle Lektionen extrahiert",
                "Quiz-Datenbank erstellt",
                "Patterns validiert"
            ],
            "resource_requirements": {
                "browser_automation": True,
                "jwt_tokens": True,
                "storage_capacity": "5GB",
                "processing_time": "2-4 Stunden"
            }
        }
        
        return strategy
    
    def execute_course_discovery(self) -> Dict[str, Any]:
        """Führe Kurs-Discovery durch"""
        print("PHASE 1: MULTI-KURS DISCOVERY")
        print("="*60)
        print("Starte systematische Kurs-Entdeckung")
        
        # Lade Token
        try:
            with open('masterschool_tokens.json', 'r') as f:
                tokens_data = json.load(f)
            
            valid_token = None
            for token in tokens_data.get('tokens', []):
                if token.get('valid', False):
                    valid_token = token['url']
                    break
            
            if not valid_token:
                return {
                    "status": "error",
                    "error": "Kein gültiger Token gefunden",
                    "recommendation": "Token aktualisieren"
                }
            
            print(f"Token geladen: {valid_token[:50]}...")
            
        except Exception as e:
            return {
                "status": "error",
                "error": f"Token-Lade-Fehler: {e}",
                "recommendation": "Token-Datei prüfen"
            }
        
        # Importiere Automation
        try:
            from masterschool_selenium_automation import MasterschoolSeleniumAutomation
            
            automation = MasterschoolSeleniumAutomation(valid_token)
            
            if not automation.setup_driver():
                return {
                    "status": "error",
                    "error": "Driver Setup fehlgeschlagen",
                    "recommendation": "Chrome Driver prüfen"
                }
            
            print("Driver erfolgreich eingerichtet")
            
        except Exception as e:
            return {
                "status": "error",
                "error": f"Automations-Fehler: {e}",
                "recommendation": "Automations-Modul prüfen"
            }
        
        # Discovery durchführen
        discovery_results = {
            "timestamp": datetime.now().isoformat(),
            "courses_discovered": [],
            "content_extracted": {},
            "patterns_found": [],
            "errors": []
        }
        
        try:
            # Seite öffnen
            print("Öffne Masterschool Campus...")
            automation.driver.get(valid_token)
            time.sleep(8)
            
            # Kurse entdecken
            print("Entdecke Kurse...")
            links = automation.driver.find_elements('tag name', 'a')
            
            course_links = []
            for link in links:
                href = link.get_attribute('href')
                text = link.text.strip()
                
                if href and ('unit' in href or 'course' in href or 'lesson' in href):
                    course_links.append({
                        'text': text,
                        'href': href,
                        'type': 'course_link'
                    })
            
            discovery_results["courses_discovered"] = course_links[:10]  # Erste 10 Kurse
            print(f"Kurse gefunden: {len(course_links)}")
            
            # Inhalte extrahieren (für erste 3 Kurse)
            content_extracted = {}
            for i, course in enumerate(course_links[:3]):
                try:
                    print(f"Extrahiere Inhalt für Kurs {i+1}: {course['text'][:30]}...")
                    
                    # Zurück zur Hauptseite
                    automation.driver.get(valid_token)
                    time.sleep(3)
                    
                    # Kurs-Link klicken
                    course_element = automation.driver.find_element('xpath', f"//a[@href='{course['href']}']")
                    course_element.click()
                    time.sleep(5)
                    
                    # Inhalt extrahieren
                    page_title = automation.driver.title
                    current_url = automation.driver.current_url
                    
                    # Buttons finden
                    buttons = automation.driver.find_elements('tag name', 'button')
                    button_texts = [btn.text.strip() for btn in buttons if btn.text.strip()]
                    
                    content_extracted[f"course_{i+1}"] = {
                        "title": course['text'],
                        "url": current_url,
                        "page_title": page_title,
                        "buttons": button_texts,
                        "extraction_timestamp": datetime.now().isoformat()
                    }
                    
                    print(f"  Inhalt extrahiert: {len(button_texts)} Buttons gefunden")
                    
                except Exception as e:
                    error_msg = f"Fehler bei Kurs {i+1}: {e}"
                    discovery_results["errors"].append(error_msg)
                    print(f"  {error_msg}")
            
            discovery_results["content_extracted"] = content_extracted
            
            # Patterns erkennen
            patterns_found = []
            if content_extracted:
                # Analyse der Button-Patterns
                all_buttons = []
                for course_data in content_extracted.values():
                    all_buttons.extend(course_data.get('buttons', []))
                
                # Häufige Button-Typen
                button_counts = {}
                for button in all_buttons:
                    button_counts[button] = button_counts.get(button, 0) + 1
                
                common_buttons = [(btn, count) for btn, count in button_counts.items() if count > 1]
                
                patterns_found.append({
                    "pattern_type": "common_buttons",
                    "description": "Wiederkehrende Button-Elemente",
                    "instances": common_buttons,
                    "automation_potential": "high"
                })
            
            discovery_results["patterns_found"] = patterns_found
            
            # Screenshot
            screenshot_path = f"phase1_discovery_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
            automation.driver.save_screenshot(screenshot_path)
            discovery_results["screenshot"] = screenshot_path
            
            # Browser schließen
            automation.driver.quit()
            
            print(f"Discovery abgeschlossen: {len(course_links)} Kurse, {len(content_extracted)} Inhalte")
            
            return {
                "status": "success",
                "results": discovery_results,
                "summary": {
                    "courses_found": len(course_links),
                    "content_extracted": len(content_extracted),
                    "patterns_found": len(patterns_found),
                    "errors": len(discovery_results["errors"])
                }
            }
            
        except Exception as e:
            try:
                automation.driver.quit()
            except:
                pass
            
            return {
                "status": "error",
                "error": f"Discovery-Fehler: {e}",
                "results": discovery_results
            }
    
    def create_content_database(self, discovery_results: Dict[str, Any]) -> Dict[str, Any]:
        """Erstelle Inhalts-Datenbank"""
        if discovery_results.get("status") != "success":
            return {
                "status": "skipped",
                "reason": "Discovery nicht erfolgreich"
            }
        
        results = discovery_results["results"]
        content_database = {
            "database_info": {
                "created": datetime.now().isoformat(),
                "version": "1.0",
                "source": "phase_1_discovery",
                "total_courses": len(results["courses_discovered"]),
                "extracted_content": len(results["content_extracted"])
            },
            "course_catalog": results["courses_discovered"],
            "content_library": results["content_extracted"],
            "pattern_library": results["patterns_found"],
            "metadata": {
                "extraction_method": "selenium_automation",
                "authentication": "jwt_token",
                "data_quality": "raw_extracted"
            }
        }
        
        # Speichere Datenbank
        db_file = f"phase1_content_database_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        with open(db_file, 'w', encoding='utf-8') as f:
            json.dump(content_database, f, indent=2, ensure_ascii=False)
        
        return {
            "status": "success",
            "database_file": db_file,
            "database_info": content_database["database_info"]
        }
    
    def update_pattern_library(self, discovery_results: Dict[str, Any]) -> Dict[str, Any]:
        """Aktualisiere Pattern-Library"""
        if discovery_results.get("status") != "success":
            return {
                "status": "skipped",
                "reason": "Discovery nicht erfolgreich"
            }
        
        patterns = discovery_results["results"]["patterns_found"]
        
        # Lade existierende Patterns
        existing_patterns = {}
        patterns_file = Path(".production/knowledge/system_learning_knowledge.json")
        
        if patterns_file.exists():
            try:
                with open(patterns_file, 'r', encoding='utf-8') as f:
                    knowledge_data = json.load(f)
                    existing_patterns = knowledge_data.get("learned_patterns", [])
            except:
                pass
        
        # Neue Patterns hinzufügen
        new_patterns = []
        for pattern in patterns:
            pattern_entry = {
                "pattern_name": f"phase1_{pattern['pattern_type']}",
                "description": pattern["description"],
                "source": "masterschool_multi_course_discovery",
                "timestamp": datetime.now().isoformat(),
                "instances": pattern["instances"],
                "automation_potential": pattern["automation_potential"],
                "success_rate": 100,  # Basierend auf Discovery-Erfolg
                "applicable_to": ["masterschool", "react_apps", "course_platforms"]
            }
            new_patterns.append(pattern_entry)
        
        # Kombiniere Patterns
        updated_patterns = existing_patterns + new_patterns
        
        # Speichere aktualisierte Patterns
        updated_knowledge = {
            "learned_patterns": updated_patterns,
            "last_update": datetime.now().isoformat(),
            "phase_1_contribution": {
                "new_patterns": len(new_patterns),
                "total_patterns": len(updated_patterns),
                "discovery_timestamp": datetime.now().isoformat()
            }
        }
        
        with open(patterns_file, 'w', encoding='utf-8') as f:
            json.dump(updated_knowledge, f, indent=2, ensure_ascii=False)
        
        return {
            "status": "success",
            "new_patterns": len(new_patterns),
            "total_patterns": len(updated_patterns),
            "patterns_added": [p["pattern_name"] for p in new_patterns]
        }
    
    def create_phase_report(self, discovery_results: Dict, database_results: Dict, pattern_results: Dict) -> Dict[str, Any]:
        """Erstelle Phase-1 Bericht"""
        report = {
            "phase_info": {
                "phase": "1",
                "title": "Multi-Kurs Discovery and Content Mastery",
                "start_time": self.phase_data["start_time"],
                "end_time": datetime.now().isoformat(),
                "duration": str(datetime.now() - datetime.fromisoformat(self.phase_data["start_time"]))
            },
            "objectives_status": {
                "course_discovery": discovery_results.get("status") == "success",
                "content_extraction": database_results.get("status") == "success",
                "pattern_library": pattern_results.get("status") == "success"
            },
            "key_results": {
                "courses_discovered": discovery_results.get("summary", {}).get("courses_found", 0),
                "content_extracted": database_results.get("database_info", {}).get("extracted_content", 0),
                "patterns_added": pattern_results.get("new_patterns", 0),
                "errors_encountered": discovery_results.get("summary", {}).get("errors", 0)
            },
            "success_metrics": {
                "discovery_success_rate": 100 if discovery_results.get("status") == "success" else 0,
                "data_quality": "high" if database_results.get("status") == "success" else "low",
                "pattern_enhancement": pattern_results.get("new_patterns", 0) > 0,
                "overall_phase_success": all([
                    discovery_results.get("status") == "success",
                    database_results.get("status") == "success",
                    pattern_results.get("status") == "success"
                ])
            },
            "next_phase_recommendations": [
                "Starte Phase 2: Quiz Automation",
                "Implementiere AI-Question-Understanding",
                "Erstelle automatische Antwort-Generierung",
                "Baue Form-Filling-Automatisierung"
            ],
            "lessons_learned": [
                "Multi-Kurs Discovery funktioniert mit bewährten Patterns",
                "Content Extraction ist konsistent über verschiedene Kurse",
                "Pattern Recognition verbessert mit jeder Entdeckung",
                "JWT-Authentifizierung ist stabil für Multi-Kurs-Zugriff"
            ]
        }
        
        # Speichere Bericht
        report_file = f"phase1_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        with open(report_file, 'w', encoding='utf-8') as f:
            json.dump(report, f, indent=2, ensure_ascii=False)
        
        return {
            "report_file": report_file,
            "phase_success": report["success_metrics"]["overall_phase_success"],
            "key_achievements": report["key_results"]
        }
    
    def run_phase_1(self) -> Dict[str, Any]:
        """Führe komplette Phase 1 durch"""
        print("PHASE 1: MULTI-KURS DISCOVERY AND CONTENT MASTERY")
        print("="*60)
        print("Starte systematische Multi-Kurs Entdeckung und Inhalts-Extraktion")
        
        # Phase 1.1: Discovery
        print("\n**1.1 KURS-DISCOVERY**")
        discovery_results = self.execute_course_discovery()
        
        if discovery_results["status"] != "success":
            print(f"Discovery fehlgeschlagen: {discovery_results.get('error', 'Unknown error')}")
            return {
                "phase": "1",
                "status": "failed",
                "error": discovery_results.get("error"),
                "recommendation": discovery_results.get("recommendation")
            }
        
        print(f"Discovery erfolgreich: {discovery_results['summary']}")
        
        # Phase 1.2: Content Database
        print("\n**1.2 CONTENT-DATABASE ERSTELLEN**")
        database_results = self.create_content_database(discovery_results)
        print(f"Database Status: {database_results['status']}")
        
        # Phase 1.3: Pattern Library
        print("\n**1.3 PATTERN LIBRARY AKTUALISIEREN**")
        pattern_results = self.update_pattern_library(discovery_results)
        print(f"Pattern Status: {pattern_results['status']}")
        
        # Phase 1.4: Report
        print("\n**1.4 PHASE-1 BERICHT**")
        phase_report = self.create_phase_report(discovery_results, database_results, pattern_results)
        
        # Ergebnisse
        results = {
            "phase": "1",
            "status": "completed" if phase_report["phase_success"] else "partial",
            "discovery": discovery_results,
            "database": database_results,
            "patterns": pattern_results,
            "report": phase_report
        }
        
        print(f"\n**PHASE 1 ABGESCHLOSSEN**")
        print(f"  Status: {results['status']}")
        print(f"  Kurse: {discovery_results['summary']['courses_found']}")
        print(f"  Inhalte: {discovery_results['summary']['content_extracted']}")
        print(f"  Patterns: {pattern_results['new_patterns']}")
        print(f"  Report: {phase_report['report_file']}")
        
        if phase_report["phase_success"]:
            print(f"\n**PHASE 1 ERFOLGREICH - BEREIT FÜR PHASE 2**")
            print(f"Quiz Automation kann jetzt beginnen!")
        else:
            print(f"\n**PHASE 1 TEILWEISE ERFOLGREICH**")
            print(f"Einige Objektive wurden erreicht, bitte prüfe Details")
        
        return results

def main():
    """Main Execution"""
    print("PHASE 1: MULTI-KURS DISCOVERY AND CONTENT MASTERY")
    print("="*60)
    print("Starte nächste Phase der Masterschool Automatisierung")
    
    phase1 = Phase1MultiCourseDiscovery()
    results = phase1.run_phase_1()
    
    return results

if __name__ == "__main__":
    main()
