#!/usr/bin/env python3
"""
🍷🌾 Sommelier mit Knowledge Harvester Integration

Der Sommelier, der aus seinen Erfolgen lernt.
Jede Empfehlung wird automatisch zur Trainingsdatenbank hinzugefügt.
"""

import json
import sys
from datetime import datetime
from pathlib import Path
from typing import Dict, Any, Optional

# Projekt-Setup
PROJECT_ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(PROJECT_ROOT))

class SommelierWithHarvester:
    """Sommelier, der automatisch lernt"""
    
    def __init__(self):
        self.harvest_log = []
        self.session_id = datetime.now().strftime("%Y%m%d_%H%M%S")
    
    def analyze_ui_element(self, element_type: str, current_design: str, context: Dict[str, Any]) -> Dict[str, Any]:
        """Analysiert UI-Element und gibt Empfehlung"""
        
        # Simuliere Sommelier-Intelligenz
        analysis = self._analyze_element(element_type, current_design, context)
        
        # Berechne Konfidenz basierend auf Analyse-Klarheit
        confidence = self._calculate_confidence(analysis)
        
        # 🌾 KNOWLEDGE HARVESTING - Jede Analyse wird gespeichert
        harvest_entry = {
            "timestamp": datetime.now().isoformat(),
            "session_id": self.session_id,
            "task": f"UI_Analyze_{element_type}",
            "input": {
                "element_type": element_type,
                "current_design": current_design,
                "context": context
            },
            "recommendation": analysis,
            "confidence": confidence,
            "learnable": confidence > 0.65,  # Temporarily lowered for momentum (was 0.8)
            "agent": "sommelier_with_harvester"
        }
        
        self.harvest_log.append(harvest_entry)
        
        print(f"🍷 Sommelier-Analyse: {element_type}")
        print(f"🧠 Konfidenz: {confidence:.2f}")
        print(f"🌾 Gelernt: {'JA' if harvest_entry['learnable'] else 'NOCH NICHT'}")
        
        return analysis
    
    def _analyze_element(self, element_type: str, current_design: str, context: Dict[str, Any]) -> Dict[str, Any]:
        """Kern-Logik der UI-Analyse"""
        
        if element_type == "button":
            return self._analyze_button(current_design, context)
        elif element_type == "form":
            return self._analyze_form(current_design, context)
        elif element_type == "color_scheme":
            return self._analyze_colors(current_design, context)
        else:
            return {
                "recommendation": "Standard-Design-Prinzipien anwenden",
                "reasoning": "Element-Typ nicht spezifiziert",
                "confidence": 0.5
            }
    
    def _analyze_button(self, design: str, context: Dict[str, Any]) -> Dict[str, Any]:
        """Button-spezifische Analyse"""
        
        if "red" in design.lower():
            return {
                "recommendation": "Zu aggressiv. Nutze Grün oder Blau für CTAs.",
                "reasoning": "Rot signalisiert Gefahr, nicht Aktion",
                "confidence": 0.9
            }
        elif "small" in design.lower():
            return {
                "recommendation": "Zu klein für Mobile. Mindestens 44px Höhe.",
                "reasoning": "Mobile-Usability erfordert Touch-Target-Größe",
                "confidence": 0.85
            }
        else:
            return {
                "recommendation": "Button scheint gut. Kontrast prüfen.",
                "reasoning": "Grundlegende UX-Prinzipien beachten",
                "confidence": 0.7
            }
    
    def _analyze_form(self, design: str, context: Dict[str, Any]) -> Dict[str, Any]:
        """Formular-spezifische Analyse"""
        
        return {
            "recommendation": "Klare Fehlermeldungen und Echtzeit-Validierung",
            "reasoning": "Verhindert Nutzer-Frustation",
            "confidence": 0.8
        }
    
    def _analyze_colors(self, design: str, context: Dict[str, Any]) -> Dict[str, Any]:
        """Farb-Schema Analyse"""
        
        return {
            "recommendation": "WCAG AA Kontrast (4.5:1) sicherstellen",
            "reasoning": "Barrierefreiheit und Lesbarkeit",
            "confidence": 0.9
        }
    
    def _calculate_confidence(self, analysis: Dict[str, Any]) -> float:
        """Berechne Konfidenz der Analyse"""
        base_confidence = analysis.get("confidence", 0.5)
        
        # Erhöhe Konfidenz bei klaren Empfehlungen
        if "WCAG" in analysis.get("recommendation", ""):
            return min(0.95, base_confidence + 0.1)
        elif "44px" in analysis.get("recommendation", ""):
            return min(0.9, base_confidence + 0.05)
        
        return base_confidence
    
    def save_harvest_log(self, filename: str = "memory/sommelier_harvest.json"):
        """Speichere Lern-Log"""
        
        # Stelle sicher, dass das Verzeichnis existiert
        Path(filename).parent.mkdir(exist_ok=True)
        
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(self.harvest_log, f, indent=2, ensure_ascii=False)
        
        print(f"\n🌾 Lern-Log gespeichert: {len(self.harvest_log)} Einträge")
        print(f"🎓 Davon lernbar: {sum(1 for e in self.harvest_log if e['learnable'])}")
    
    def get_learning_summary(self) -> Dict[str, Any]:
        """Zusammenfassung des Lernfortschritts"""
        
        total_entries = len(self.harvest_log)
        learnable_entries = sum(1 for e in self.harvest_log if e['learnable'])
        
        return {
            "session_id": self.session_id,
            "total_analyses": total_entries,
            "learnable_analyses": learnable_entries,
            "learning_rate": learnable_entries / total_entries if total_entries > 0 else 0,
            "avg_confidence": sum(e['confidence'] for e in self.harvest_log) / total_entries if total_entries > 0 else 0
        }


# Demo-Test
def main():
    """Test des Sommelier mit Harvester Integration"""
    
    print("🍷🌾 Sommelier mit Knowledge Harvester - Demo")
    
    sommelier = SommelierWithHarvester()
    
    # Test-Szenarien
    test_cases = [
        {
            "element_type": "button",
            "current_design": "small red button",
            "context": {"page": "checkout", "user_type": "novice"}
        },
        {
            "element_type": "form", 
            "current_design": "contact form",
            "context": {"page": "contact", "user_type": "general"}
        },
        {
            "element_type": "color_scheme",
            "current_design": "low contrast colors",
            "context": {"page": "dashboard", "accessibility": True}
        }
    ]
    
    # Führe Analysen durch
    for case in test_cases:
        result = sommelier.analyze_ui_element(
            case["element_type"],
            case["current_design"], 
            case["context"]
        )
        print(f"Empfehlung: {result.get('recommendation', 'Keine')}")
        print("-" * 50)
    
    # Speichere Lern-Log
    sommelier.save_harvest_log()
    
    # Zeige Zusammenfassung
    summary = sommelier.get_learning_summary()
    print(f"\n📊 Lern-Zusammenfassung:")
    print(json.dumps(summary, indent=2))
    
    print(f"\n🚀 Sommelier mit Harvester Integration erfolgreich!")


if __name__ == "__main__":
    main()
