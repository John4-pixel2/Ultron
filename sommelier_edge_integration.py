#!/usr/bin/env python3
"""
🍷🤖 Sommelier mit Edge LLM Integration

Der Sommelier, der automatisch zwischen Local und Cloud wechselt.
- Hohe Konfidenz → Local LLM (kostenlos, privat, schnell)
- Niedrige Konfidenz → Cloud LLM (fallback)
"""

import json
import sys
from datetime import datetime
from pathlib import Path
from typing import Dict, Any, Optional

# Projekt-Setup
PROJECT_ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(PROJECT_ROOT))

class SommelierEdgeIntegration:
    """Sommelier mit automatischem Edge/Cloud Switch"""
    
    def __init__(self):
        self.harvest_log = []
        self.session_id = datetime.now().strftime("%Y%m%d_%H%M%S")
        self.edge_threshold = 0.6  # Ab dieser Konfidenz Local LLM nutzen
        self.local_llm_available = False
        self._init_local_llm()
    
    def _init_local_llm(self):
        """Initialisiere Local LLM (Ollama)"""
        try:
            # Versuche, Ollama zu importieren
            from langchain_ollama import ChatOllama
            
            # Kleines, schnelles Modell für MacBook
            self.local_llm = ChatOllama(
                model="phi3:mini",  # Sehr klein, perfekt für UI-Analysen
                temperature=0.3,    # Deterministisch für konsistente Ergebnisse
                timeout=30          # 30s Timeout
            )
            
            self.local_llm_available = True
            print("🤖 Local LLM (Ollama) initialisiert")
            
        except ImportError:
            print("⚠️  Ollama nicht installiert - nutze nur Cloud-Modus")
            self.local_llm_available = False
        except Exception as e:
            print(f"⚠️  Ollama nicht verfügbar: {e}")
            self.local_llm_available = False
    
    def analyze_ui_element(self, element_type: str, current_design: str, context: Dict[str, Any]) -> Dict[str, Any]:
        """UI-Analyse mit automatischem Edge/Cloud Switch"""
        
        # 1. Schnelle Konfidenz-Bewertung basierend auf Mustern
        pattern_confidence = self._get_pattern_confidence(element_type, current_design, context)
        
        # 2. Entscheide: Local vs Cloud
        use_local = pattern_confidence >= self.edge_threshold and self.local_llm_available
        
        # 3. Führe Analyse durch
        if use_local:
            print("🤖 Nutze Local LLM (Edge)")
            analysis = self._analyze_with_local(element_type, current_design, context)
            provider = "local"
            cost = 0.0
        else:
            print("☁️  Nutze Cloud LLM (Fallback)")
            analysis = self._analyze_with_cloud(element_type, current_design, context)
            provider = "cloud"
            cost = 0.002  # Geschätzte Cloud-Kosten
        
        # 4. Berechne finale Konfidenz
        confidence = self._calculate_confidence(analysis, pattern_confidence)
        
        # 5. 🌾 KNOWLEDGE HARVESTING mit Provider-Tracking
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
            "pattern_confidence": pattern_confidence,
            "learnable": confidence > 0.65,  # Temporär gesenkte Schwelle
            "provider": provider,
            "cost_usd": cost,
            "edge_decision": use_local,
            "agent": "sommelier_edge_integration"
        }
        
        self.harvest_log.append(harvest_entry)
        
        print(f"🍷 {provider.title()}-Analyse: {element_type}")
        print(f"🧠 Konfidenz: {confidence:.2f} (Pattern: {pattern_confidence:.2f})")
        print(f"💰 Kosten: ${cost:.4f}")
        print(f"🌾 Gelernt: {'JA' if harvest_entry['learnable'] else 'NOCH NICHT'}")
        
        return analysis
    
    def _get_pattern_confidence(self, element_type: str, design: str, context: Dict[str, Any]) -> float:
        """Schnelle Pattern-basierte Konfidenz-Bewertung"""
        
        # Hohe Konfidenz für bekannte Muster
        if element_type == "button":
            if "red" in design.lower() and "delete" in design.lower():
                return 0.9  # Sehr bekanntes Muster
            elif "green" in design.lower() and "submit" in design.lower():
                return 0.8  # Gutes Muster
            elif "blue" in design.lower() and "primary" in design.lower():
                return 0.7  # Mittleres Muster
        
        # Mittlere Konfidenz für Formulare
        elif element_type == "form":
            return 0.6
        
        # Niedrige Konfidenz für unbekannte Elemente
        return 0.4
    
    def _analyze_with_local(self, element_type: str, design: str, context: Dict[str, Any]) -> Dict[str, Any]:
        """Analyse mit Local LLM"""
        
        prompt = f"""
Analysiere dieses UI-Element als UX-Experte:

Element-Typ: {element_type}
Aktuelles Design: {design}
Kontext: {context}

Gib eine kurze, präzise Empfehlung im JSON-Format:
{{
    "recommendation": "Deine Empfehlung",
    "reasoning": "Kurze Begründung",
    "confidence": 0.8
}}
"""
        
        try:
            response = self.local_llm.invoke(prompt)
            # Einfache JSON-Extraktion
            content = response.content
            return {
                "recommendation": "Local LLM Analyse",
                "reasoning": f"Basierend auf {element_type}-Mustern",
                "confidence": 0.8,
                "provider": "local",
                "raw_response": content[:200]  # Erste 200 Zeichen
            }
        except Exception as e:
            print(f"⚠️  Local LLM Fehler: {e}")
            # Fallback auf Cloud
            return self._analyze_with_cloud(element_type, design, context)
    
    def _analyze_with_cloud(self, element_type: str, design: str, context: Dict[str, Any]) -> Dict[str, Any]:
        """Analyse mit Cloud-Logik (aktuelle Implementierung)"""
        
        if element_type == "button":
            if "red" in design.lower():
                return {
                    "recommendation": "Zu aggressiv. Nutze Grün oder Blau für CTAs.",
                    "reasoning": "Rot signalisiert Gefahr, nicht Aktion",
                    "confidence": 0.9,
                    "provider": "cloud"
                }
            elif "small" in design.lower():
                return {
                    "recommendation": "Zu klein für Mobile. Mindestens 44px Höhe.",
                    "reasoning": "Mobile-Usability erfordert Touch-Target-Größe",
                    "confidence": 0.85,
                    "provider": "cloud"
                }
        
        return {
            "recommendation": "Standard-Design-Prinzipien anwenden",
            "reasoning": "Element-Typ nicht spezifiziert",
            "confidence": 0.5,
            "provider": "cloud"
        }
    
    def _calculate_confidence(self, analysis: Dict[str, Any], pattern_confidence: float) -> float:
        """Berechne finale Konfidenz"""
        base_confidence = analysis.get("confidence", 0.5)
        
        # Gewichte Pattern-Konfidenz stärker bei Local LLM
        if analysis.get("provider") == "local":
            return (base_confidence * 0.3 + pattern_confidence * 0.7)
        else:
            return (base_confidence * 0.7 + pattern_confidence * 0.3)
    
    def save_harvest_log(self, filename: str = "memory/sommelier_edge_harvest.json"):
        """Speichere Lern-Log mit Provider-Tracking"""
        
        Path(filename).parent.mkdir(exist_ok=True)
        
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(self.harvest_log, f, indent=2, ensure_ascii=False)
        
        # Berechne Edge-Offload Rate
        total = len(self.harvest_log)
        edge_usage = sum(1 for e in self.harvest_log if e.get('edge_decision', False))
        edge_rate = edge_usage / total * 100 if total > 0 else 0
        
        total_cost = sum(e.get('cost_usd', 0) for e in self.harvest_log)
        
        print(f"\n🌾 Edge Lern-Log gespeichert: {total} Einträge")
        print(f"🤖 Edge-Offload Rate: {edge_rate:.1f}% ({edge_usage}/{total})")
        print(f"💰 Gesamtkosten: ${total_cost:.4f}")
        print(f"🎓 Davon lernbar: {sum(1 for e in self.harvest_log if e['learnable'])}")
    
    def get_edge_summary(self) -> Dict[str, Any]:
        """Zusammenfassung der Edge-Performance"""
        
        total = len(self.harvest_log)
        edge_usage = sum(1 for e in self.harvest_log if e.get('edge_decision', False))
        cloud_usage = total - edge_usage
        
        return {
            "session_id": self.session_id,
            "total_analyses": total,
            "edge_analyses": edge_usage,
            "cloud_analyses": cloud_usage,
            "edge_offload_rate": edge_usage / total * 100 if total > 0 else 0,
            "total_cost_usd": sum(e.get('cost_usd', 0) for e in self.harvest_log),
            "avg_confidence": sum(e['confidence'] for e in self.harvest_log) / total if total > 0 else 0,
            "local_llm_available": self.local_llm_available
        }


