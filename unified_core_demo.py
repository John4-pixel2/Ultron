"""
🎯 UNIFIED CORE DEMO - Zeigt ALLE Systeme zusammenarbeitend

Dieser Demo zeigt das vollständige agenten-unterstützte Coding-Environment:
- Unified Strategic Core (Single Source of Truth)
- ControllingManager (Tactical)
- Master Sommelier (Strategic)
- Research Lab (Discovery)
- AI University (Learning)
- Self-Improvement Loop

Usage:
    python unified_core_demo.py --mode full
"""

import asyncio
import argparse
import sys
from pathlib import Path
from datetime import datetime

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / "src"))

from src.core.unified_strategic_core import (
    UnifiedStrategicCore, 
    UnifiedGoal, 
    GoalPriority,
    SystemComponent,
    Skill,
    ResearchFinding
)


def print_header(title: str):
    """Print a formatted header"""
    width = 60
    print("\n" + "=" * width)
    print(f"  {title}")
    print("=" * width)


def print_section(title: str):
    """Print a section divider"""
    print(f"\n📌 {title}")
    print("-" * 40)


def print_success(message: str):
    """Print success message"""
    print(f"✅ {message}")


def print_info(message: str):
    """Print info message"""
    print(f"ℹ️  {message}")


def print_alert(message: str):
    """Print alert message"""
    print(f"🚨 {message}")


