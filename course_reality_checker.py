#!/usr/bin/env python3
"""
Course Reality Checker
Unterscheidet echte Kurse von Mock/Simulation-Daten
"""

import json
import time
from datetime import datetime
from pathlib import Path
from typing import Dict, Any, List


class CourseRealityChecker:
    """Prüft echte vs simulierte Kurse"""
    
    def __init__(self):
        self.project_root = Path(__file__).parent
        self.progress_file = self.project_root / "masterschool_progress.json"
        self.enhanced_file = self.project_root / "enhanced_masterschool_progress.json"
        
    def check_reality_status(self) -> Dict[str, Any]:
        """Prüft den Realitätsstatus der Kurse"""
        print("## COURSE REALITY CHECKER ##")
        print("=" * 50)
        print("Unterscheide echte Kurse von Simulationen...")
        
        results = {
            "real_courses": [],
            "mock_courses": [],
            "suspicious_data": [],
            "reality_score": 0
        }
        
        # 1. Echte Progress Datei prüfen
        if self.progress_file.exists():
            real_progress = self._check_real_progress()
            results["real_courses"].extend(real_progress["courses"])
            results["suspicious_data"].extend(real_progress["suspicious"])
        
        # 2. Enhanced/Simulated Datei prüfen
        if self.enhanced_file.exists():
            enhanced_progress = self._check_enhanced_progress()
            results["mock_courses"].extend(enhanced_progress["courses"])
            results["suspicious_data"].extend(enhanced_progress["suspicious"])
        
        # 3. Reality Score berechnen
        results["reality_score"] = self._calculate_reality_score(results)
        
        return results
    
    def _check_real_progress(self) -> Dict[str, Any]:
        """Prüft echte Progress Daten"""
        print("\n## ECHTE PROGRESS DATEN ##")
        print("=" * 40)
        
        try:
            with open(self.progress_file, 'r') as f:
                progress_data = json.load(f)
            
            courses = []
            suspicious = []
            
            # Track prüfen
            track = progress_data.get("track", "")
            if track:
                print(f"✅ Echter Track gefunden: {track}")
                courses.append({
                    "source": "real_progress",
                    "track": track,
                    "progress": progress_data.get("overall_progress", 0),
                    "units_completed": progress_data.get("units_completed", 0),
                    "total_units": progress_data.get("total_units", 0),
                    "login_link": progress_data.get("last_login_link", ""),
                    "status": progress_data.get("status", "unknown")
                })
            else:
                suspicious.append("Kein Track in real_progress gefunden")
            
            # Login Link prüfen
            login_link = progress_data.get("last_login_link", "")
            if login_link and "/login-proxy/" in login_link:
                print(f"✅ Echter Login Link: {login_link[:50]}...")
            else:
                suspicious.append("Kein gültiger Login Link in real_progress")
            
            # Quiz Scores prüfen
            quiz_scores = progress_data.get("quiz_scores", [])
            if quiz_scores:
                avg_score = sum(q.get("score", 0) for q in quiz_scores) / len(quiz_scores)
                print(f"✅ Echte Quiz Scores: {avg_score:.1f}% Durchschnitt")
            else:
                suspicious.append("Keine Quiz Scores in real_progress")
            
            return {
                "courses": courses,
                "suspicious": suspicious,
                "source": "real_progress"
            }
            
        except Exception as e:
            print(f"❌ Fehler beim Lesen real_progress: {e}")
            return {"courses": [], "suspicious": [f"real_progress error: {e}"]}
    
    def _check_enhanced_progress(self) -> Dict[str, Any]:
        """Prüft Enhanced/Simulierte Daten"""
        print("\n## ENHANCED/SIMULIERTE DATEN ##")
        print("=" * 40)
        
        try:
            with open(self.enhanced_file, 'r') as f:
                enhanced_data = json.load(f)
            
            courses = []
            suspicious = []
            
            # Course Catalog prüfen
            course_catalog = enhanced_data.get("course_catalog", {})
            if course_catalog:
                print(f"📝 Course Catalog gefunden mit {len(course_catalog)} Kursen")
                
                for course_code, course_info in course_catalog.items():
                    # Das sind simulierte Kurse!
                    courses.append({
                        "source": "enhanced_simulation",
                        "code": course_code,
                        "name": course_info.get("name", ""),
                        "progress": course_info.get("progress_percentage", 0),
                        "status": course_info.get("status", "unknown"),
                        "difficulty": course_info.get("difficulty", ""),
                        "estimated_hours": course_info.get("estimated_hours", 0)
                    })
                    
                    print(f"📝 SIMULIERT: {course_code} - {course_info.get('name', '')}")
                
                # Enhanced ist immer simuliert!
                suspicious.append("enhanced_masterschool_progress.json enthält simulierte Kurse")
            
            return {
                "courses": courses,
                "suspicious": suspicious,
                "source": "enhanced_simulation"
            }
            
        except Exception as e:
            print(f"❌ Fehler beim Lesen enhanced_progress: {e}")
            return {"courses": [], "suspicious": [f"enhanced_progress error: {e}"]}
    
    def _calculate_reality_score(self, results: Dict[str, Any]) -> float:
        """Berechnet Reality Score (0-100)"""
        real_count = len(results["real_courses"])
        mock_count = len(results["mock_courses"])
        suspicious_count = len(results["suspicious_data"])
        
        # Basis: Real courses sind gut
        base_score = real_count * 25
        
        # Abzug: Mock courses
        mock_penalty = mock_count * 10
        
        # Abzug: Suspicious data
        suspicious_penalty = suspicious_count * 5
        
        final_score = max(0, base_score - mock_penalty - suspicious_penalty)
        
        print(f"\n## REALITY SCORE ##")
        print(f"Real Courses: +{real_count * 25}")
        print(f"Mock Courses: -{mock_count * 10}")
        print(f"Suspicious Data: -{suspicious_count * 5}")
        print(f"Final Score: {final_score}/100")
        
        return final_score
    
    def show_reality_summary(self, results: Dict[str, Any]) -> None:
        """Zeigt Reality Zusammenfassung"""
        print("\n## REALITY ZUSAMMENFASSUNG ##")
        print("=" * 50)
        
        print(f"📊 Reality Score: {results['reality_score']}/100")
        
        if results['reality_score'] >= 75:
            print("✅ HOHE REALITÄT - Meist echte Daten")
        elif results['reality_score'] >= 50:
            print("⚠️  MITTEL REALITÄT - Gemischt echt/simuliert")
        else:
            print("❌ NIEDRIGE REALITÄT - Meist simuliert")
        
        print(f"\n📈 Echte Kurse: {len(results['real_courses'])}")
        for course in results['real_courses']:
            print(f"  ✅ {course.get('track', 'Unknown')} ({course.get('progress', 0)}%)")
        
        print(f"\n📝 Simulierte Kurse: {len(results['mock_courses'])}")
        for course in results['mock_courses']:
            print(f"  📝 {course.get('code', 'Unknown')} - {course.get('name', '')} ({course.get('progress', 0)}%)")
        
        if results['suspicious_data']:
            print(f"\n⚠️  Verdächtige Daten:")
            for item in results['suspicious_data']:
                print(f"  ⚠️  {item}")
    
    def get_next_real_action(self) -> str:
        """Gibt nächste echte Aktion zurück"""
        print("\n## NÄCHSTE ECHTE AKTION ##")
        print("=" * 40)
        
        # Wenn wir echte Kurse haben, fokussieren wir darauf
        if self.progress_file.exists():
            with open(self.progress_file, 'r') as f:
                progress_data = json.load(f)
            
            track = progress_data.get("track", "")
            progress = progress_data.get("overall_progress", 0)
            
            if track and progress < 100:
                return f"Vervollständige echten Kurs: {track} ({progress}% → 100%)"
            elif track and progress == 100:
                return f"Echter Kurs {track} abgeschlossen - Nächsten echten Kurs starten!"
            else:
                return "Echten Kurs mit Login Link starten"
        
        return "Zuerst echten Kurs mit Login Link einrichten"


def main():
    """Main Execution"""
    print("## COURSE REALITY CHECKER ##")
    print("🔍 UNTSCHEIDET ECHTE KURSE VON SIMULATIONEN")
    print("=" * 60)
    
    checker = CourseRealityChecker()
    
    # Reality Check
    results = checker.check_reality_status()
    
    # Zusammenfassung
    checker.show_reality_summary(results)
    
    # Nächste Aktion
    next_action = checker.get_next_real_action()
    print(f"\n🎯 NÄCHSTE ECHTE AKTION: {next_action}")
    
    print("\n✅ Reality Check abgeschlossen!")


if __name__ == "__main__":
    main()
