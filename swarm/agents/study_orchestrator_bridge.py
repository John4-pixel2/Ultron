#!/usr/bin/env python3
"""
🔗 Study Engine Orchestrator Integration
Connects Enhanced Study Engine to the Self-Improving Swarm

Integration Points:
- Auto-trigger study cycles after improvement cycles
- Use study results to inform agent selection
- Skill-based task routing
- Confidence-aware task assignment
"""

import logging
import asyncio
import json
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional, Union
import sys

# Setup logging before other imports
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(),  # Console output
        logging.FileHandler('study_orchestrator.log'),  # File output for audit
    ]
)
logger = logging.getLogger(__name__)

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from swarm.agents.enhanced_study_engine import (
    EnhancedStudyEngine, run_enhanced_study, get_skill_report
)
from swarm.agents.study_engine import CurriculumModule


# --- Configuration Constants ---
DEFAULT_STUDY_INTERVAL_CYCLES = 3
MIN_CONFIDENCE_FOR_READY = 0.7
MIN_CONFIDENCE_FOR_SUPERVISION = 0.5
MIN_CONFIDENCE_FOR_TASK_SELECTION = 0.6
MASTERY_BOOST_SCORE = 0.1
LEARNING_MODULE_DURATION_MINUTES = 20
class StudyOrchestratorBridge:
    """
    🌉 Bridge between Swarm Orchestrator and Enhanced Study Engine
    
    Enables:
    - Automatic study cycles after improvement cycles
    - Skill-based agent selection for tasks
    - Learning-aware task routing
    - Continuous skill improvement feedback loop
    """
    
    def __init__(self, workspace_path: Union[str, Path]):
        """
        Initialize the StudyOrchestratorBridge.
        
        Args:
            workspace_path: Path to the workspace directory (str or Path)
            
        Raises:
            ValueError: If workspace_path is invalid
            FileNotFoundError: If workspace directory doesn't exist
        """
        # Robust path handling
        if workspace_path is None:
            raise ValueError("workspace_path cannot be None")
        
        self.workspace = Path(workspace_path).resolve()
        
        # Validate workspace exists and is a directory
        if not self.workspace.exists():
            logger.error(f"Workspace path does not exist: {self.workspace}")
            raise FileNotFoundError(f"Workspace path does not exist: {self.workspace}")
        
        if not self.workspace.is_dir():
            logger.error(f"Workspace path is not a directory: {self.workspace}")
            raise NotADirectoryError(f"Workspace path is not a directory: {self.workspace}")
        
        logger.info(f"Initializing StudyOrchestratorBridge for workspace: {self.workspace}")
        
        try:
            self.study_engine = EnhancedStudyEngine(self.workspace)
            logger.info("StudyEngine initialized successfully")
        except Exception as e:
            logger.error(f"Failed to initialize StudyEngine: {e}")
            raise RuntimeError(f"Failed to initialize StudyEngine: {e}") from e
        
        # Integration state
        self.last_study_cycle: Optional[datetime] = None
        self.study_after_every_n_cycles: int = DEFAULT_STUDY_INTERVAL_CYCLES
        self.cycle_counter: int = 0
        
        # Integration logs
        self.integration_log: List[Dict] = []
        
        logger.info(f"StudyOrchestratorBridge initialized. Will study every {self.study_after_every_n_cycles} cycles")
    
    async def on_improvement_cycle_complete(
        self,
        cycle_result: Dict[str, Any],
        force_study: bool = False,
    ) -> Optional[Dict[str, Any]]:
        """
        🔄 Called after each improvement cycle completes
        
        Decides whether to trigger a study cycle based on:
        - Cycle count (every N cycles)
        - Improvements made (if low, study more)
        - Force flag (manual trigger)
        """
        self.cycle_counter += 1
        
        # Prevent overflow
        if self.cycle_counter > MAX_CYCLE_COUNTER:
            logger.warning(f"Cycle counter overflow prevention: resetting from {self.cycle_counter}")
            self.cycle_counter = 1
        
        # Decide if we should study
        should_study = force_study or self._should_trigger_study(cycle_result)
        
        if not should_study:
            logger.info(f"Study: Skipping cycle {self.cycle_counter} (next in {self.study_after_every_n_cycles - (self.cycle_counter % self.study_after_every_n_cycles)})")
            return None
        
        logger.info("=" * 70)
        logger.info("🔗 ORCHESTRATOR → STUDY ENGINE: Triggering Learning Cycle")
        logger.info("=" * 70)
        
        # Determine which agents need study based on cycle results
        agents_to_train = self._determine_agents_to_train(cycle_result)
        
        # Run enhanced study cycle
        study_result = await self.study_engine.run_enhanced_study_cycle(
            target_agents=agents_to_train,
            enable_multi_agent=True,
        )
        
        self.last_study_cycle = datetime.now()
        
        # Log integration
        log_entry = {
            "timestamp": datetime.now().isoformat(),
            "cycle_number": self.cycle_counter,
            "improvement_result": cycle_result,
            "study_result": study_result,
            "agents_trained": agents_to_train,
        }
        self.integration_log.append(log_entry)
        
        # Provide feedback to orchestrator
        feedback = self._generate_orchestrator_feedback(study_result)
        
        logger.info("=" * 70)
        logger.info(f"✅ Study Cycle Integrated with Swarm")
        logger.info(f"🎯 Feedback: {feedback['recommendation']}")
        logger.info("=" * 70)
        
        return {
            "study_completed": True,
            "study_result": study_result,
            "feedback": feedback,
            "agents_ready": feedback.get("agents_ready", []),
        }
    
    def _should_trigger_study(self, cycle_result: Dict) -> bool:
        """
        Determine if study cycle should be triggered based on clear criteria.
        
        Study is triggered when ANY of these conditions are met:
        1. Periodic trigger: Every N cycles (except cycle 0)
        2. Low improvements: No improvements were made (agents need learning)
        3. Error condition: Errors or failed stages occurred (skill gaps detected)
        
        Args:
            cycle_result: Dictionary containing cycle results
            
        Returns:
            bool: True if study should be triggered
        """
        # Condition 1: Periodic trigger (every N cycles, but not on cycle 0)
        is_periodic = (
            self.cycle_counter % self.study_after_every_n_cycles == 0 
            and self.cycle_counter > 0
        )
        
        # Condition 2: Low improvements trigger
        improvements = cycle_result.get("improvements_made", 0)
        is_low_improvements = improvements == 0
        
        # Condition 3: Error condition trigger
        has_errors = bool(cycle_result.get("errors"))
        has_failed_stages = bool(cycle_result.get("failed_stages"))
        is_error_condition = has_errors or has_failed_stages
        
        # Log decision factors
        logger.debug(
            f"Study trigger check: periodic={is_periodic}, "
            f"low_improvements={is_low_improvements}, "
            f"error_condition={is_error_condition} "
            f"(improvements={improvements}, errors={has_errors}, failed={has_failed_stages})"
        )
        
        # Trigger if any condition is met
        should_trigger = is_periodic or is_low_improvements or is_error_condition
        
        if should_trigger:
            reason = []
            if is_periodic:
                reason.append(f"periodic (cycle {self.cycle_counter})")
            if is_low_improvements:
                reason.append(f"low improvements ({improvements})")
            if is_error_condition:
                reason.append("errors detected")
            logger.info(f"Study trigger activated: {', '.join(reason)}")
        
        return should_trigger
    
    def _determine_agents_to_train(self, cycle_result: Dict) -> List[str]:
        """Determine which agents need training based on cycle results"""
        agents = ["swarm"]  # Always train swarm
        
        # Add agents based on what happened in the cycle
        executed_by = cycle_result.get("executed_by", [])
        if executed_by and isinstance(executed_by, list):
            agents.extend(executed_by)
        
        # Add agents with errors
        error_agents = cycle_result.get("error_agents", [])
        if error_agents and isinstance(error_agents, list):
            agents.extend(error_agents)
        
        # Deduplicate and filter invalid entries
        valid_agents = [a for a in agents if isinstance(a, str) and a.strip()]
        return list(set(valid_agents))
    
    def _generate_orchestrator_feedback(self, study_result: Dict) -> Dict[str, Any]:
        """Generate actionable feedback for the orchestrator"""
        leaderboard = study_result.get("skill_leaderboard", [])
        collective = study_result.get("collective_intelligence", {})
        
        feedback = {
            "recommendation": "continue",
            "reason": "Study cycle completed successfully",
            "agents_ready": [],
            "agents_need_training": [],
            "collective_readiness": 0.0,
        }
        
        # Analyze agent readiness
        for entry in leaderboard:
            agent = entry.get("agent")
            confidence = entry.get("overall_confidence", 0)
            
            if confidence >= MIN_CONFIDENCE_FOR_READY:
                feedback["agents_ready"].append(agent)
            else:
                feedback["agents_need_training"].append({
                    "agent": agent,
                    "confidence": confidence,
                    "needed": MIN_CONFIDENCE_FOR_READY - confidence,
                })
        
        # Calculate collective readiness
        ci_score = collective.get("collective_intelligence_score", 0) if collective else 0
        feedback["collective_readiness"] = ci_score
        
        # Make recommendation
        if ci_score >= MIN_CONFIDENCE_FOR_READY:
            feedback["recommendation"] = "proceed_full_autonomy"
        elif ci_score >= MIN_CONFIDENCE_FOR_SUPERVISION:
            feedback["recommendation"] = "proceed_with_supervision"
        else:
            feedback["recommendation"] = "pause_for_training"
            feedback["reason"] = f"Collective intelligence score too low ({ci_score:.1%})"
        
        return feedback
    
    def _persist_integration_log(self):
        """Persist integration log to disk for audit and recovery"""
        try:
            log_path = self.workspace / ".knowledge" / "study_integration_log.json"
            log_path.parent.mkdir(parents=True, exist_ok=True)
            
            with open(log_path, 'w') as f:
                json.dump(self.integration_log, f, indent=2, default=str)
                
            logger.debug(f"Integration log persisted to {log_path}")
        except Exception as e:
            logger.error(f"Failed to persist integration log: {e}")
    
    def get_status(self) -> Dict[str, Any]:
        """Get current bridge status for monitoring"""
        return {
            "workspace": str(self.workspace),
            "cycle_counter": self.cycle_counter,
            "study_interval": self.study_after_every_n_cycles,
            "last_study_cycle": self.last_study_cycle.isoformat() if self.last_study_cycle else None,
            "integration_log_size": len(self.integration_log),
            "target_agents": self.study_engine.target_agents,
        }
    
    def get_best_agent_for_task(
        self,
        task_type: str,
        required_skills: List[str], # Consider making this Optional and using agent's known skills
        min_confidence: float = MIN_CONFIDENCE_FOR_TASK_SELECTION,
    ) -> Optional[str]:
        """
        🎯 Skill-based agent selection for tasks
        
        Selects the best agent based on:
        - Required skills for the task
        - Agent confidence in those skills
        - Historical success rates
        """
        best_agent = None
        best_score = 0.0
        
        for agent_handle in self.study_engine.target_agents:
            profile = self.study_engine.skill_gainer.get_or_create_profile(agent_handle)
            
            # Calculate skill match score
            skill_scores = []
            for skill in required_skills:
                if skill in profile.skills:
                    skill_scores.append(profile.skills[skill].confidence)
                else:
                    skill_scores.append(0.0)
            
            avg_skill = sum(skill_scores) / max(len(skill_scores), 1)
            
            # Boost for mastered skills
            mastered_count = sum(
                1 for s in required_skills
                if s in profile.skills and profile.skills[s].level.value == "mastered"
            )
            mastery_boost = mastered_count * MASTERY_BOOST_SCORE
            
            total_score = avg_skill + mastery_boost
            
            if total_score >= min_confidence and total_score > best_score: # Ensure min_confidence is met
                best_score = total_score
                best_agent = agent_handle
        
        return best_agent
    
    def generate_learning_plan(
        self,
        agent_handle: str,
        target_skills: List[str],
    ) -> Dict[str, Any]:
        """
        📋 Generate personalized learning plan for an agent
        
        Creates a curriculum focused on specific skill gaps
        """
        profile = self.study_engine.skill_gainer.get_or_create_profile(agent_handle)
        
        plan = {
            "agent": agent_handle,
            "current_confidence": profile.get_overall_confidence(),
            "target_skills": target_skills,
            "modules": [],
            "estimated_duration_minutes": 0,
        }
        
        for skill in target_skills:
            current = profile.skills.get(skill)
            current_confidence = current.confidence if current else 0.0
            
            if current_confidence < MIN_CONFIDENCE_FOR_READY: # Target MIN_CONFIDENCE_FOR_READY for training
                # Generate module for this skill
                module = {
                    "skill": skill,
                    "current_confidence": current_confidence,
                    "target_confidence": MIN_CONFIDENCE_FOR_READY + 0.1, # Slightly above ready for buffer
                    "status": "needed",
                    "estimated_minutes": LEARNING_MODULE_DURATION_MINUTES,
                }
                plan["modules"].append(module)
                plan["estimated_duration_minutes"] += LEARNING_MODULE_DURATION_MINUTES
        
        return plan