async def demo_full_system():
    """
    🚀 Vollständige System-Demonstration
    
    Zeigt alle Komponenten zusammenarbeitend:
    1. Core initialisieren
    2. Ziele definieren
    3. Skills lernen
    4. Forschung integrieren
    5. Self-improvement loop
    6. Dashboard anzeigen
    """
    print_header("🎯 UNIFIED STRATEGIC CORE DEMO")
    print(f"Startzeit: {datetime.now().strftime('%H:%M:%S')}")
    print("\n🎭 Scenario: Du beginnst eine Coding Session...")
    
    # Step 1: Core initialisieren
    print_section("Step 1: Unified Core initialisieren")
    core = UnifiedStrategicCore()
    print_success("Unified Strategic Core erstellt")
    print_info("Single Source of Truth: .unified_knowledge/")
    
    # Initialize without starting background tasks for demo
    core.initialize_all_systems()
    print_success("Alle Subsysteme initialisiert")
    
    # Step 2: Ziele definieren (wie in deinem echten Projekt)
    print_section("Step 2: Projekt-Ziele definieren")
    
    goals = [
        UnifiedGoal(
            goal_id="phase1_qwen",
            title="QwenClient Implementation",
            description="Implement Qwen AI client with full API support",
            priority=GoalPriority.CRITICAL,
            phase="phase_1_foundation",
            milestone="Foundation Complete",
            related_systems=[
                SystemComponent.CONTROLLING_MANAGER,
                SystemComponent.MASTER_SOMMELIER
            ],
            required_skills=["api_client", "async_python"],
            progress=0.8,  # 80% done
            status="in_progress"
        ),
        UnifiedGoal(
            goal_id="phase1_testing",
            title="Testing Infrastructure",
            description="Unit tests, integration tests, mock server",
            priority=GoalPriority.HIGH,
            phase="phase_1_foundation",
            milestone="Foundation Complete",
            related_systems=[
                SystemComponent.CONTROLLING_MANAGER,
                SystemComponent.SELF_OPTIMIZER
            ],
            required_skills=["pytest", "mocking", "ci_cd"],
            progress=0.4,  # 40% done
            status="in_progress"
        ),
        UnifiedGoal(
            goal_id="phase2_goals",
            title="Goal Management System",
            description="Goal DSL, progress tracking, priority system",
            priority=GoalPriority.HIGH,
            phase="phase_2_core_autonomy",
            milestone="Core Autonomy",
            related_systems=[
                SystemComponent.MASTER_SOMMELIER,
                SystemComponent.AI_UNIVERSITY
            ],
            required_skills=["goal_orchestration", "progress_tracking"],
            progress=0.1,
            status="not_started"
        ),
        UnifiedGoal(
            goal_id="phase3_learning",
            title="Learning System Integration",
            description="Performance analysis, self-optimization, knowledge base",
            priority=GoalPriority.MEDIUM,
            phase="phase_3_advanced",
            milestone="Advanced Capabilities",
            related_systems=[
                SystemComponent.AI_UNIVERSITY,
                SystemComponent.RESEARCH_LAB,
                SystemComponent.SKILL_HARVESTER
            ],
            required_skills=["ml_analysis", "pattern_recognition"],
            research_needed=True,
            progress=0.0,
            status="not_started"
        ),
    ]
    
    for goal in goals:
        core.knowledge.add_goal(goal)
    
    print_success(f"{len(goals)} Ziele definiert")
    
    # Show goals by phase
    print("\n🗂️  Ziele nach Phase:")
    phases = ["phase_1_foundation", "phase_2_core_autonomy", "phase_3_advanced"]
    for phase in phases:
        phase_goals = core.knowledge.get_goals_by_phase(phase)
        if phase_goals:
            avg_progress = sum(g.progress for g in phase_goals) / len(phase_goals)
            print(f"   {phase}: {len(phase_goals)} goals, {avg_progress:.0%} avg progress")
    
    # Step 3: Skills lernen (aus deiner Arbeit)
    print_section("Step 3: Skills aus Arbeit lernen")
    
    skills = [
        Skill(
            skill_id="auto_healing",
            name="Auto-Healing System",
            category="coding",
            description="Automatic detection and fixing of code issues",
            source=SystemComponent.CONTROLLING_MANAGER,
            source_reference="src/core/auto_healing_system.py",
            confidence=0.85,
            usage_count=42,
            success_rate=0.92,
            applicable_goals=["phase1_qwen", "phase1_testing"],
            examples=["Import error fixes", "Style issue correction"]
        ),
        Skill(
            skill_id="strategic_learning",
            name="Strategic Learning Engine",
            category="architecture",
            description="Track fix outcomes and learn user patterns",
            source=SystemComponent.CONTROLLING_MANAGER,
            source_reference="src/core/strategic_learning_engine.py",
            confidence=0.75,
            usage_count=28,
            success_rate=0.88,
            applicable_goals=["phase1_testing", "phase3_learning"],
            examples=["Confidence scoring", "Style profile extraction"]
        ),
        Skill(
            skill_id="controlling_manager",
            name="Controlling Manager Orchestration",
            category="architecture",
            description="Background supervisor coordinating agents and user",
            source=SystemComponent.CONTROLLING_MANAGER,
            source_reference="src/core/controlling_manager.py",
            confidence=0.80,
            usage_count=15,
            success_rate=0.95,
            applicable_goals=["phase2_goals", "phase1_qwen"],
            examples=["Actionable alerts", "Parallel coordination"]
        ),
    ]
    
    for skill in skills:
        core.knowledge.add_skill(skill)
    
    print_success(f"{len(skills)} Skills gelernt")
    
    # Show high-confidence skills
    high_conf = core.knowledge.get_high_confidence_skills(0.8)
    print(f"\n🎓 High-Confidence Skills ({len(high_conf)}):")
    for skill in high_conf:
        print(f"   • {skill.name} ({skill.confidence:.0%} conf, {skill.success_rate:.0%} success)")
    
    # Step 4: Forschung integrieren
    print_section("Step 4: Forschungsergebnisse einbinden")
    
    findings = [
        ResearchFinding(
            finding_id="qa_tech_analysis",
            title="QA Tech Autonomous Testing Patterns",
            category="framework",
            source_url="https://qa.tech",
            summary="Multi-agent testing with Builder→Validator→Supervisor workflow",
            details={
                "pattern": "AI Builds → AI Validates → Human Supervises",
                "value": "Detects UX issues before production",
                "integration": "Connect to GitHub for pre-review testing"
            },
            applicable_systems=[
                SystemComponent.CONTROLLING_MANAGER,
                SystemComponent.SELF_OPTIMIZER
            ],
            integration_complexity="moderate",
            integrated=False
        ),
        ResearchFinding(
            finding_id="sabrina_patterns",
            title="Sabrina.dev Automation Workflows",
            category="pattern",
            source_url="https://agents.sabrina.dev",
            summary="820+ proven automation workflows across 22 categories",
            details={
                "popular_tools": ["OpenAI + n8n", "Telegram + OpenAI", "Supabase + OpenAI"],
                "key_categories": ["AI Agents (603)", "Content (314)", "Data (238)"],
                "lesson": "Real-world validation of our approach"
            },
            applicable_systems=[
                SystemComponent.MASTER_SOMMELIER,
                SystemComponent.AI_UNIVERSITY,
                SystemComponent.SKILL_HARVESTER
            ],
            integration_complexity="simple",
            integrated=True,
            integration_date=datetime.now()
        ),
    ]
    
    for finding in findings:
        core.knowledge.add_finding(finding)
    
    print_success(f"{len(findings)} Forschungsergebnisse hinzugefügt")
    
    pending = core.knowledge.get_pending_research()
    print(f"\n🔬 Pending Research: {len(pending)} (wird im Self-Improvement Loop integriert)")
    
    # Step 5: System-Health-Check
    print_section("Step 5: System Health Check")
    
    health = core.knowledge.get_system_health()
    print("\n📊 System Status:")
    print(f"   Total Goals: {health['goals_status']['total']}")
    print(f"   Completed: {health['goals_status']['completed']} ✅")
    print(f"   Blocked: {health['goals_status']['blocked']} 🚫")
    print(f"   Critical: {health['goals_status']['critical']} 🚨")
    print(f"   Skills Learned: {health['skills_learned']} 🎓")
    print(f"   High Confidence: {health['high_confidence_skills']} 🏆")
    print(f"   Pending Research: {health['pending_research']} 🔬")
    print(f"   Health Score: {health['system_health_score']:.0%} 💪")
    
    # Step 6: Dashboard anzeigen
    print_section("Step 6: User Dashboard")
    
    dashboard = core.get_dashboard()
    print("\n🖥️  DASHBOARD:")
    print(f"   Active Goals: {dashboard['active_goals']}")
    print(f"   Recent Skills: {len(dashboard['recent_skills'])} used this week")
    print(f"   Pending Alerts: {dashboard['pending_alerts']}")
    print(f"   Improvement Cycles: {dashboard['improvement_cycles']}")
    
    # Step 7: Next Action suggest
    print_section("Step 7: Empfohlene nächste Aktion")
    
    suggestion = core.suggest_next_action()
    if suggestion:
        print(f"\n💡 {suggestion}")
    else:
        print("\n💡 Alles läuft optimal! Review abgeschlossene Ziele.")
    
    # Summary
    print_header("DEMO ZUSAMMENFASSUNG")
    print("\n✅ WAS GEZEIGT WURDE:")
    print("   1. Unified Strategic Core initialisiert")
    print("   2. Ziele aus allen Phasen definiert")
    print("   3. Skills gelernt (Auto-Healing, Learning Engine, etc.)")
    print("   4. Forschung integriert (QA Tech, Sabrina.dev)")
    print("   5. System Health überwacht")
    print("   6. Dashboard zeigt Status")
    print("   7. Nächste Aktion vorgeschlagen")
    
    print("\n🔄 SELF-IMPROVEMENT LOOP:")
    print("   Alle 5 Minuten automatisch:")
    print("   → Analyse → Lernen → Optimieren → Ausführen → Validieren")
    
    print("\n🎭 DEIN ARBEITSUMFELD:")
    print("   ┌─────────────┐     ┌─────────────┐     ┌─────────────┐")
    print("   │  👨‍💻 DU     │     │ 🤖 AGENTS   │     │ 🧠 CORE     │")
    print("   │  Codest     │◄───►│  Fixen      │◄───►│  Orch.      │")
    print("   │  Testest    │     │  Lernen     │     │  Trackt     │")
    print("   │  Ideest     │     │  Reporten   │     │  Alertet    │")
    print("   └─────────────┘     └─────────────┘     └─────────────┘")
    
    print("\n🍷 DAS WEINREGAL FÜLLT SICH:")
    print(f"   • {len(high_conf)} ausgezeichnete Skills (85%+ confidence)")
    print(f"   • {len([s for s in skills if s.confidence >= 0.5])} gute Skills (50%+ confidence)")
    print(f"   • System lernt mit jedem Commit!")
    
    print(f"\n⏱️  Ende: {datetime.now().strftime('%H:%M:%S')}")
    print("\n" + "=" * 60)
    print("  🚀 System bereit für Produktiv-Einsatz!")
    print("=" * 60)
    
    return core


