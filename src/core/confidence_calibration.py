#!/usr/bin/env python3
"""
🎯 Confidence Calibration Module
Verbessert Confidence-Scores durch historische Daten und Lern-Loops
"""

import json
import logging
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass, asdict
import statistics

logger = logging.getLogger(__name__)

@dataclass
class ConfidenceRecord:
    """Einzelner Confidence-Datensatz"""
    timestamp: str
    request_pattern: str
    predicted_confidence: float
    actual_success: float
    deviation: float
    execution_engine: str
    complexity: str
    outcome: str  # success, partial, failed

class ConfidenceCalibrator:
    """
    Confidence-Calibration durch historische Daten und kontinuierliches Lernen
    """
    
    def __init__(self, knowledge_base_path: str = "data/confidence_calibration.json"):
        self.knowledge_base_path = Path(knowledge_base_path)
        self.calibration_data: List[ConfidenceRecord] = []
        self.calibration_factors: Dict[str, float] = {}
        
        # Calibration-Faktoren für verschiedene Muster
        self.default_factors = {
            "local_simple": 0.9,      # Lokale einfache Tasks
            "local_complex": 0.7,     # Lokale komplexe Tasks  
            "verdant_simple": 0.8,     # Verdent einfache Tasks
            "verdant_complex": 0.6,    # Verdent komplexe Tasks
            "hybrid_simple": 0.85,    # Hybrid einfache Tasks
            "hybrid_complex": 0.65     # Hybrid komplexe Tasks
        }
        
        self._load_calibration_data()
        self._calculate_calibration_factors()
    
    def _load_calibration_data(self):
        """Lädt historische Calibration-Daten"""
        try:
            if self.knowledge_base_path.exists():
                with open(self.knowledge_base_path, 'r') as f:
                    data = json.load(f)
                    
                records = data.get('calibration_records', [])
                self.calibration_data = [
                    ConfidenceRecord(**record) 
                    for record in records
                ]
                
                logger.info(f"✅ {len(self.calibration_data)} Calibration-Records geladen")
            else:
                logger.info("📝 Keine Calibration-Daten gefunden - starte mit Defaults")
                
        except Exception as e:
            logger.error(f"❌ Calibration-Laden fehlgeschlagen: {e}")
            self.calibration_data = []
    
    def _calculate_calibration_factors(self):
        """Berechnet Calibration-Faktoren aus historischen Daten"""
        
        if not self.calibration_data:
            self.calibration_factors = self.default_factors.copy()
            return
        
        # Gruppiere nach Pattern
        pattern_groups = {}
        for record in self.calibration_data:
            pattern = self._get_pattern_key(record)
            if pattern not in pattern_groups:
                pattern_groups[pattern] = []
            pattern_groups[pattern].append(record)
        
        # Berechne Faktoren pro Pattern
        for pattern, records in pattern_groups.items():
            if len(records) >= 3:  # Mindestens 3 Datenpunkte
                # Durchschnittliche Abweichung berechnen
                deviations = [abs(r.deviation) for r in records]
                avg_deviation = statistics.mean(deviations)
                
                # Calibration-Faktor: Weniger Vertrauen bei hoher Abweichung
                calibration_factor = max(0.3, 1.0 - avg_deviation)
                self.calibration_factors[pattern] = calibration_factor
            else:
                # Fallback zu Default
                self.calibration_factors[pattern] = self.default_factors.get(pattern, 0.7)
        
        logger.info(f"📊 Calibration-Faktoren berechnet für {len(self.calibration_factors)} Patterns")
    
    def _get_pattern_key(self, record: ConfidenceRecord) -> str:
        """Extrahiert Pattern-Key aus Record"""
        
        # Pattern basierend auf Engine + Complexity
        base_pattern = f"{record.execution_engine}_{record.complexity}"
        
        # Spezielle Patterns für Request-Typen
        if "security" in record.request_pattern.lower():
            return f"{base_pattern}_security"
        elif "api" in record.request_pattern.lower():
            return f"{base_pattern}_api"
        elif "test" in record.request_pattern.lower():
            return f"{base_pattern}_test"
        
        return base_pattern
    
    def calibrate_confidence(self, raw_confidence: float, request_pattern: str,
                           execution_engine: str, complexity: str) -> float:
        """
        Kalibriert rohe Confidence basierend auf historischen Daten
        """
        
        # Pattern-Key finden
        pattern_key = self._get_pattern_key_from_request(
            request_pattern, execution_engine, complexity
        )
        
        # Calibration-Faktor holen
        calibration_factor = self.calibration_factors.get(
            pattern_key, 
            self.default_factors.get(f"{execution_engine}_{complexity}", 0.7)
        )
        
        # Confidence kalibrieren
        calibrated_confidence = min(1.0, max(0.0, raw_confidence * calibration_factor))
        
        # Zusätzliche Adjustments:
        
        # 1. Neuere Daten gewichten mehr
        recent_records = [
            r for r in self.calibration_data 
            if pattern_key in self._get_pattern_key(r)
            and datetime.fromisoformat(r.timestamp) > datetime.now() - timedelta(days=7)
        ]
        
        if recent_records:
            recent_avg_success = statistics.mean([r.actual_success for r in recent_records])
            calibrated_confidence = (calibrated_confidence + recent_avg_success) / 2
        
        # 2. Conservative Adjustment für komplexe Tasks
        if complexity == "high":
            calibrated_confidence *= 0.9
        
        # 3. Boost für erfolgreiche Patterns
        successful_patterns = [
            r for r in self.calibration_data 
            if r.actual_success > 0.8 
            and pattern_key in self._get_pattern_key(r)
        ]
        
        if len(successful_patterns) > len(recent_records) / 2:
            calibrated_confidence = min(1.0, calibrated_confidence * 1.1)
        
        return round(calibrated_confidence, 3)
    
    def _get_pattern_key_from_request(self, request_pattern: str, 
                                    execution_engine: str, complexity: str) -> str:
        """Erzeugt Pattern-Key aus Request-Metadaten"""
        
        base_pattern = f"{execution_engine}_{complexity}"
        
        request_lower = request_pattern.lower()
        
        if "security" in request_lower:
            return f"{base_pattern}_security"
        elif "api" in request_lower:
            return f"{base_pattern}_api"
        elif "test" in request_lower:
            return f"{base_pattern}_test"
        elif "database" in request_lower:
            return f"{base_pattern}_database"
        elif "frontend" in request_lower:
            return f"{base_pattern}_frontend"
        
        return base_pattern
    
    def record_outcome(self, request_pattern: str, predicted_confidence: float,
                      actual_success: float, execution_engine: str, 
                      complexity: str, outcome: str):
        """
        Zeichnet ein Outcome auf für zukünftige Calibration
        """
        
        record = ConfidenceRecord(
            timestamp=datetime.now().isoformat(),
            request_pattern=request_pattern,
            predicted_confidence=predicted_confidence,
            actual_success=actual_success,
            deviation=actual_success - predicted_confidence,
            execution_engine=execution_engine,
            complexity=complexity,
            outcome=outcome
        )
        
        self.calibration_data.append(record)
        
        # Nur letzte 1000 Records behalten
        if len(self.calibration_data) > 1000:
            self.calibration_data = self.calibration_data[-1000:]
        
        # Calibration-Faktoren neu berechnen
        self._calculate_calibration_factors()
        
        # Speichern
        self._save_calibration_data()
        
        logger.info(f"📈 Outcome recorded: {outcome} (Deviation: {record.deviation:+.3f})")
    
    def _save_calibration_data(self):
        """Speichert Calibration-Daten"""
        try:
            self.knowledge_base_path.parent.mkdir(parents=True, exist_ok=True)
            
            data = {
                "calibration_records": [asdict(record) for record in self.calibration_data],
                "calibration_factors": self.calibration_factors,
                "last_updated": datetime.now().isoformat()
            }
            
            with open(self.knowledge_base_path, 'w') as f:
                json.dump(data, f, indent=2)
                
        except Exception as e:
            logger.error(f"❌ Calibration-Speichern fehlgeschlagen: {e}")
    
    def get_calibration_stats(self) -> Dict[str, any]:
        """Gibt Calibration-Statistiken zurück"""
        
        if not self.calibration_data:
            return {
                "total_records": 0,
                "avg_deviation": 0.0,
                "calibrated_patterns": len(self.calibration_factors),
                "recommendation": "Mehr Daten sammeln für bessere Calibration"
            }
        
        # Statistiken berechnen
        deviations = [abs(r.deviation) for r in self.calibration_data]
        avg_deviation = statistics.mean(deviations)
        
        # Success-Rate nach Pattern
        success_rates = {}
        for pattern in set([self._get_pattern_key(r) for r in self.calibration_data]):
            pattern_records = [
                r for r in self.calibration_data 
                if self._get_pattern_key(r) == pattern
            ]
            if pattern_records:
                success_rates[pattern] = statistics.mean([r.actual_success for r in pattern_records])
        
        # Empfehlungen
        if avg_deviation > 0.3:
            recommendation = "Hohe Abweichung - mehr Training-Daten benötigt"
        elif avg_deviation > 0.2:
            recommendation = "Moderate Abweichung - Calibration verbessert sich mit mehr Daten"
        else:
            recommendation = "Gute Calibration - System ist gut kalibriert"
        
        return {
            "total_records": len(self.calibration_data),
            "avg_deviation": round(avg_deviation, 3),
            "calibrated_patterns": len(self.calibration_factors),
            "success_rates": {k: round(v, 3) for k, v in success_rates.items()},
            "recommendation": recommendation,
            "last_updated": max([r.timestamp for r in self.calibration_data])
        }
    
    def simulate_improvement(self, sample_size: int = 100) -> Dict[str, float]:
        """
        Simuliert Verbesserung durch mehr Daten
        """
        
        if len(self.calibration_data) < 10:
            return {"improvement_potential": 0.0, "reason": "Zu wenig Daten für Simulation"}
        
        # Aktuelle Performance
        current_deviation = statistics.mean([abs(r.deviation) for r in self.calibration_data])
        
        # Simulation: Nehme zufällige Samples und berechne Verbesserung
        improvements = []
        
        for _ in range(min(sample_size, len(self.calibration_data))):
            # Zufällige Auswahl von 50% der Daten
            sample_records = self.calibration_data[:len(self.calibration_data)//2]
            if sample_records:
                sample_deviation = statistics.mean([abs(r.deviation) for r in sample_records])
                improvement = (current_deviation - sample_deviation) / current_deviation
                improvements.append(improvement)
        
        if improvements:
            avg_improvement = statistics.mean(improvements)
            return {
                "improvement_potential": round(avg_improvement, 3),
                "current_deviation": round(current_deviation, 3),
                "projected_deviation": round(current_deviation * (1 - avg_improvement), 3),
                "reason": f"Basierend auf {len(improvements)} Samples"
            }
        
        return {"improvement_potential": 0.0, "reason": "Simulation nicht möglich"}

# Globale Instanz
confidence_calibrator: Optional[ConfidenceCalibrator] = None

def get_confidence_calibrator() -> ConfidenceCalibrator:
    """Gibt globale Confidence Calibrator Instanz zurück"""
    global confidence_calibrator
    if confidence_calibrator is None:
        confidence_calibrator = ConfidenceCalibrator()
    return confidence_calibrator

def calibrate_confidence(raw_confidence: float, request_pattern: str,
                        execution_engine: str, complexity: str) -> float:
    """Convenience Funktion für Confidence-Calibration"""
    calibrator = get_confidence_calibrator()
    return calibrator.calibrate_confidence(
        raw_confidence, request_pattern, execution_engine, complexity
    )

def record_task_outcome(request_pattern: str, predicted_confidence: float,
                       actual_success: float, execution_engine: str,
                       complexity: str, outcome: str):
    """Convenience Funktion für Outcome-Recording"""
    calibrator = get_confidence_calibrator()
    calibrator.record_outcome(
        request_pattern, predicted_confidence, actual_success,
        execution_engine, complexity, outcome
    )

if __name__ == "__main__":
    # Demo der Confidence-Calibration
    calibrator = ConfidenceCalibrator()
    
    # Test mit verschiedenen Szenarien
    test_cases = [
        ("Erstelle User API", 0.8, "verdant", "medium"),
        ("Security Analyse", 0.6, "local", "high"),
        ("Einfache Datenbankabfrage", 0.9, "local", "low"),
        ("Komplexe Banking App", 0.4, "verdant", "high")
    ]
    
    print("🎯 Confidence Calibration Demo:")
    for request, raw_conf, engine, complexity in test_cases:
        calibrated = calibrator.calibrate_confidence(raw_conf, request, engine, complexity)
        print(f"📊 {request[:30]:30} | {raw_conf:.2f} → {calibrated:.2f} ({engine}/{complexity})")
    
    # Stats
    stats = calibrator.get_calibration_stats()
    print(f"\n📈 Calibration Stats: {stats}")
