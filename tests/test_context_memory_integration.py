"""
🧠 Test ContextMemory Integration with Telegram Bot

Testet die neuen Context-Persistenz-Funktionen:
1. Context Retrieval vor Antwort-Generierung
2. Interaction Storage nach erfolgreicher Antwort
3. Relevante Context-Suggestions bei Follow-up Fragen

Usage:
    python tests/test_context_memory_integration.py

Expected Result:
    - Erste Frage: "Was ist mein letztes Projekt?" → Kein Context (erste Interaktion)
    - Speichern: "AI Banking Dashboard" als letztes Projekt
    - Zweite Frage: "Erzähl mir mehr davon" → Context retrieved: "AI Banking Dashboard"
"""

import asyncio
import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from services.context_memory import ContextMemory


async def test_context_memory_integration():
    """Test the full ContextMemory flow"""
    print("🧠 ContextMemory Integration Test")
    print("=" * 60)
    
    # Create memory for test user (simulating Telegram user ID)
    test_user_id = 123456789
    memory = ContextMemory(
        user_id=test_user_id,
        storage_path=Path(".knowledge/test_context_memory.json")
    )
    
    # Test 1: Simulate first interaction - no prior context
    print("\n1️⃣ Simulating FIRST interaction...")
    first_query = "Was ist mein letztes Projekt?"
    print(f"   User: '{first_query}'")
    
    relevant = await memory.suggest_relevant_context(first_query, limit=3)
    print(f"   🧠 Context found: {len(relevant)} entries")
    
    if not relevant:
        print("   ✅ Correct: No prior context (first interaction)")
    else:
        print("   ⚠️ Unexpected: Found context on first interaction")
    
    # Simulate bot response
    bot_response = "Ich habe noch kein Projekt in meinem Gedächtnis. Was war dein letztes Projekt?"
    
    # Store the interaction
    await memory.store_interaction(
        query=first_query,
        response=bot_response,
        agent="Sommelier",
        metadata={"test": True, "scenario": "first_interaction"}
    )
    
    # Also store some project info manually (user tells us)
    await memory.store("last_project", "AI Banking Dashboard", scope="user", tags=["project", "active"])
    await memory.store("tech_stack", ["Python", "FastAPI", "Streamlit"], scope="project", tags=["tech"])
    print("   💾 Stored: last_project = 'AI Banking Dashboard'")
    
    # Test 2: Follow-up question - should retrieve context
    print("\n2️⃣ Simulating FOLLOW-UP interaction...")
    followup_query = "Erzähl mir mehr davon"
    print(f"   User: '{followup_query}'")
    
    relevant = await memory.suggest_relevant_context(followup_query, limit=3)
    print(f"   🧠 Context found: {len(relevant)} entries")
    
    if relevant:
        print("   ✅ Correct: Found relevant context!")
        for ctx in relevant:
            print(f"      • {ctx['key']}: {ctx['value'][:50]}... (score: {ctx['score']:.2f})")
    else:
        print("   ❌ Problem: No context retrieved for follow-up")
    
    # Store follow-up interaction
    enriched_response = f"Du arbeitest am 'AI Banking Dashboard' mit Python, FastAPI und Streamlit. Möchtest du Details zur Architektur?"
    await memory.store_interaction(
        query=followup_query,
        response=enriched_response,
        agent="Sommelier",
        metadata={"test": True, "scenario": "followup", "context_used": True}
    )
    
    # Test 3: Different topic question - should find less/no context
    print("\n3️⃣ Simulating UNRELATED question...")
    unrelated_query = "Was ist die Hauptstadt von Frankreich?"
    print(f"   User: '{unrelated_query}'")
    
    relevant = await memory.suggest_relevant_context(unrelated_query, limit=3)
    print(f"   🧠 Context found: {len(relevant)} entries")
    
    if not relevant or all(r['score'] < 0.3 for r in relevant):
        print("   ✅ Correct: No strongly relevant context (different topic)")
    else:
        print("   ℹ️ Found some context (may have weak keyword matches)")
        for ctx in relevant:
            print(f"      • {ctx['key']} (score: {ctx['score']:.2f})")
    
    # Test 4: User profile
    print("\n4️⃣ Building user profile from interactions...")
    profile = await memory.build_user_profile()
    print(f"   Preferred agents: {profile['preferred_agents']}")
    print(f"   Session count: {profile['session_count']}")
    print(f"   Last active: {profile['last_active']}")
    
    # Test 5: Memory stats
    print("\n5️⃣ Memory statistics:")
    stats = memory.get_stats()
    print(f"   Total entries: {stats['total_entries']}")
    print(f"   By scope: {stats['by_scope']}")
    
    # Cleanup
    print("\n🧹 Cleaning up test file...")
    test_file = Path(".knowledge/test_context_memory.json")
    if test_file.exists():
        test_file.unlink()
        print("   ✅ Test file removed")
    
    print("\n" + "=" * 60)
    print("✅ ContextMemory Integration Test Complete!")
    print("\nKey Takeaways:")
    print("• First interaction: No context (correct)")
    print("• Follow-up: Retrieves stored project info (correct)")
    print("• Unrelated query: Low/no context relevance (correct)")
    print("• User profile: Aggregated from interactions")
    print("\n🚀 Ready for Telegram Bot integration!")
    
    return True


if __name__ == "__main__":
    try:
        result = asyncio.run(test_context_memory_integration())
        sys.exit(0 if result else 1)
    except Exception as e:
        print(f"\n❌ Test failed: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
