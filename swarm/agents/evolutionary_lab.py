"""
🧬 Evolutionary Agent Laboratory (EAL)

Ein selbstverbesserndes Multi-Agent-System das:
1. Agenten auf echten Tasks testet
2. Fehler analysiert und kategorisiert
3. Agent-Code evolutionär verbessert
4. Learnings in Knowledge Base speichert
5. Andere Agenten von Learnings profitieren lässt

Konzept: Evolutionäre Drift + Selektion + Vererbung
"""

import json
import hashlib
import asyncio
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Any, Optional, Callable
from dataclasses import dataclass, asdict
from enum import Enum
import random


class EvolutionStage(Enum):
    """Stadien der Agent-Evolution"""
    BIRTH = "birth"           # Agent erstellt
    TRIAL = "trial"           # Erste Tasks
    LEARNING = "learning"     # Aus Fehlern lernen
    MATURE = "mature"         # Stabil & zuverlässig
    BREEDING = "breeding"     # Erzeugt neue Agent-Versionen
    RETIRED = "retired"       # Abgelöst durch bessere Version


@dataclass
class AgentGenome:
    """Genetische Information eines Agents"""
    agent_id: str
    parent_id: Optional[str]      # Von welchem Agent abstammen?
    version: float                  # 1.0, 1.1, 2.0, etc.
    
    # Gene: Verhaltens-Parameter
    validation_strictness: float   # 0.0-1.0 (wie streng validieren?)
    uncertainty_threshold: float    # Ab wann Mensch fragen?
    context_awareness_level: int    # Wie tief Kontext tracken?
    pattern_matching_depth: int     # Wie komplexe Patterns?
    
    # Metadaten (non-default arguments must come before defaults)
    created_at: str
    mutations: List[str]           # Was wurde verändert?
    
    # Multi-Model Integration Gene (default arguments)
    preferred_model: str = "auto"  # Bevorzugtes Modell
    model_fallback_chain: List[str] = None  # Fallback-Chain für Modelle
    model_performance_history: Dict[str, float] = None  # Performance pro Modell
    
    fitness_score: float = 0.0     # 0-1, basierend auf Erfolg
    
    def mutate(self, mutation_type: str, new_value: Any) -> "AgentGenome":
        """Erzeugt neue Genome-Version mit Mutation"""
        new_genome = AgentGenome(
            agent_id=f"{self.agent_id}_v{self.version + 0.1:.1f}",
            parent_id=self.agent_id,
            version=self.version + 0.1,
            validation_strictness=self.validation_strictness,
            uncertainty_threshold=self.uncertainty_threshold,
            context_awareness_level=self.context_awareness_level,
            pattern_matching_depth=self.pattern_matching_depth,
            preferred_model=self.preferred_model,
            model_fallback_chain=self.model_fallback_chain.copy() if self.model_fallback_chain else None,
            model_performance_history=self.model_performance_history.copy() if self.model_performance_history else None,
            created_at=datetime.now().isoformat(),
            mutations=self.mutations + [mutation_type],
            fitness_score=0.0  # Reset für neue Version
        )
        
        # Mutation anwenden
        if mutation_type == "stricter_validation":
            new_genome.validation_strictness = min(1.0, new_value)
        elif mutation_type == "lower_uncertainty_threshold":
            new_genome.uncertainty_threshold = max(0.0, new_value)
        elif mutation_type == "deeper_context":
            new_genome.context_awareness_level += 1
        elif mutation_type == "better_patterns":
            new_genome.pattern_matching_depth += 1
        elif mutation_type == "change_model":
            new_genome.preferred_model = new_value
        elif mutation_type == "optimize_model_chain":
            new_genome.model_fallback_chain = new_value
            
        return new_genome
    
    def learn_model_performance(self, model: str, success_rate: float):
        """Lernt welche Modelle für welchen Agenten am besten funktionieren"""
        if self.model_performance_history is None:
            self.model_performance_history = {}
        self.model_performance_history[model] = success_rate
    
    def get_best_model(self) -> str:
        """Gibt das beste Modell basierend auf Performance-History zurück"""
        if not self.model_performance_history:
            return self.preferred_model
        
        best_model = max(self.model_performance_history, key=self.model_performance_history.get)
        return best_model