async def demo_coding_session():
    """
    📝 Simulierte Coding Session
    
    Zeigt wie das System arbeitet während du codest.
    """
    print_header("CODING SESSION SIMULATION")
    
    print("\n👨‍💻 Du erstellst eine neue Python-Datei...")
    await asyncio.sleep(1)
    
    print("\n🤖 AGENTEN REAGIEREN:")
    
    actions = [
        ("ControllingManager", "Datei überwacht", "Watching test_file.py"),
        ("AutoHealing", "Style-Check", "E501 Line too long detected"),
        ("LearningEngine", "Pattern erkannt", "Dein üblicher Fix: break at 88 chars"),
        ("AutoHealing", "Auto-Fix", "✅ Fixed automatically (85% confidence)"),
        ("MasterSommelier", "Strategie", "→ Nächstes Ziel: Testing Infrastructure"),
        ("UnifiedCore", "Learning", "Skill 'line_breaking' confidence ↑ 82% → 84%"),
    ]
    
    for agent, action, detail in actions:
        print(f"   [{agent:15}] {action:15} → {detail}")
        await asyncio.sleep(0.5)
    
    print("\n✅ Du hast NICHTS unterbrochen - alles lief im Hintergrund!")


async def demo_parallel_agents():
    """
    🐝 Parallel Agent Coordination Demo
    """
    print_header("PARALLEL AGENT COORDINATION")
    
    print("\n🎭 Alle Agenten arbeiten GLEICHZEITIG:")
    
    async def coding_agent():
        await asyncio.sleep(0.5)
        print("   [CodingAgent]   Fix applied → test_file.py")
    
    async def testing_agent():
        await asyncio.sleep(0.7)
        print("   [TestingAgent]  UX check passed → No issues")
    
    async def review_agent():
        await asyncio.sleep(0.9)
        print("   [ReviewAgent]   Quality score → 94/100")
    
    async def learning_agent():
        await asyncio.sleep(1.1)
        print("   [LearningAgent] Pattern learned → Style preference updated")
    
    # Run all agents in parallel
    await asyncio.gather(
        coding_agent(),
        testing_agent(),
        review_agent(),
        learning_agent()
    )
    
    print("\n✅ Alle Agenten fertig in ~1.1 Sekunden (parallel!)")
    print("   Statt 3.2 Sekunden (seriell)")


