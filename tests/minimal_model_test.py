"""
Minimal Model Testing Framework
Fokussiertes Testing für kritische Modelle und Tasks (Master Sommelier Decision)
"""

import sys
from pathlib import Path
from typing import Dict, List, Any, Optional
from datetime import datetime
import time
import json

# Add project root to path
PROJECT_ROOT = Path(__file__).parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import logging

logger = logging.getLogger(__name__)


class MinimalModelTest:
    """
    Minimal Model Testing Framework
    
    Fokus: Nur kritische Modelle und Tasks für Systemgesundheits-Verbesserung
    """
    
    def __init__(self):
        # Kritische Modelle (reduzierter Scope)
        self.models = {
            "llama-3.3-70b-versatile": {
                "type": "balanced",
                "provider": "groq",
                "description": "Balanced quality and speed"
            },
            "qwen3-coder": {
                "type": "code_specialist",
                "provider": "freellmapi",
                "description": "Code-specialized model"
            }
        }
        
        # Kritische Tasks (reduzierter Scope)
        self.tasks = {
            "simple_refactoring": {
                "type": "code_generation",
                "complexity": "low",
                "description": "Simple code refactoring with bugs"
            },
            "conflict_analysis": {
                "type": "strategic_planning",
                "complexity": "medium",
                "description": "Analyze conflicts between roadmaps"
            }
        }
        
        # Cost Tracking
        self.cost_tracker = None
        self._initialize_cost_tracking()
        
        # Test Results
        self.results = []
    
    def _initialize_cost_tracking(self):
        """Initialisiert Cost Tracking Service"""
        try:
            from src.ai.cost_tracking_initializer import get_current_usage_status
            self.cost_tracker = get_current_usage_status
            logger.info("✅ Cost Tracking verbunden")
        except Exception as e:
            logger.warning(f"⚠️ Cost Tracking nicht verfügbar: {e}")
    
    def run_baseline_tests(self):
        """
        Führt Baseline-Tests durch
        
        Strategy: Sequential Testing für klare Vergleichbarkeit
        """
        logger.info("🧪 Starte Baseline-Tests...")
        
        for model_name, model_info in self.models.items():
            logger.info(f"\n📝 Teste Modell: {model_name}")
            
            for task_name, task_info in self.tasks.items():
                logger.info(f"   Task: {task_name}")
                
                result = self._test_model(model_name, task_name)
                self.results.append(result)
                
                # Ergebnis loggen
                if result["success"]:
                    logger.info(f"   ✅ Success - Quality: {result['quality']:.2f}, Tokens: {result['tokens']}")
                else:
                    logger.warning(f"   ❌ Failed - Error: {result.get('error', 'Unknown')}")
        
        # Zusammenfassung
        self._print_summary()
        
        return self.results
    
    def _test_model(self, model: str, task: str) -> Dict[str, Any]:
        """
        Testet einzelnes Modell gegen Task
        
        Args:
            model: Modell-Name
            task: Task-Name
            
        Returns:
            Test-Ergebnis
        """
        start_time = time.time()
        
        try:
            # Simulierter Model-Aufruf (in Produktion: echter LLM Call)
            response = self._simulate_model_call(model, task)
            
            # Qualität evaluieren
            quality = self._evaluate_quality(response, task)
            
            # Token count (simuliert)
            tokens = self._estimate_tokens(model, task)
            
            # Cost (simuliert)
            cost = self._estimate_cost(model, tokens)
            
            # Latency
            latency = time.time() - start_time
            
            return {
                "model": model,
                "task": task,
                "success": True,
                "quality": quality,
                "tokens": tokens,
                "cost": cost,
                "latency": latency,
                "timestamp": datetime.now().isoformat()
            }
            
        except Exception as e:
            return {
                "model": model,
                "task": task,
                "success": False,
                "error": str(e),
                "timestamp": datetime.now().isoformat()
            }
    
    def _simulate_model_call(self, model: str, task: str) -> str:
        """
        Echter Model-Aufruf via UnifiedLLMClient
        
        Args:
            model: Modell-Name
            task: Task-Name
            
        Returns:
            Modell-Antwort
        """
        try:
            from src.ai.unified_llm_client import UnifiedLLMClient
            
            # Task-spezifische Prompts
            task_prompts = {
                "simple_refactoring": {
                    "system": "You are a code refactoring expert. Fix bugs and improve code style.",
                    "user": "Refactor this Python code:\n\ndef calculate_sum(numbers):\n    result = 0\n    for i in range(len(numbers)):\n        result = result + numbers[i]\n    return result\n\n# Bugs: inefficient loop, can use sum()"
                },
                "conflict_analysis": {
                    "system": "You are a strategic analyst. Identify conflicts between different plans.",
                    "user": "Analyze these two roadmaps for conflicts:\n\nRoadmap A: 'Consolidate all dashboards into single unified dashboard by Q3'\nRoadmap B: 'Create specialized dashboards for each department by Q2'\n\nReturn your findings as a JSON object with a single key 'conflicts', which is a list of strings describing each conflict."
                }
            }
            
            # Prompt für Task holen
            prompt_config = task_prompts.get(task)
            if not prompt_config:
                return f"Task {task} not configured"
            
            # Client initialisieren mit spezifischem Modell
            client = UnifiedLLMClient(model=model, simulation_mode=False)
            
            # API-Call machen
            response = client.get_text_response(
                system_prompt=prompt_config["system"],
                user_prompt=prompt_config["user"]
            )
            
            if response.get('success'):
                return response.get('content', '')
            else:
                raise Exception(f"LLM call failed: {response.get('error', 'Unknown error')}")
            
        except Exception as e:
            logger.error(f"Model call failed: {e}")
            raise
    
    def _evaluate_quality(self, response: str, task: str) -> float:
        """
        Evaluiert Qualität der Antwort
        
        Args:
            response: Modell-Antwort
            task: Task-Typ
            
        Returns:
            Quality Score (0.0-1.0)
        """
        # Simulierte Qualitätsevaluation
        # In Produktion: Echte Evaluation durch menschliche Reviewer oder automatische Tests
        
        if task == "simple_refactoring":
            # Qualität basierend auf Antwort-Länge und Keywords
            quality = min(1.0, len(response) / 100.0)
        
        elif task == "conflict_analysis":
            # Qualität basierend auf Konflikt-Erkennung
            quality = 0.8 if "conflict" in response.lower() else 0.5
        
        else:
            quality = 0.7  # Default
        
        return quality
    
    def _estimate_tokens(self, model: str, task: str) -> int:
        """
        Schätzt Token-Verbrauch
        
        Args:
            model: Modell-Name
            task: Task-Typ
            
        Returns:
        Geschätzte Token-Anzahl
        """
        # Simulierte Token-Schätzung
        if task == "simple_refactoring":
            return 500 if model == "qwen3-coder" else 600
        
        elif task == "conflict_analysis":
            return 800 if model == "llama-3.3-70b-versatile" else 1000
        
        return 700  # Default
    
    def _estimate_cost(self, model: str, tokens: int) -> float:
        """
        Schätzt Kosten
        
        Args:
            model: Modell-Name
            tokens: Token-Anzahl
            
        Returns:
        Geschätzte Kosten in USD
        """
        # Simulierte Kosten (Free Tier = 0)
        # In Produktion: Echte Kosten basierend auf Provider Pricing
        
        if "freellmapi" in self.models[model]["provider"]:
            return 0.0  # Free tier
        elif "groq" in self.models[model]["provider"]:
            return 0.0  # Free tier
        else:
            return (tokens / 1000) * 0.001  # $0.001 per 1k tokens
    
    def _print_summary(self):
        """Druckt Test-Zusammenfassung"""
        logger.info("\n📊 Test-Zusammenfassung")
        logger.info("=" * 60)
        
        # Erfolgsrate
        successful = [r for r in self.results if r["success"]]
        success_rate = len(successful) / len(self.results) if self.results else 0
        
        logger.info(f"Erfolgsrate: {success_rate:.1%}")
        logger.info(f"Tests durchgeführt: {len(self.results)}")
        
        # Durchschnittliche Qualität
        if successful:
            avg_quality = sum(r["quality"] for r in successful) / len(successful)
            logger.info(f"Durchschnittliche Qualität: {avg_quality:.2f}")
        
        # Durchschnittliche Tokens
        if successful:
            avg_tokens = sum(r["tokens"] for r in successful) / len(successful)
            logger.info(f"Durchschnittliche Tokens: {avg_tokens:.0f}")
        
        # Durchschnittliche Latenz
        if successful:
            avg_latency = sum(r["latency"] for r in successful) / len(successful)
            logger.info(f"Durchschnittliche Latenz: {avg_latency:.3f}s")
        
        # Modell-Vergleich
        logger.info("\nModell-Vergleich:")
        for model in self.models.keys():
            model_results = [r for r in self.results if r["model"] == model and r["success"]]
            if model_results:
                avg_quality = sum(r["quality"] for r in model_results) / len(model_results)
                avg_tokens = sum(r["tokens"] for r in model_results) / len(model_results)
                logger.info(f"  {model}:")
                logger.info(f"    Qualität: {avg_quality:.2f}")
                logger.info(f"    Tokens: {avg_tokens:.0f}")
        
        # Empfehlungen
        logger.info("\nEmpfehlungen:")
        if success_rate >= 0.8:
            logger.info("  ✅ Modelle performen gut - kann erweitert werden")
        elif success_rate >= 0.5:
            logger.info("  ⚠️ Gemischte Performance - Optimierung erforderlich")
        else:
            logger.info("  ❌ Schlechte Performance - Systemüberprüfung erforderlich")
    
    def save_results(self, output_file: Optional[Path] = None):
        """
        Speichert Test-Ergebnisse
        
        Args:
            output_file: Ausgabe-Datei (optional)
        """
        if output_file is None:
            output_file = Path(__file__).parent.parent / "data" / "cost_tracking" / "minimal_model_test_results.json"
        
        output_file.parent.mkdir(parents=True, exist_ok=True)
        
        with open(output_file, "w") as f:
            json.dump({
                "timestamp": datetime.now().isoformat(),
                "results": self.results,
                "summary": {
                    "total_tests": len(self.results),
                    "successful": len([r for r in self.results if r["success"]]),
                    "success_rate": len([r for r in self.results if r["success"]]) / len(self.results) if self.results else 0
                }
            }, f, indent=2)
        
        logger.info(f"📄 Ergebnisse gespeichert: {output_file}")


# ═══════════════════════════════════════════════════════════
# Main
# ═══════════════════════════════════════════════════════════

if __name__ == "__main__":
    # Logging konfigurieren
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s'
    )
    
    print("🧪 Minimal Model Testing Framework")
    print("=" * 60)
    print("Fokus: Kritische Modelle und Tasks")
    print("Strategy: Sequential Baseline Testing")
    print("=" * 60)
    
    # Tester initialisieren
    tester = MinimalModelTest()
    
    # Tests ausführen
    results = tester.run_baseline_tests()
    
    # Ergebnisse speichern
    tester.save_results()
    
    print("\n✅ Baseline-Tests abgeschlossen")
