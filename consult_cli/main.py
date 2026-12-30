#!/usr/bin/env python3




"""
Consult CLI - Main Entry Point

Strategischer Entry Point für User-Interaktionen mit:
- Natural Language Processing
- Request Classification (strategisch vs. operativ)
- Routing zu entsprechenden Komponenten
"""

import sys
import asyncio
from pathlib import Path
from typing import Dict, Any, Optional

PROJECT_ROOT = Path(__file__).parent.parent.resolve()
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from consult_cli.request_classifier import RequestClassifier
from consult_cli.memory_integration import MemoryIntegration
from consult_cli.rule_engine import RuleEngine
from consult_cli.action_pipeline import ActionPipeline


class ConsultCLI:
    """
    Haupt-Entry Point für Consult CLI
    """
    
    def __init__(self):
        self.request_classifier = RequestClassifier()
        self.memory_integration = MemoryIntegration()
        self.rule_engine = RuleEngine()
        self.action_pipeline = ActionPipeline()
        
        print("🔄 Consult CLI initialisiert")
        print("📋 Request Classifier aktiv")
        print("🧠 Memory Integration aktiv")
        print("🛡️ Rule Engine aktiv")
        print("⚡ Action Pipeline aktiv")
    
    async def process_request(self, user_request: str) -> Dict[str, Any]:
        """
        Verarbeite User Request durch kompletten Pipeline
        
        Args:
            user_request: Natural Language Request vom User
            
        Returns:
            Dict mit Ergebnis und Metadaten
        """
        print(f"\n{'='*80}")
        print(f"🎯 USER REQUEST: {user_request}")
        print(f"{'='*80}")
        
        # Step 1: Request Classification
        print("\n📋 STEP 1: Request Classification")
        classification = self.request_classifier.classify(user_request)
        print(f"   - Type: {classification['type']}")
        print(f"   - Complexity: {classification['complexity']}")
        print(f"   - Priority: {classification['priority']}")
        
        # Step 2: Memory Integration
        print("\n🧠 STEP 2: Memory Integration")
        context = await self.memory_integration.retrieve_context(user_request, classification)
        print(f"   - Knowledge Found: {context['knowledge_found']}")
        print(f"   - Expert Consulted: {context['expert_consulted']}")
        
        # Step 3: Rule Enforcement Check
        print("\n🛡️ STEP 3: Rule Enforcement Check")
        rule_check = self.rule_engine.validate_request(user_request, classification, context)
        print(f"   - Rules Compliant: {rule_check['compliant']}")
        print(f"   - Risk Level: {rule_check['risk_level']}")
        
        if not rule_check['compliant']:
            print(f"   ❌ Request violates rules: {rule_check['violations']}")
            return {
                "success": False,
                "error": "Rule violation",
                "violations": rule_check['violations'],
                "classification": classification,
                "context": context
            }
        
        # Step 4: Action Planning & Execution
        print("\n⚡ STEP 4: Action Planning & Execution")
        action_result = await self.action_pipeline.execute(
            user_request, classification, context, rule_check
        )
        
        # Final Result
        result = {
            "success": action_result['success'],
            "classification": classification,
            "context": context,
            "rule_check": rule_check,
            "action_result": action_result,
            "trust_score": self._calculate_trust_score(classification, context, rule_check, action_result)
        }
        
        print(f"\n{'='*80}")
        print(f"✅ REQUEST VERARBEITET")
        print(f"{'='*80}")
        print(f"Success: {result['success']}")
        print(f"Trust Score: {result['trust_score']:.2f}/1.0")
        
        return result
    
    def _calculate_trust_score(
        self, 
        classification: Dict[str, Any],
        context: Dict[str, Any],
        rule_check: Dict[str, Any],
        action_result: Dict[str, Any]
    ) -> float:
        """Berechne Trust Score für das Ergebnis"""
        score = 0.0
        
        # Classification Confidence
        score += classification.get('confidence', 0.0) * 0.2
        
        # Context Quality
        if context.get('knowledge_found'):
            score += 0.2
        if context.get('expert_consulted'):
            score += 0.1
        
        # Rule Compliance
        if rule_check.get('compliant'):
            score += 0.3
        
        # Action Success
        if action_result.get('success'):
            score += 0.2
        
        return min(score, 1.0)


async def interactive_mode():
    """Interaktiver CLI Mode"""
    cli = ConsultCLI()
    
    print("\n" + "="*80)
    print("🍷 CONSULT CLI - INTERACTIVE MODE")
    print("="*80)
    print("Tippe 'exit' zum Beenden")
    print("-" * 80)
    
    while True:
        try:
            user_input = input("\n🎯 Dein Request: ").strip()
            
            if user_input.lower() in ['exit', 'quit', 'q']:
                print("👋 Consult CLI beendet")
                break
            
            if not user_input:
                continue
            
            result = await cli.process_request(user_input)
            
        except KeyboardInterrupt:
            print("\n👋 Consult CLI abgebrochen")
            break
        except Exception as e:
            print(f"❌ Fehler: {e}")
            import traceback
            traceback.print_exc()


async def single_request_mode(request: str):
    """Single Request Mode"""
    cli = ConsultCLI()
    result = await cli.process_request(request)
    return result


if __name__ == "__main__":
    if len(sys.argv) > 1:
        # Single Request Mode
        request = " ".join(sys.argv[1:])
        asyncio.run(single_request_mode(request))
    else:
        # Interactive Mode
        asyncio.run(interactive_mode())