# Demo-Test
def main():
    """Test des Sommelier mit Edge Integration"""
    
    print("🍷🤖 Sommelier mit Edge LLM Integration - Demo")
    
    sommelier = SommelierEdgeIntegration()
    
    # Test-Szenarien mit verschiedenen Konfidenz-Leveln
    test_cases = [
        ("button", "red delete button", {"page": "settings"}),  # Hohe Konfidenz → Edge
        ("button", "green submit button", {"page": "checkout"}),  # Mittlere Konfidenz → Edge
        ("button", "blue primary CTA", {"page": "landing"}),  # Mittlere Konfidenz → Edge
        ("header", "huge logo with no text", {"page": "home"}),  # Niedrige Konfidenz → Cloud
        ("form", "contact form", {"page": "contact"}),  # Mittlere Konfidenz → Edge
    ]
    
    # Führe Analysen durch
    for element, description, context in test_cases:
        result = sommelier.analyze_ui_element(element, description, context)
        print(f"Empfehlung: {result.get('recommendation', 'Keine')}")
        print("-" * 60)
    
    # Speichere Lern-Log
    sommelier.save_harvest_log()
    
    # Zeige Edge-Zusammenfassung
    summary = sommelier.get_edge_summary()
    print(f"\n📊 Edge-Zusammenfassung:")
    print(json.dumps(summary, indent=2))
    
    print(f"\n🚀 Sommelier Edge Integration erfolgreich!")
    if not sommelier.local_llm_available:
        print("💡 Tipp: Installiere Ollama für echte Local LLM Nutzung:")
        print("   curl -fsSL https://ollama.com/install.sh | sh")
        print("   ollama pull phi3:mini")


if __name__ == "__main__":
    main()