class SelfImprovingSwarmWithStudy:
    """
    🐝 Self-Improving Swarm + Study Engine Integration
    
    This is the enhanced Self-ImprovingSwarm that includes:
    - Automatic study cycles
    - Skill-based task routing
    - Continuous learning feedback
    """
    
    def __init__(self, workspace_path: Optional[Path] = None):
        self.workspace = workspace_path or Path.cwd()
        self.study_bridge = StudyOrchestratorBridge(self.workspace)
        
        # Import and create base swarm
        try:
            from swarm.orchestrator import SelfImprovingSwarm
            self.base_swarm = SelfImprovingSwarm(self.workspace)
        except ImportError:
            self.base_swarm = None
    
    async def run_improvement_cycle_with_study(
        self,
        time_window_hours: int = 24,
        max_improvements: int = 3,
    ) -> Dict[str, Any]:
        """
        🍷 Run improvement cycle + automatic study integration
        
        This is the enhanced cycle that:
        1. Runs normal improvement cycle
        2. Triggers study cycle when needed
        3. Updates agent skills
        4. Provides learning-based recommendations
        """
        # Run base improvement cycle
        if self.base_swarm:
            logger.info("\n🔧 Running Base Improvement Cycle...")
            improvement_result = await self.base_swarm.run_improvement_cycle(
                time_window_hours, max_improvements
            )
        else:
            # Simulate result if swarm not available
            improvement_result = {
                "improvements_made": 2,
                "status": "completed",
            }
        
        # Integrate with study engine
        study_integration = await self.study_bridge.on_improvement_cycle_complete(
            improvement_result
        )
        
        return {
            "improvement": improvement_result,
            "study": study_integration,
            "integrated": study_integration is not None,
        }
    
    async def get_enhanced_status(self) -> Dict[str, Any]:
        """Get enhanced status with skill information"""
        base_status = {}
        if self.base_swarm:
            base_status = await self.base_swarm.get_status()
        
        study_status = self.study_bridge.study_engine.get_system_wide_report()
        
        return {
            **base_status,
            "study_integration": {
                "study_cycles_completed": len(self.study_bridge.integration_log),
                "last_study": self.study_bridge.last_study_cycle.isoformat() if self.study_bridge.last_study_cycle else None,
                "collective_intelligence": study_status.get("collective_intelligence", {}),
                "leaderboard": study_status.get("leaderboard", [])[:5],
            }
        }


