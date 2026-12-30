#!/usr/bin/env python3
"""
🚀 PARALLEL WORKING DEMO - User + Agents

DEMONSTRATES THE VISION:
┌─────────────────────────────────────────┐
│  🧠 CONTROLLING MANAGER (Background)   │
│  • Überwacht alle Agents & Prozesse    │
│  • Loggt strukturiert (JSONL)          │
│  • Triggert Auto-Fix/Re-Test bei Need │
│  • Sendet nur "Actionable Alerts"      │
└─────────────────────────────────────────┘
         ▲              ▲
         │              │
┌────────┴─┐    ┌──────┴────────┐
│ 👨‍💻 DU    │    │ 🤖 AGENTS     │
│ • Codest  │    │ • Testen      │
│ • Testest │    │ • Lernen      │
│ • Ideest  │    │ • Reports     │
└───────────┘    └───────────────┘

Usage:
    python controlling_manager_demo.py
    
Then edit any Python file and watch the magic happen!
"""

import asyncio
import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.core.controlling_manager import ControllingManager, start_controlling_manager
from src.core.strategic_learning_engine import StrategicLearningEngine


async def demo_user_working():
    """
    Simulates user working while agents run in background
    """
    print("""
╔═══════════════════════════════════════════════════════════╗
║     🚀 PARALLEL WORKING SYSTEM - DEMO                     ║
║                                                           ║
║  You code → Agents test/fix/learn → Manager coordinates   ║
╚═══════════════════════════════════════════════════════════╝
""")

    # Start the Controlling Manager (background supervisor)
    print("🎯 Starting Controlling Manager...")
    manager = await start_controlling_manager(".")

    print("✅ Manager running in background!")
    print("   📁 Watching files for changes...")
    print("   🤖 Agents ready to process tasks...")
    print("   🧠 Learning engine active...")
    print()

    # Simulate user activity
    print("👨‍💻 Simulating user activity...")
    print()

    # Create a test file with intentional issues
    test_file = Path("demo_test_file.py")

    print(f"📝 Creating test file: {test_file}")
    test_content = '''
def badly_formatted_function(x,y,z):
    """This function has style issues"""
    result = x + y + z  # This line is way too long and should be wrapped according to PEP8 standards
    return result

unused_var = 42
'''
    test_file.write_text(test_content)
    print("   ✍️  File created with style issues (E501, F841, E251)")
    print()

    # Wait for manager to detect changes
    print("⏳ Waiting for Controlling Manager to detect...")
    await asyncio.sleep(6)

    # Check status
    status = manager.get_status_report()
    print("📊 MANAGER STATUS:")
    for key, value in status.items():
        print(f"   • {key}: {value}")
    print()

    # Check for alerts
    alerts = manager.get_pending_alerts()
    if alerts:
        print(f"🚨 {len(alerts)} Actionable Alert(s):")
        for alert in alerts:
            print(f"   • [{alert.priority.value.upper()}] {alert.title}")
            print(f"     File: {alert.file_path}")
            print(f"     Suggestion: {alert.suggested_action}")
            print()
    else:
        print("✅ No pending alerts (issues may have been auto-fixed)")
        print()

    # Check learning data
    print("🧠 LEARNING ENGINE:")
    profile = manager.learning.get_user_style_profile()
    print(f"   • Patterns learned: {profile['total_patterns_learned']}")
    print(f"   • Fix success rate: {profile['fix_success_rate']:.1%}")
    print()

    # Show knowledge layer
    knowledge = manager.knowledge
    logs = list(knowledge.logs_path.glob("*.jsonl"))
    print(f"🗄️  SHARED KNOWLEDGE:")
    print(f"   • Log files: {len(logs)}")
    print(f"   • Knowledge entries: {len(list(knowledge.knowledge_path.glob('*.json')))}")
    print()

    # Cleanup
    print("🧹 Cleaning up demo file...")
    if test_file.exists():
        test_file.unlink()
    print("   ✅ Demo complete!")
    print()

    # Stop manager
    manager.stop()
    print("🛑 Controlling Manager stopped")
    print()

    print("""
╔═══════════════════════════════════════════════════════════╗
║  🎉 DEMO COMPLETE                                          ║
║                                                           ║
║  Your parallel working system is ready!                   ║
║                                                           ║
║  Next steps:                                              ║
║  1. Edit any Python file                                  ║
║  2. Watch Controlling Manager detect changes              ║
║  3. See agents auto-fix issues (high confidence)          ║
║  4. Review actionable alerts (medium confidence)          ║
║                                                           ║
║  Run with:                                                ║
║     python -m src.core.controlling_manager                ║
╚═══════════════════════════════════════════════════════════╝
""")