@dataclass
class EvolutionTrial:
    """Ein Test-Lauf eines Agents"""
    trial_id: str
    agent_id: str
    task_type: str              # z.B. "ui_integration"
    task_description: str
    
    # Ergebnis
    success: bool
    execution_time_ms: int
    changes_made: int
    errors: List[str]
    warnings: List[str]
    uncertainty_score: float
    
    # Learning
    root_cause: Optional[str]    # Warum ist es schiefgegangen?
    fix_applied: Optional[str]   # Was haben wir gelernt?
    
    timestamp: str


class EvolutionaryAgentLab:
    """
    🧬 Hauptlabor für Agent-Evolution
    
    Verwaltet Population von Agenten, führt Trials durch,
    selektiert beste, züchtet neue Versionen.
    """
    
    def __init__(self, base_path: Path = None):
        self.base_path = base_path or Path(".evolutionary_lab")
        self.base_path.mkdir(exist_ok=True)
        
        # Sub-Verzeichnisse
        self.genomes_path = self.base_path / "genomes"
        self.trials_path = self.base_path / "trials"
        self.learnings_path = self.base_path / "learnings"
        self.population_path = self.base_path / "population"
        
        for p in [self.genomes_path, self.trials_path, self.learnings_path, self.population_path]:
            p.mkdir(exist_ok=True)
        
        # Aktive Population
        self.population: Dict[str, AgentGenome] = {}
        self.trials_history: List[EvolutionTrial] = []
        
        # Lade bestehende
        self._load_population()
        self._load_trials()
        
        print(f"🧬 Evolutionary Agent Lab initialized")
        print(f"   Population: {len(self.population)} agents")
        print(f"   Trials history: {len(self.trials_history)} runs")
    
    def register_agent(self, genome: AgentGenome, agent_code: str):
        """Registriert neuen Agent in Population"""
        self.population[genome.agent_id] = genome
        
        # Speichere Genome
        genome_file = self.genomes_path / f"{genome.agent_id}.json"
        with open(genome_file, 'w') as f:
            json.dump(asdict(genome), f, indent=2)
        
        # Speichere Agent-Code
        code_file = self.population_path / f"{genome.agent_id}.py"
        with open(code_file, 'w') as f:
            f.write(agent_code)
        
        print(f"🆕 Agent registered: {genome.agent_id} (v{genome.version})")
        if genome.parent_id:
            print(f"   ↳ Evolved from: {genome.parent_id}")
    
    async def run_evolution_trial(
        self, 
        agent_id: str, 
        task_func: Callable,
        task_description: str
    ) -> EvolutionTrial:
        """
        Führt evolutionären Test-Lauf durch
        
        Args:
            agent_id: Welcher Agent wird getestet?
            task_func: Die Task-Funktion (z.B. integrate_discovery_tab)
            task_description: Was wird getestet?
        """
        trial_id = f"trial_{agent_id}_{datetime.now().strftime('%Y%m%d_%H%M%S_%f')}"
        
        print(f"\n🔬 Evolution Trial: {trial_id}")
        print(f"   Agent: {agent_id}")
        print(f"   Task: {task_description}")
        
        start_time = datetime.now()
        
        try:
            # Führe Task aus
            result = await task_func()
            
            execution_time = (datetime.now() - start_time).total_seconds() * 1000
            
            # Erstelle Trial-Record
            trial = EvolutionTrial(
                trial_id=trial_id,
                agent_id=agent_id,
                task_type=task_description.split(":")[0],
                task_description=task_description,
                success=result.get("success", False),
                execution_time_ms=int(execution_time),
                changes_made=len(result.get("changes_made", [])),
                errors=[result.get("error", "")] if result.get("error") else [],
                warnings=result.get("warnings", []),
                uncertainty_score=result.get("uncertainty_score", 0.5),
                root_cause=None,  # Wird später analysiert
                fix_applied=None,
                timestamp=datetime.now().isoformat()
            )
            
            # Analyse: Warum ist es schiefgegangen?
            if not trial.success:
                trial.root_cause = self._analyze_failure(trial)
            
            # Speichere Trial
            self._save_trial(trial)
            self.trials_history.append(trial)
            
            # Update Agent Fitness
            await self._update_fitness(agent_id, trial)
            
            print(f"   ✅ Trial complete: {'SUCCESS' if trial.success else 'FAILURE'}")
            print(f"   📊 Uncertainty: {trial.uncertainty_score:.0%}")
            if trial.warnings:
                print(f"   ⚠️  Warnings: {len(trial.warnings)}")
            
            return trial
            
        except Exception as e:
            print(f"   ❌ Trial crashed: {e}")
            
            trial = EvolutionTrial(
                trial_id=trial_id,
                agent_id=agent_id,
                task_type="crash",
                task_description=task_description,
                success=False,
                execution_time_ms=0,
                changes_made=0,
                errors=[str(e)],
                warnings=[],
                uncertainty_score=1.0,
                root_cause=f"Crash: {str(e)[:100]}",
                timestamp=datetime.now().isoformat()
            )
            
            self._save_trial(trial)
            return trial
    
    def _analyze_failure(self, trial: EvolutionTrial) -> str:
        """Analysiert warum ein Trial fehlgeschlagen ist"""
        if trial.warnings:
            # Suche nach kritischen Warnungen
            critical = [w for w in trial.warnings if "CRITICAL" in w]
            if critical:
                return f"Critical structural issue: {critical[0][:80]}"
        
        if trial.errors:
            return f"Execution error: {trial.errors[0][:80]}"
        
        if trial.uncertainty_score > 0.5:
            return f"High uncertainty ({trial.uncertainty_score:.0%}) - agent was unsure"
        
        return "Unknown failure reason"
    
    def _save_trial(self, trial: EvolutionTrial):
        """Speichere Trial in History"""
        trial_file = self.trials_path / f"{trial.trial_id}.json"
        with open(trial_file, 'w') as f:
            json.dump(asdict(trial), f, indent=2, default=str)
    
    async def _update_fitness(self, agent_id: str, trial: EvolutionTrial):
        """Aktualisiere Fitness-Score des Agents"""
        if agent_id not in self.population:
            return
        
        genome = self.population[agent_id]
        
        # Berechne neuen Fitness-Score
        # Erfolg = +0.3, schnell = +0.2, wenig Warnings = +0.2, niedrige Unsicherheit = +0.3
        success_bonus = 0.3 if trial.success else 0.0
        speed_bonus = 0.2 if trial.execution_time_ms < 5000 else 0.1
        warning_bonus = 0.2 if len(trial.warnings) < 2 else 0.0
        confidence_bonus = 0.3 * (1 - trial.uncertainty_score)
        
        trial_fitness = success_bonus + speed_bonus + warning_bonus + confidence_bonus
        
        # Moving average (80% alt, 20% neu)
        genome.fitness_score = 0.8 * genome.fitness_score + 0.2 * trial_fitness
        
        # Speichere updated Genome
        genome_file = self.genomes_path / f"{agent_id}.json"
        with open(genome_file, 'w') as f:
            json.dump(asdict(genome), f, indent=2)
    
    def evolve_agent(self, agent_id: str, mutation_strategy: str = "auto") -> Optional[AgentGenome]:
        """
        Evolviert einen Agent basierend auf seinen Trials
        
        Returns:
            Neue Genome-Version oder None wenn nicht genug Daten
        """
        if agent_id not in self.population:
            return None
        
        parent = self.population[agent_id]
        
        # Analysiere vergangene Trials
        agent_trials = [t for t in self.trials_history if t.agent_id == agent_id]
        
        if len(agent_trials) < 2:
            print(f"⚠️  Not enough trials to evolve {agent_id} (need 2+, have {len(agent_trials)})")
            return None
        
        # Entscheide Mutation basierend auf Fehlermustern
        failures = [t for t in agent_trials if not t.success]
        
        if not failures:
            # Agent ist perfekt? Kleine Optimierung
            mutation = ("lower_uncertainty_threshold", parent.uncertainty_threshold * 0.9)
        elif any("structural" in (t.root_cause or "").lower() for t in failures):
            # Strukturelle Probleme → Tieferer Kontext
            mutation = ("deeper_context", None)
        elif any(t.uncertainty_score > 0.5 for t in failures):
            # Zu unsicher → Strengere Validierung
            mutation = ("stricter_validation", min(1.0, parent.validation_strictness + 0.2))
        else:
            # Allgemeine Verbesserung
            mutation = ("better_patterns", None)
        
        # Erzeuge neue Genome
        new_genome = parent.mutate(mutation[0], mutation[1])
        
        print(f"\n🧬 Evolution: {agent_id} → {new_genome.agent_id}")
        print(f"   Mutation: {mutation[0]}")
        print(f"   Parent fitness: {parent.fitness_score:.2f}")
        
        return new_genome
    
    def get_best_agents(self, n: int = 3) -> List[AgentGenome]:
        """Gibt die fittesten Agenten zurück"""
        sorted_agents = sorted(
            self.population.values(),
            key=lambda g: g.fitness_score,
            reverse=True
        )
        return sorted_agents[:n]
    
    def generate_learning_report(self) -> Dict[str, Any]:
        """Generiert Report über Evolution & Learnings"""
        all_trials = self.trials_history
        
        if not all_trials:
            return {"status": "no_data"}
        
        successes = len([t for t in all_trials if t.success])
        failures = len([t for t in all_trials if not t.success])
        
        # Aggregiere Fehlerursachen
        root_causes = {}
        for t in all_trials:
            if t.root_cause:
                category = t.root_cause.split(":")[0]
                root_causes[category] = root_causes.get(category, 0) + 1
        
        # Beste Agenten
        best = self.get_best_agents(3)
        
        return {
            "status": "active",
            "total_trials": len(all_trials),
            "success_rate": successes / len(all_trials),
            "failure_categories": root_causes,
            "population_size": len(self.population),
            "best_agents": [
                {
                    "id": a.agent_id,
                    "fitness": a.fitness_score,
                    "version": a.version,
                    "mutations": a.mutations
                }
                for a in best
            ],
            "evolution_velocity": len([g for g in self.population.values() if g.version > 1.0]) / len(self.population) if self.population else 0
        }
    
    def _load_population(self):
        """Lade existierende Population"""
        for genome_file in self.genomes_path.glob("*.json"):
            with open(genome_file, 'r') as f:
                data = json.load(f)
                genome = AgentGenome(**data)
                self.population[genome.agent_id] = genome

    def _load_trials(self):
        """Lade persistierte Trials für fortlaufendes Lernen."""
        for trial_file in sorted(self.trials_path.glob("*.json")):
            try:
                with open(trial_file, 'r') as f:
                    data = json.load(f)
                self.trials_history.append(EvolutionTrial(**data))
            except (OSError, json.JSONDecodeError, TypeError):
                continue


