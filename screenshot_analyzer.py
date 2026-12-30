#!/usr/bin/env python3
"""
Screenshot Analyzer für Masterschool Learning Journey
Analysiert erstellte Screenshots und erkennt alle interaktiven Elemente
"""

import os
import json
from datetime import datetime
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.action_chains import ActionChains
import time
import re

from masterschool_vision_debug import (
    diagnose_page,
    read_browser_state,
    resolve_masterschool_login_url,
    safe_url,
    wait_for_browser_state,
)

class ScreenshotAnalyzer:
    def __init__(self):
        self.login_url = resolve_masterschool_login_url()
        if not self.login_url:
            print("Login-URL nicht konfiguriert (MASTERSCHOOL_LOGIN_URL setzen oder jwt_token_manager nutzen)")
        self.driver = None
        self.analysis_results = []
        self.interactive_elements = []
        self.last_page_diagnostic = None
        
    def setup_driver(self):
        """Setup Chrome Driver"""
        chrome_options = Options()
        chrome_options.add_argument("--disable-blink-features=AutomationControlled")
        chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
        chrome_options.add_experimental_option('useAutomationExtension', False)
        chrome_options.add_argument("--disable-gpu")
        chrome_options.add_argument("--no-sandbox")
        chrome_options.add_argument("--disable-dev-shm-usage")
        chrome_options.add_argument("--window-size=1920,1080")
        
        try:
            chromedriver_path = os.path.expanduser("~/bin/chromedriver")
            if not os.path.exists(chromedriver_path):
                chromedriver_path = "/opt/homebrew/bin/chromedriver"
            
            service = Service(chromedriver_path)
            self.driver = webdriver.Chrome(service=service, options=chrome_options)
            self.driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
            print(f"Chrome Driver initialisiert: {chromedriver_path}")
            return True
        except Exception as e:
            print(f"Chrome Driver Fehler: {e}")
            return False
    
    def login(self):
        """Login zur Masterschool mit Zustandsprüfung statt fester Wartezeit"""
        try:
            if not self.login_url:
                print("Login fehlgeschlagen: keine Login-URL konfiguriert")
                return False
            print("Login zur Masterschool...")
            self.driver.get(self.login_url)
            state = wait_for_browser_state(self.driver, timeout=10.0, poll=0.2)
            self.last_page_diagnostic = state
            evidence = ", ".join(state.get("evidence") or [])
            print(f"Seitenzustand: {state.get('state')} ({state.get('confidence', 0):.2f}) | {evidence or 'keine'}")
            if state.get("state") in ("dashboard", "course", "quiz"):
                print("Login erfolgreich")
                return True
            if state.get("state") == "login_required":
                print("Login fehlgeschlagen: Login-Seite erkannt (Token abgelaufen oder ungültig?)")
            elif state.get("state") == "email_verification":
                print("Login fehlgeschlagen: E-Mail-Verifizierung erforderlich")
            elif state.get("state") == "error":
                print(f"Login fehlgeschlagen: Fehlerzustand ({evidence or 'unbekannt'})")
            else:
                print(f"Login fehlgeschlagen: Zustand {state.get('state')} (Timeout={state.get('timed_out')})")
            return False
                
        except Exception as e:
            print(f"Login Fehler: {e}")
            return False
    
    def analyze_screenshots(self):
        """Analysiert vorhandene Screenshots lokal (OCR, Farbe, Layout, Seitenzustand)"""
        try:
            print("\n=== SCREENSHOT ANALYSE ===")
            
            screenshot_files = sorted(
                f for f in os.listdir('.')
                if f.lower().endswith('.png') and 'screenshot' in f.lower()
            )
            print(f"Gefundene Screenshots: {len(screenshot_files)}")
            diagnostics = []
            for screenshot in screenshot_files:
                diag = diagnose_page(screenshot=screenshot)
                entry = {
                    "file": screenshot,
                    "state": diag.get("state"),
                    "confidence": diag.get("confidence", 0),
                    "evidence": diag.get("evidence") or [],
                    "elapsed_ms": diag.get("elapsed_ms", 0),
                    "ocr_excerpt": (diag.get("image") or {}).get("ocr_excerpt", ""),
                    "image_error": (diag.get("image") or {}).get("error"),
                }
                diagnostics.append(entry)
                print(f"  - {screenshot}: {entry['state']} ({entry['confidence']:.2f}) | {', '.join(entry['evidence'][:3]) or 'keine Belege'}")
                if entry["image_error"]:
                    print(f"    Bildanalyse: {entry['image_error']}")
            self.analysis_results = diagnostics
            if diagnostics:
                report_path = f"screenshot_vision_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
                with open(report_path, 'w', encoding='utf-8') as f:
                    json.dump({"timestamp": datetime.now().isoformat(), "diagnostics": diagnostics}, f, indent=2, ensure_ascii=False)
                print(f"Vision-Report gespeichert: {report_path}")
            return screenshot_files
            
        except Exception as e:
            print(f"Screenshot-Analyse Fehler: {e}")
            return []
    
    def comprehensive_element_analysis(self):
        """Umfassende Analyse aller Seitenelemente"""
        try:
            print("\n=== UMFASSENDE ELEMENT-ANALYSE ===")
            
            # Zurück zur Hauptseite
            if not self.login_url:
                print("Element-Analyse Fehler: keine Login-URL konfiguriert")
                return {}, ""
            self.driver.get(self.login_url)
            nav_state = wait_for_browser_state(self.driver, timeout=8.0, poll=0.2)
            self.last_page_diagnostic = nav_state
            
            # Screenshot für Vergleich + lokale Diagnose
            comparison_screenshot = f"comparison_{datetime.now().strftime('%H%M%S')}.png"
            self.driver.save_screenshot(comparison_screenshot)
            self.last_page_diagnostic.update(
                diagnose_page(
                    url=self.driver.current_url,
                    title=self.driver.title,
                    screenshot=comparison_screenshot,
                )
            )
            
            # Alle möglichen interaktiven Elemente finden
            element_categories = {
                "navigation_buttons": [],
                "action_buttons": [],
                "continue_buttons": [],
                "next_buttons": [],
                "go_buttons": [],
                "green_arrows": [],
                "session_buttons": [],
                "course_links": [],
                "lesson_links": [],
                "quiz_elements": [],
                "progress_indicators": [],
                "menu_elements": []
            }
            
            # 1. Navigation Buttons (Home, Calendar, Program etc.)
            nav_selectors = [
                "a[href*='home']", "a[href*='calendar']", "a[href*='program']",
                "a[href*='learning']", "a[href*='journey']", "a[href*='profile']",
                "button:contains('Home')", "button:contains('Calendar')", 
                "button:contains('Program')", "button:contains('Learning journey')",
                "[data-testid*='nav']", "[class*='nav']"
            ]
            
            for selector in nav_selectors:
                try:
                    elements = self.driver.find_elements(By.CSS_SELECTOR, selector)
                    for element in elements:
                        text = element.text.strip()
                        href = element.get_attribute('href')
                        if text or href:
                            element_categories["navigation_buttons"].append({
                                "text": text,
                                "href": href,
                                "selector": selector,
                                "visible": element.is_displayed(),
                                "clickable": element.is_enabled()
                            })
                except:
                    continue
            
            # 2. Action Buttons (Go, Continue, Next)
            action_keywords = ['go', 'continue', 'next', 'start', 'begin', 'proceed', 'advance']
            action_selectors = [
                "button", "a[role='button']", "[role='button']", 
                ".MuiButton-root", ".btn", "[class*='button']"
            ]
            
            for selector in action_selectors:
                try:
                    elements = self.driver.find_elements(By.CSS_SELECTOR, selector)
                    for element in elements:
                        text = element.text.strip().lower()
                        if any(keyword in text for keyword in action_keywords):
                            category = "go_buttons" if "go" in text else \
                                      "continue_buttons" if "continue" in text else \
                                      "next_buttons" if "next" in text else "action_buttons"
                            
                            element_categories[category].append({
                                "text": element.text.strip(),
                                "selector": selector,
                                "visible": element.is_displayed(),
                                "clickable": element.is_enabled(),
                                "position": element.location,
                                "size": element.size
                            })
                except:
                    continue
            
            # 3. Grüne Pfeile und Fortschritts-Indikatoren
            green_selectors = [
                "[class*='green']", "[style*='green']", "[style*='#00']",
                "[class*='arrow']", "[class*='next']", "[class*='forward']",
                "[data-testid*='next']", "[data-testid*='continue']"
            ]
            
            for selector in green_selectors:
                try:
                    elements = self.driver.find_elements(By.CSS_SELECTOR, selector)
                    for element in elements:
                        element_categories["green_arrows"].append({
                            "text": element.text.strip(),
                            "selector": selector,
                            "visible": element.is_displayed(),
                            "clickable": element.is_enabled()
                        })
                except:
                    continue
            
            # 4. Session-spezifische Buttons
            session_selectors = [
                "button:contains('session')", "a:contains('session')",
                "[data-testid*='session']", "[class*='session']"
            ]
            
            for selector in session_selectors:
                try:
                    elements = self.driver.find_elements(By.CSS_SELECTOR, selector)
                    for element in elements:
                        text = element.text.strip()
                        if "session" in text.lower():
                            element_categories["session_buttons"].append({
                                "text": text,
                                "selector": selector,
                                "visible": element.is_displayed(),
                                "clickable": element.is_enabled()
                            })
                except:
                    continue
            
            # 5. Kurs- und Lession-Links
            course_selectors = [
                "a[href*='course']", "a[href*='lesson']", "a[href*='unit']",
                "[data-testid*='course']", "[data-testid*='lesson']",
                "[class*='course']", "[class*='lesson']", "[class*='unit']"
            ]
            
            for selector in course_selectors:
                try:
                    elements = self.driver.find_elements(By.CSS_SELECTOR, selector)
                    for element in elements:
                        text = element.text.strip()
                        href = element.get_attribute('href')
                        if text and (href or any(keyword in text.lower() for keyword in ['se', 'lesson', 'unit', 'course'])):
                            category = "course_links" if "course" in text.lower() or "se" in text.lower() else "lesson_links"
                            element_categories[category].append({
                                "text": text,
                                "href": href,
                                "selector": selector,
                                "visible": element.is_displayed(),
                                "clickable": element.is_enabled()
                            })
                except:
                    continue
            
            # 6. Quiz-Elemente
            quiz_selectors = [
                "[data-testid*='quiz']", "[class*='quiz']",
                "[data-testid*='question']", "[class*='question']",
                "input[type='radio']", "input[type='checkbox']",
                ".quiz-option", ".question-option"
            ]
            
            for selector in quiz_selectors:
                try:
                    elements = self.driver.find_elements(By.CSS_SELECTOR, selector)
                    for element in elements:
                        element_categories["quiz_elements"].append({
                            "text": element.text.strip(),
                            "selector": selector,
                            "visible": element.is_displayed(),
                            "clickable": element.is_enabled(),
                            "tag": element.tag_name
                        })
                except:
                    continue
            
            # 7. Fortschritts-Indikatoren
            progress_selectors = [
                "[class*='progress']", "[class*='completion']", "[class*='status']",
                "[data-testid*='progress']", "[role='progressbar']",
                ".progress-bar", ".completion-indicator"
            ]
            
            for selector in progress_selectors:
                try:
                    elements = self.driver.find_elements(By.CSS_SELECTOR, selector)
                    for element in elements:
                        element_categories["progress_indicators"].append({
                            "text": element.text.strip(),
                            "selector": selector,
                            "visible": element.is_displayed(),
                            "tag": element.tag_name
                        })
                except:
                    continue
            
            # 8. Menü-Elemente
            menu_selectors = [
                "[class*='menu']", "[role='menu']", "[aria-haspopup]",
                "[data-testid*='menu']", ".dropdown", ".hamburger"
            ]
            
            for selector in menu_selectors:
                try:
                    elements = self.driver.find_elements(By.CSS_SELECTOR, selector)
                    for element in elements:
                        element_categories["menu_elements"].append({
                            "text": element.text.strip(),
                            "selector": selector,
                            "visible": element.is_displayed(),
                            "clickable": element.is_enabled()
                        })
                except:
                    continue
            
            return element_categories, comparison_screenshot
            
        except Exception as e:
            print(f"Element-Analyse Fehler: {e}")
            return {}, ""
    
    def interactive_element_testing(self, element_categories):
        """Interaktives Testen der gefundenen Elemente"""
        try:
            print("\n=== INTERAKTIVES ELEMENT-TESTING ===")
            
            test_results = []
            
            # Teste jede Kategorie
            for category, elements in element_categories.items():
                if not elements:
                    continue
                    
                print(f"\n--- Teste {category.upper()} ({len(elements)} Elemente) ---")
                
                for i, element in enumerate(elements[:3]):  # Top 3 pro Kategorie
                    try:
                        print(f"  {i+1}. Teste: {element['text'][:50]}")
                        
                        # Screenshot vor Klick + Ausgangszustand
                        before_screenshot = f"test_{category}_{i+1}_before_{datetime.now().strftime('%H%M%S')}.png"
                        self.driver.save_screenshot(before_screenshot)
                        click_baseline = read_browser_state(self.driver)
                        
                        # Element klicken
                        if element.get('href'):
                            self.driver.get(element['href'])
                        else:
                            # Element neu finden und klicken
                            try:
                                clickable_element = self.driver.find_element(By.CSS_SELECTOR, element['selector'])
                                clickable_element.click()
                            except:
                                continue
                        
                        wait_for_browser_state(
                            self.driver,
                            timeout=4.0,
                            poll=0.2,
                            require_change_from=click_baseline,
                        )
                        
                        # Screenshot nach Klick + Zustandsdiagnose
                        after_screenshot = f"test_{category}_{i+1}_after_{datetime.now().strftime('%H%M%S')}.png"
                        self.driver.save_screenshot(after_screenshot)
                        after_diag = diagnose_page(
                            url=self.driver.current_url,
                            title=self.driver.title,
                            screenshot=after_screenshot,
                        )
                        
                        # Neue Seite analysieren
                        new_url = safe_url(self.driver.current_url)
                        new_title = self.driver.title
                        
                        test_result = {
                            "category": category,
                            "element_index": i,
                            "element_text": element['text'],
                            "element_selector": element['selector'],
                            "before_screenshot": before_screenshot,
                            "after_screenshot": after_screenshot,
                            "new_url": new_url,
                            "new_title": new_title,
                            "page_state": after_diag.get("state"),
                            "page_evidence": after_diag.get("evidence") or [],
                            "success": True,
                            "timestamp": datetime.now().isoformat()
                        }
                        
                        test_results.append(test_result)
                        print(f"    Erfolg: {new_url}")
                        
                        # Zurück zur Hauptseite
                        if self.login_url:
                            self.driver.get(self.login_url)
                            wait_for_browser_state(self.driver, timeout=6.0, poll=0.2)
                        
                    except Exception as e:
                        print(f"    Fehler: {e}")
                        test_results.append({
                            "category": category,
                            "element_index": i,
                            "element_text": element['text'],
                            "error": str(e),
                            "success": False,
                            "timestamp": datetime.now().isoformat()
                        })
            
            return test_results
            
        except Exception as e:
            print(f"Interactive Testing Fehler: {e}")
            return []
    
    def user_interaction_prompt(self, element_categories):
        """User-Interaktion für schnellere Erkennung"""
        try:
            print("\n=== USER-INTERAKTION FÜR SCHNELLE ERKENNUNG ===")
            
            # Finde die vielversprechendsten Elemente
            promising_elements = []
            
            for category, elements in element_categories.items():
                for element in elements:
                    if element.get('visible', False) and element.get('clickable', True):
                        promising_elements.append({
                            "category": category,
                            "text": element['text'],
                            "selector": element['selector']
                        })
            
            # Sortiere nach Relevanz
            priority_categories = [
                "continue_buttons", "next_buttons", "go_buttons", 
                "green_arrows", "session_buttons", "course_links"
            ]
            
            prioritized_elements = []
            for category in priority_categories:
                if category in element_categories:
                    for element in element_categories[category]:
                        if element.get('visible', False):
                            prioritized_elements.append({
                                "category": category,
                                "text": element['text'],
                                "selector": element['selector'],
                                "priority": priority_categories.index(category)
                            })
            
            print(f"\nTop-Priorität Elemente zum Testen:")
            for i, element in enumerate(prioritized_elements[:10]):
                print(f"  {i+1}. [{element['category']}] {element['text'][:50]} (Priority: {element['priority']})")
            
            # Screenshot mit Element-Hervorhebung
            if prioritized_elements:
                try:
                    # JavaScript zum Hervorheben
                    highlight_script = """
                    elements = [];
                    %s
                    elements.forEach(function(element, index) {
                        if (element && element.style) {
                            element.style.border = '3px solid red';
                            element.style.backgroundColor = 'yellow';
                            element.style.zIndex = '9999';
                        }
                    });
                    """
                    
                    # Elemente für JavaScript vorbereiten
                    element_js = ""
                    for i, element in enumerate(prioritized_elements[:5]):
                        try:
                            found_element = self.driver.find_element(By.CSS_SELECTOR, element['selector'])
                            element_js += f"elements.push(document.querySelector('{element['selector']}'));\n"
                        except:
                            continue
                    
                    if element_js:
                        self.driver.execute_script(highlight_script % element_js)
                        
                        # Screenshot mit Hervorhebung
                        highlight_screenshot = f"user_interaction_highlight_{datetime.now().strftime('%H%M%S')}.png"
                        self.driver.save_screenshot(highlight_screenshot)
                        
                        print(f"\nScreenshot mit hervorgehobenen Elementen: {highlight_screenshot}")
                        print("Diese Elemente können für schnelle Tests angeklickt werden.")
                        
                except Exception as e:
                    print(f"Hervorhebungs-Fehler: {e}")
            
            return prioritized_elements
            
        except Exception as e:
            print(f"User Interaction Prompt Fehler: {e}")
            return []
    
    def comprehensive_analysis_report(self, element_categories, test_results, prioritized_elements):
        """Umfassender Analyse-Report"""
        try:
            print("\n=== UMFASSENDER ANALYSE-REPORT ===")
            
            # Zusammenfassung
            total_elements = sum(len(elements) for elements in element_categories.values())
            successful_tests = len([t for t in test_results if t.get('success', False)])
            
            summary = {
                "timestamp": datetime.now().isoformat(),
                "total_elements_found": total_elements,
                "successful_tests": successful_tests,
                "test_success_rate": f"{(successful_tests/len(test_results)*100):.1f}%" if test_results else "0%",
                "element_categories": {k: len(v) for k, v in element_categories.items()},
                "prioritized_elements": len(prioritized_elements)
            }
            
            print(f"\nZusammenfassung:")
            print(f"  Gesamtelemente gefunden: {total_elements}")
            print(f"  Erfolgreiche Tests: {successful_tests}/{len(test_results)}")
            print(f"  Erfolgquote: {summary['test_success_rate']}")
            
            print(f"\nElement-Kategorien:")
            for category, count in summary['element_categories'].items():
                if count > 0:
                    print(f"  {category}: {count}")
            
            # Detaillierte Ergebnisse
            results = {
                "summary": summary,
                "element_categories": element_categories,
                "test_results": test_results,
                "prioritized_elements": prioritized_elements,
                "recommendations": self.generate_recommendations(element_categories, test_results)
            }
            
            # Speichern
            filename = f"screenshot_analysis_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(results, f, indent=2, ensure_ascii=False)
            
            print(f"\nAnalyse-Report gespeichert: {filename}")
            return filename, results
            
        except Exception as e:
            print(f"Report-Erstellung Fehler: {e}")
            return None, None
    
    def generate_recommendations(self, element_categories, test_results):
        """Generiert Empfehlungen basierend auf der Analyse"""
        recommendations = []
        
        # Button-Empfehlungen
        if element_categories.get("continue_buttons"):
            recommendations.append({
                "type": "automation",
                "priority": "high",
                "description": "Continue-Buttons gefunden - können für automatischen Fortschritt genutzt werden",
                "elements": len(element_categories["continue_buttons"])
            })
        
        if element_categories.get("next_buttons"):
            recommendations.append({
                "type": "automation",
                "priority": "high", 
                "description": "Next-Buttons gefunden - ideal für schrittweise Automatisierung",
                "elements": len(element_categories["next_buttons"])
            })
        
        if element_categories.get("go_buttons"):
            recommendations.append({
                "type": "automation",
                "priority": "medium",
                "description": "Go-Buttons gefunden - können für schnelle Navigation genutzt werden",
                "elements": len(element_categories["go_buttons"])
            })
        
        # Kurs-Empfehlungen
        if element_categories.get("course_links"):
            recommendations.append({
                "type": "navigation",
                "priority": "high",
                "description": "Kurs-Links gefunden - direkter Zugang zu Kursinhalten möglich",
                "elements": len(element_categories["course_links"])
            })
        
        # Quiz-Empfehlungen
        if element_categories.get("quiz_elements"):
            recommendations.append({
                "type": "automation",
                "priority": "medium",
                "description": "Quiz-Elemente gefunden - automatische Beantwortung möglich",
                "elements": len(element_categories["quiz_elements"])
            })
        
        # Test-Erfolgs-Empfehlungen
        successful_tests = [t for t in test_results if t.get('success', False)]
        if len(successful_tests) > len(test_results) * 0.7:
            recommendations.append({
                "type": "success",
                "priority": "high",
                "description": f"Hohe Test-Erfolgsquote ({len(successful_tests)}/{len(test_results)}) - Automatisierung vielversprechend"
            })
        
        return recommendations
    
    def cleanup(self):
        """Cleanup"""
        if self.driver:
            try:
                self.driver.quit()
                print("Driver beendet")
            except:
                pass
    
    def run_comprehensive_analysis(self):
        """Führt die umfassende Screenshot-Analyse durch"""
        try:
            print("=== SCREENSHOT ANALYZER FÜR MASTERSCHOOL ===")
            print("Analysiert Screenshots und erkennt alle interaktiven Elemente")
            print()
            
            # Setup
            if not self.setup_driver():
                return False
            
            # Login
            if not self.login():
                return False
            
            # 1. Screenshots analysieren
            screenshot_files = self.analyze_screenshots()
            
            # 2. Umfassende Element-Analyse
            element_categories, comparison_screenshot = self.comprehensive_element_analysis()
            
            # 3. Interaktives Testing
            test_results = self.interactive_element_testing(element_categories)
            
            # 4. User-Interaktion Prompt
            prioritized_elements = self.user_interaction_prompt(element_categories)
            
            # 5. Umfassender Report
            filename, results = self.comprehensive_analysis_report(element_categories, test_results, prioritized_elements)
            
            print("\n=== SCREENSHOT ANALYSE ABGESCHLOSSEN ===")
            if results:
                summary = results['summary']
                print(f"Gesamtelemente: {summary['total_elements_found']}")
                print(f"Erfolgreiche Tests: {summary['successful_tests']}")
                print(f"Erfolgquote: {summary['test_success_rate']}")
                
                if results['recommendations']:
                    print(f"\nEmpfehlungen:")
                    for rec in results['recommendations']:
                        print(f"  - {rec['description']}")
            
            return True
            
        except Exception as e:
            print(f"Comprehensive Analysis Fehler: {e}")
            return False
        finally:
            self.cleanup()

def main():
    """Main Execution"""
    analyzer = ScreenshotAnalyzer()
    analyzer.run_comprehensive_analysis()

if __name__ == "__main__":
    main()