async def interactive_mode():
    """
    Interactive mode - runs continuously while user works
    """
    print("""
╔═══════════════════════════════════════════════════════════╗
║     🚀 PARALLEL WORKING SYSTEM - INTERACTIVE MODE         ║
║                                                           ║
║  You: Focus on coding                                     ║
║  Agents: Testing, fixing, learning in background         ║
║  Manager: Coordinating, alerting when needed             ║
╚═══════════════════════════════════════════════════════════╝
""")

    manager = await start_controlling_manager(".")

    print("✅ System active! Start editing files...")
    print("   Press Ctrl+C to stop")
    print()

    try:
        while True:
            await asyncio.sleep(10)

            # Periodic status report
            status = manager.get_status_report()
            pending = len(manager.get_pending_alerts())

            if pending > 0:
                print(f"⚡ {pending} pending alert(s) - check notifications")

    except KeyboardInterrupt:
        print("\n🛑 Stopping...")
        manager.stop()
        print("✅ System stopped")


def print_architecture():
    """Print the system architecture"""
    print("""
┌─────────────────────────────────────────┐
│  🧠 CONTROLLING MANAGER (Background)   │
│  • Überwacht alle Agents & Prozesse    │
│  • Loggt strukturiert (JSONL)          │
│  • Triggert Auto-Fix/Re-Test bei Need │
│  • Sendet nur "Actionable Alerts"      │
└─────────────────────────────────────────┘
         ▲              ▲
         │              │
┌────────┴─┐    ┌──────┴────────┐
│ 👨‍💻 DU    │    │ 🤖 AGENTS     │
│ • Codest  │    │ • Testen      │
│ • Testest │    │ • Lernen      │
│ • Ideest  │    │ • Reports     │
└───────────┘    └───────────────┘
         │              │
         ▼              ▼
┌─────────────────────────────────────────┐
│  🗄️ SHARED KNOWLEDGE LAYER            │
│  • tests/.knowledge/*.json            │
│  • logs/structured/*.jsonl            │
│  • queue/pending_tasks/*.yaml         │
└─────────────────────────────────────────┘

COMPONENTS:
  🧠 StrategicLearningEngine  - Learns from your edits
  🔧 AutoHealingSystem         - Fixes code issues
  🎯 ControllingManager         - Coordinates everything
  🗄️  SharedKnowledgeLayer     - Central data store

WORKFLOW:
  1. You edit a file
  2. Manager detects change (JSONL log)
  3. Agents analyze in parallel
  4. High-confidence fixes: Auto-applied
  5. Medium-confidence: Actionable alert
  6. You decide: Accept, reject, modify
  7. System learns from your decision
""")


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(
        description="Parallel Working System - User + Agents"
    )
    parser.add_argument(
        "--mode",
        choices=["demo", "interactive", "arch"],
        default="demo",
        help="Run mode: demo (quick test), interactive (continuous), arch (show architecture)"
    )

    args = parser.parse_args()

    if args.mode == "arch":
        print_architecture()
    elif args.mode == "interactive":
        asyncio.run(interactive_mode())
    else:
        asyncio.run(demo_user_working())
