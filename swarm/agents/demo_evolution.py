"""
🔄 Evolutionary Lab Demo: Self-Improving UI Integration Agent

Dieses Skript demonstriert das vollständige Evolutionary Lab:
1. Testet UI Integration Agent auf echtem Task
2. Analysiert Fehler (wie in Case 001)
3. Evolviert Agent basierend auf Learnings
4. Zeigt Knowledge Sharing
"""

import asyncio
import sys
from pathlib import Path

# Setup
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from swarm.agents.evolutionary_lab import (
    EvolutionaryAgentLab, 
    AgentGenome, 
    run_evolution_cycle
)
from swarm.agents.ui_integration_agent import UIIntegrationAgent
from datetime import datetime


async def demo_evolution():
    """🧬 Vollständige Evolution-Demo"""
    
    print("="*70)
    print("🧬 EVOLUTIONARY AGENT LAB - LIVE DEMO")
    print("="*70)
    print()
    
    # 1. Initialisiere Lab
    lab = EvolutionaryAgentLab(base_path=Path(".evolutionary_lab"))
    
    # 2. Registriere UI Agent v1.0 (der aus Case 001)
    genome_v1 = AgentGenome(
        agent_id="ui_specialist_v1.0",
        parent_id=None,
        version=1.0,
        validation_strictness=0.5,    # Mittel (war zu schwach!)
        uncertainty_threshold=0.5,   # Zu hoch (sollte früher fragen)
        context_awareness_level=1,     # Zu flach (hat Block nicht gesehen)
        pattern_matching_depth=1,
        created_at=datetime.now().isoformat(),
        mutations=[],
        fitness_score=0.0
    )
    
    agent_v1 = UIIntegrationAgent(name="ui_specialist_v1.0")
    
    # Speichere Code
    code_v1 = Path(__file__).parent / "ui_integration_agent.py"
    if code_v1.exists():
        lab.register_agent(genome_v1, code_v1.read_text())
    else:
        lab.register_agent(genome_v1, "# placeholder code")
    
    print("🧬 PHASE 1: INITIAL POPULATION")
    print(f"   Agent: {genome_v1.agent_id}")
    print(f"   Validation strictness: {genome_v1.validation_strictness}")
    print(f"   Context awareness: Level {genome_v1.context_awareness_level}")
    print()
    
    # 3. Simuliere Trial (wie in Case 001)
    # Da wir nicht das echte Dashboard zerstören wollen, simulieren wir
    
    print("🧬 PHASE 2: EVOLUTION TRIAL")
    print("   Task: Add Discovery Tab to dashboard.py")
    print()
    
    # Simuliere das Ergebnis aus Case 001
    simulated_result = {
        "success": False,
        "changes_made": ["Added import", "Extended tabs", "Added content (WRONG PLACE)"],
        "error": "Validation failed - content placed outside all blocks",
        "warnings": [
            "CRITICAL: tab6 block not inside conditional - will execute unconditionally!",
            "With-statements decreased - possible block removal"
        ],
        "uncertainty_score": 0.8,  # Agent war sich sehr unsicher, hat's aber verschwiegen
        "validation": {
            "ast_valid": False,
            "before": "abc123",
            "after": None
        }
    }
    
    # Manuelles Trial (normal würde run_evolution_trial() das ausführen)
    from swarm.agents.evolutionary_lab import EvolutionTrial
    
    trial = EvolutionTrial(
        trial_id=f"trial_{genome_v1.agent_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
        agent_id=genome_v1.agent_id,
        task_type="ui_integration",
        task_description="Add Discovery Tab to Streamlit dashboard",
        success=False,
        execution_time_ms=2000,
        changes_made=3,
        errors=["Validation failed - structural issue"],
        warnings=simulated_result["warnings"],
        uncertainty_score=0.8,
        root_cause="CRITICAL: Tab content placed outside all code blocks - structural context blindness",
        fix_applied=None,  # Will be applied after evolution
        timestamp=datetime.now().isoformat()
    )
    
    lab._save_trial(trial)
    lab.trials_history.append(trial)
    
    print(f"   Trial Result: {'✅ SUCCESS' if trial.success else '❌ FAILURE'}")
    print(f"   Root Cause: {trial.root_cause}")
    print(f"   Uncertainty: {trial.uncertainty_score:.0%}")
    print()
    
    # Update Fitness
    await lab._update_fitness(genome_v1.agent_id, trial)
    
    print(f"   Updated Fitness: {lab.population[genome_v1.agent_id].fitness_score:.2f}")
    print()
    
    # 4. EVOLUTION
    print("🧬 PHASE 3: EVOLUTION")
    print("   Analyzing failure pattern...")
    print("   Detected: Structural context blindness")
    print("   Mutation strategy: Deeper context awareness + Stricter validation")
    print()
    
    # Evolviere
    new_genome = lab.evolve_agent(genome_v1.agent_id)
    
    if new_genome:
        print(f"   🆕 NEW AGENT CREATED:")
        print(f"      ID: {new_genome.agent_id}")
        print(f"      Mutations: {new_genome.mutations}")
        print(f"      Validation: {genome_v1.validation_strictness} → {new_genome.validation_strictness}")
        print(f"      Context Level: {genome_v1.context_awareness_level} → {new_genome.context_awareness_level}")
        print()
        
        # Registriere als neue Population
        lab.register_agent(new_genome, "# evolved agent code with AST validation")
    
    # 5. KNOWLEDGE SHARING
    print("🧬 PHASE 4: KNOWLEDGE EXTRACTION")
    print("   Extracting fundamental learnings...")
    print()
    
    learnings = {
        "pattern_discovered": "Partial Success with False Confidence",
        "applies_to": ["UIIntegrationAgent", "CodeModificationAgent", "AnyAgentThatEditsFiles"],
        "symptoms": [
            "Agent reports success but validation too weak",
            "Content placed at wrong structural level",
            "High uncertainty hidden from output"
        ],
        "solution": {
            "validation": "AST-based structural checks (not just syntax)",
            "context": "Track indentation and parent blocks",
            "transparency": "Expose uncertainty_score in all outputs"
        },
        "cross_agent_value": "Any agent that modifies code can use this pattern"
    }
    
    # Speichere als globales Learning
    learning_file = Path(".learning_data/fundamental_patterns.json")
    learning_file.parent.mkdir(exist_ok=True)
    
    with open(learning_file, 'w') as f:
        json.dump(learnings, f, indent=2)
    
    print(f"   📚 Learning saved: {learning_file}")
    print(f"   Cross-agent applicability: {len(learnings['applies_to'])} agent types")
    print()
    
    # 6. REPORT
    print("🧬 PHASE 5: EVOLUTION REPORT")
    report = lab.generate_learning_report()
    
    print(f"   Population size: {report['population_size']}")
    print(f"   Success rate: {report['success_rate']:.0%}")
    print(f"   Evolution velocity: {report['evolution_velocity']:.0%}")
    print()
    
    print("   🏆 TOP AGENTS:")
    for agent in report['best_agents']:
        print(f"      {agent['id']}: fitness={agent['fitness']:.2f}, mutations={agent['mutations']}")
    
    print()
    print("="*70)
    print("✨ EVOLUTION COMPLETE")
    print("="*70)
    print()
    print("🎯 KEY INSIGHTS:")
    print("   1. Agents can evolve from failure (like biological evolution)")
    print("   2. Knowledge is extracted and shared across agent types")
    print("   3. Each generation learns from previous generations' mistakes")
    print("   4. System becomes more robust over time (anti-fragile)")
    print()
    print("💡 NEXT STEPS:")
    print("   - Run more trials to gather data")
    print("   - Evolve other agent types (StudyEngine, ControllingManager)")
    print("   - Create cross-breeding between successful agents")
    print("   - Build fitness prediction (evolve before testing)")


if __name__ == "__main__":
    import json
    asyncio.run(demo_evolution())
