#!/usr/bin/env python3
"""
Konsultiere alle 8 Entscheidungsfragen mit Agenten und dokumentiere Ergebnisse
"""

import sys
import asyncio
from pathlib import Path

PROJECT_ROOT = Path(__file__).parent.resolve()
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.ai.consult_workflow import ConsultWorkflow


async def consult_all_questions():
    """Konsultiere alle 8 Entscheidungsfragen"""
    
    print("=" * 80)
    print("🧠 CONSULT ALLE 8 ENTSCHEIDUNGSFRAGEN")
    print("=" * 80)
    
    # Initialisiere Workflow
    print("\n📋 Initialisiere ConsultWorkflow...")
    workflow = ConsultWorkflow()
    print("✅ ConsultWorkflow initialisiert")
    
    # Konsultiere alle Fragen
    all_results = {}
    
    for question_id in range(1, 9):
        print("\n" + "=" * 80)
        print(f"🔄 KONSULTATION FÜR FRAGE {question_id}")
        print("=" * 80)
        
        try:
            result = await workflow.consult_question(question_id=question_id)
            all_results[question_id] = result
            
            # Zeige Ergebnis
            print(workflow.decision_validator.format_decision_result(result))
            
        except Exception as e:
            print(f"\n❌ Fehler bei Frage {question_id}: {e}")
            import traceback
            traceback.print_exc()
    
    # Zeige Summary
    print("\n" + "=" * 80)
    print("📊 GESAMT-SUMMARY")
    print("=" * 80)
    
    summary = workflow.get_consultation_summary()
    print(f"\nTotal Konsultationen: {summary['total_consultations']}")
    print(f"Fragen konsultiert: {', '.join(map(str, summary['questions_consulted']))}")
    print(f"Letzte Konsultation: {summary['last_consultation']}")
    
    # Trust Score Summary
    print("\n" + "=" * 80)
    print("🎯 TRUST SCORE SUMMARY")
    print("=" * 80)
    
    for question_id, result in all_results.items():
        trust_score = result['trust_report']['trust_score']
        print(f"Frage {question_id}: {trust_score:.2f}/1.0")
    
    avg_trust = sum(r['trust_report']['trust_score'] for r in all_results.values()) / len(all_results)
    print(f"\nDurchschnittlicher Trust Score: {avg_trust:.2f}/1.0")
    
    print("\n" + "=" * 80)
    print("🎉 ALLE KONSULTATIONEN ABGESCHLOSSEN")
    print("=" * 80)
    
    return all_results


if __name__ == "__main__":
    try:
        results = asyncio.run(consult_all_questions())
        sys.exit(0)
    except KeyboardInterrupt:
        print("\n👋 Konsultation abgebrochen")
        sys.exit(1)