# Convenience function for quick usage
async def run_swarm_with_study(
    workspace_path: Optional[Path] = None,
    enable_study: bool = True,
) -> Dict[str, Any]:
    """
    🍷 Quick entry: Run Self-Improving Swarm with Study Engine
    
    Example:
        result = await run_swarm_with_study(Path("."))
        print(f"Improvements: {result['improvement']['improvements_made']}")
        print(f"Study Cycle: {result['integrated']}")
    """
    swarm = SelfImprovingSwarmWithStudy(workspace_path)
    
    if enable_study:
        return await swarm.run_improvement_cycle_with_study()
    else:
        # Just run base cycle
        return {
            "improvement": await swarm.base_swarm.run_improvement_cycle() if swarm.base_swarm else {},
            "study": None,
            "integrated": False,
        }


if __name__ == "__main__":
    async def demo():
        logger.info("\n" + "="*70)
        logger.info("🔗 Study Engine Orchestrator Integration Demo")
        logger.info("="*70)
        
        try:
            bridge = StudyOrchestratorBridge(Path.cwd())
            logger.info("Bridge initialized successfully")
        except Exception as e:
            logger.error(f"Failed to initialize bridge: {e}")
            return
        
        # Simulate an improvement cycle result
        cycle_result = {
            "improvements_made": 2,
            "opportunities_found": 5,
            "executed_by": ["executor", "validator"],
            "status": "completed",
        }
        
        # Test integration
        try:
            result = await bridge.on_improvement_cycle_complete(
                cycle_result=cycle_result,
                force_study=True,
            )
            
            if result:
                logger.info("📊 Integration Result:")
                logger.info(f"   Study Completed: {result['study_completed']}")
                logger.info(f"   Feedback: {result['feedback']['recommendation']}")
                logger.info(f"   Agents Ready: {len(result['agents_ready'])}")
        except Exception as e:
            logger.error(f"Demo integration failed: {e}")
        
        # Test agent selection
        logger.info("🎯 Testing Skill-Based Agent Selection:")
        try:
            best_agent = bridge.get_best_agent_for_task(
                task_type="error_handling",
                required_skills=["error_handling", "debugging"],
            )
            logger.info(f"   Best agent for error handling: {best_agent}")
        except Exception as e:
            logger.error(f"Agent selection failed: {e}")
        
        # Show enhanced status
        logger.info("📊 Bridge Status:")
        status = bridge.get_status()
        logger.info(f"   Cycles: {status['cycle_counter']}")
        logger.info(f"   Study every {status['study_interval']} cycles")
    
    asyncio.run(demo())