def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(description="Unified Strategic Core Demo")
    parser.add_argument(
        "--mode",
        choices=["full", "coding", "parallel", "quick"],
        default="full",
        help="Demo mode"
    )
    
    args = parser.parse_args()
    
    try:
        if args.mode == "full":
            # Run full system demo
            asyncio.run(demo_full_system())
            
            # Then show coding session
            print("\n" + "=" * 60)
            input("\n⏎ Drücke Enter für Coding-Session Demo...")
            asyncio.run(demo_coding_session())
            
            # Then show parallel agents
            print("\n" + "=" * 60)
            input("\n⏎ Drücke Enter für Parallel-Agents Demo...")
            asyncio.run(demo_parallel_agents())
            
        elif args.mode == "coding":
            asyncio.run(demo_coding_session())
            
        elif args.mode == "parallel":
            asyncio.run(demo_parallel_agents())
            
        elif args.mode == "quick":
            # Just show dashboard
            core = UnifiedStrategicCore()
            core.initialize_all_systems()
            
            # Add sample data
            core.knowledge.add_goal(UnifiedGoal(
                goal_id="demo", title="Demo Goal", description="Demo",
                priority=GoalPriority.MEDIUM, phase="demo", milestone="Demo",
                progress=0.5, status="in_progress"
            ))
            
            print_header("QUICK DASHBOARD")
            dashboard = core.get_dashboard()
            print(f"\nSystem Health: {core.knowledge.get_system_health()}")
            print(f"\nDashboard: {dashboard}")
    
    except KeyboardInterrupt:
        print("\n\n🛑 Demo unterbrochen")
    except Exception as e:
        print(f"\n\n❌ Fehler: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