# ─── Convenience Functions ─────────────────────────────────────────────────

async def run_evolution_cycle(lab: EvolutionaryAgentLab, agent_id: str, task_func: Callable):
    """
    Führt einen vollständigen Evolution-Zyklus durch:
    1. Teste Agent
    2. Analysiere Ergebnis
    3. Wenn schlecht: Evolviere Agent
    4. Wiederhole mit neuer Version
    """
    print(f"\n{'='*60}")
    print(f"🧬 EVOLUTION CYCLE: {agent_id}")
    print(f"{'='*60}")
    
    # Trial 1: Teste aktuellen Agent
    trial1 = await lab.run_evolution_trial(
        agent_id=agent_id,
        task_func=task_func,
        task_description="ui_integration:discovery_tab"
    )
    
    if trial1.success and trial1.uncertainty_score < 0.3:
        print(f"✅ Agent {agent_id} is already excellent!")
        return lab.population[agent_id]
    
    # Nicht gut genug → Evolviere
    print(f"\n🔄 Agent underperforming, evolving...")
    
    new_genome = lab.evolve_agent(agent_id)
    if not new_genome:
        print(f"⚠️  Could not evolve {agent_id}")
        return None
    
    # Hier würden wir den neuen Agent-Code generieren
    # (Vereinfacht: wir registrieren nur das neue Genome)
    lab.register_agent(new_genome, "# evolved code would be here")
    
    print(f"✨ New version created: {new_genome.agent_id}")
    print(f"   Fitness target: >{lab.population[agent_id].fitness_score:.2f}")
    
    return new_genome


if __name__ == "__main__":
    # Demo: Starte Evolutionäres Lab
    lab = EvolutionaryAgentLab()
    
    # Erstelle ersten UI Agent
    genome_v1 = AgentGenome(
        agent_id="ui_specialist_v1.0",
        parent_id=None,
        version=1.0,
        validation_strictness=0.5,
        uncertainty_threshold=0.5,
        context_awareness_level=1,
        pattern_matching_depth=1,
        created_at=datetime.now().isoformat(),
        mutations=[],
        fitness_score=0.0
    )
    
    # Lade Code aus bestehender Datei
    code = Path("swarm/agents/ui_integration_agent.py").read_text()
    lab.register_agent(genome_v1, code)
    
    print("\n🧬 Evolutionary Lab initialized!")
    print("Ready to evolve agents...")
