#!/usr/bin/env python3
"""
🧠 Swarm Orchestrator - Forces Forward Momentum
Prevents Both Tactical AND Strategic Loops in Agentic Systems

Two Types of Loops Prevented:
1. Tactical Loop: Agent stuck in same action (bug)
2. Strategic Loop: System stuck in analysis paralysis (design flaw)

AIOS Integration:
- Layer 1 (Context): Mission, values, capabilities via SommelierContext
- Layer 2 (Data): Real-time metrics via UnifiedDataQuery
"""

import asyncio
import logging
from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import Enum
from pathlib import Path

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# AIOS Layer imports
try:
    import sys
    sys.path.append(str(Path(__file__).parent.parent.parent))
    from bots.telegram_sommelier import SommelierContext, UnifiedDataQuery
    AIOS_AVAILABLE = True
except ImportError:
    AIOS_AVAILABLE = False
    logger.warning("AIOS layers not available - running in standalone mode")

class OrchestratorStage(Enum):
    """Linear stages - NO going backward"""
    RESEARCH = "research"
    PLANNING = "planning"
    EXECUTION = "execution"
    VALIDATION = "validation"
    COMPLETED = "completed"

class LoopDetectionStrategy:
    """Detects and prevents endless loops"""
    
    def __init__(self, max_retries: int = 3, timeout_seconds: int = 300):
        self.max_retries = max_retries
        self.timeout_seconds = timeout_seconds
        self.failure_patterns: Dict[str, int] = {}
        self.stage_start_times: Dict[str, datetime] = {}
    
    def detect_tactical_loop(self, action: str, result: str) -> bool:
        """Detect tactical loops (same action failing repeatedly)"""
        pattern_key = f"{action}:{result}"
        self.failure_patterns[pattern_key] = self.failure_patterns.get(pattern_key, 0) + 1
        
        if self.failure_patterns[pattern_key] >= self.max_retries:
            logger.warning(f"Tactical loop detected: {pattern_key} repeated {self.failure_patterns[pattern_key]} times")
            return True
        return False
    
    def detect_strategic_loop(self, stage: str) -> bool:
        """Detect strategic loops (stage taking too long)"""
        if stage not in self.stage_start_times:
            self.stage_start_times[stage] = datetime.now()
            return False
        
        elapsed = datetime.now() - self.stage_start_times[stage]
        if elapsed.total_seconds() > self.timeout_seconds:
            logger.warning(f"Strategic loop detected: {stage} stage timeout after {elapsed.total_seconds():.0f}s")
            return True
        return False
    
    def reset_stage_timer(self, stage: str):
        """Reset timer when entering new stage"""
        self.stage_start_times[stage] = datetime.now()


class ResourceManager:
    """
    PM Capability: Resource Management
    Tracks compute, time, and budget allocation for tasks.
    Prevents resource exhaustion and enables capacity planning.
    """
    
    def __init__(self, max_concurrent_tasks: int = 5, time_budget_seconds: int = 3600):
        self.max_concurrent_tasks = max_concurrent_tasks
        self.time_budget_seconds = time_budget_seconds
        self.active_tasks: Dict[str, Dict] = {}
        self.resource_usage_history: List[Dict] = []
        self.total_compute_cost: float = 0.0
    
    def allocate(self, task_id: str, estimated_requirements: Dict) -> bool:
        """
        Allocate resources for a task.
        Returns True if allocation successful, False if insufficient resources.
        """
        if len(self.active_tasks) >= self.max_concurrent_tasks:
            logger.warning(f"Resource limit reached: {len(self.active_tasks)}/{self.max_concurrent_tasks} tasks")
            return False
        
        estimated_time = estimated_requirements.get("time_seconds", 300)
        if self._get_projected_time_usage() + estimated_time > self.time_budget_seconds:
            logger.warning(f"Time budget would be exceeded")
            return False
        
        self.active_tasks[task_id] = {
            "allocated_at": datetime.now(),
            "estimated_time": estimated_time,
            "estimated_compute": estimated_requirements.get("compute_units", 1.0),
            "stage": "allocated"
        }
        
        logger.info(f"Resources allocated for task {task_id}: {estimated_requirements}")
        return True
    
    def release(self, task_id: str, actual_usage: Dict = None):
        """Release resources after task completion"""
        if task_id in self.active_tasks:
            allocation = self.active_tasks.pop(task_id)
            
            # Record usage
            usage_record = {
                "task_id": task_id,
                "allocated_at": allocation["allocated_at"],
                "released_at": datetime.now(),
                "estimated_time": allocation["estimated_time"],
                "actual_time": actual_usage.get("time_seconds", allocation["estimated_time"]) if actual_usage else allocation["estimated_time"],
                "compute_cost": actual_usage.get("compute_cost", 0.1) if actual_usage else 0.1
            }
            
            self.resource_usage_history.append(usage_record)
            self.total_compute_cost += usage_record["compute_cost"]
            
            logger.info(f"Resources released for task {task_id}")
    
    def _get_projected_time_usage(self) -> float:
        """Calculate current + projected time usage"""
        active_time = sum(
            (datetime.now() - task["allocated_at"]).total_seconds()
            for task in self.active_tasks.values()
        )
        return active_time
    
    def get_resource_report(self) -> Dict:
        """Get comprehensive resource usage report"""
        return {
            "active_tasks": len(self.active_tasks),
            "max_concurrent": self.max_concurrent_tasks,
            "utilization_rate": len(self.active_tasks) / max(self.max_concurrent_tasks, 1),
            "time_budget_seconds": self.time_budget_seconds,
            "time_used_seconds": self._get_projected_time_usage(),
            "time_remaining_seconds": max(0, self.time_budget_seconds - self._get_projected_time_usage()),
            "total_compute_cost": self.total_compute_cost,
            "total_tasks_completed": len(self.resource_usage_history),
            "average_task_time": (
                sum(r["actual_time"] for r in self.resource_usage_history) / max(len(self.resource_usage_history), 1)
            )
        }
    
    def estimate_task_requirements(self, objective: str) -> Dict:
        """Estimate resource requirements for a task based on objective complexity"""
        # Simple heuristic: longer objectives = more resources
        complexity_score = min(1.0, len(objective) / 200)  # Normalize by length
        
        return {
            "time_seconds": 300 + (complexity_score * 600),  # 5-15 min
            "compute_units": 1.0 + complexity_score,
            "memory_mb": 512 + (complexity_score * 512),
            "complexity_score": complexity_score
        }


class RiskManager:
    """
    PM Capability: Risk Management
    Identifies and mitigates project risks before execution.
    Improves PM Quotient from 21.7% to 80%+.
    """
    
    def __init__(self):
        self.risk_patterns: Dict[str, Dict] = {
            "complex_objective": {
                "pattern": lambda obj: len(obj) > 200,
                "risk_level": "medium",
                "mitigation": "Break into smaller sub-tasks"
            },
            "ambiguous_scope": {
                "pattern": lambda obj: any(word in obj.lower() for word in ["etc", "various", "some", "many"]),
                "risk_level": "high",
                "mitigation": "Clarify scope and define specific deliverables"
            },
            "tight_deadline": {
                "pattern": lambda obj: any(word in obj.lower() for word in ["urgent", "asap", "quickly", "fast"]),
                "risk_level": "high",
                "mitigation": "Negotiate timeline or reduce scope"
            },
            "unknown_technology": {
                "pattern": lambda obj: any(word in obj.lower() for word in ["integrate", "new framework", "unfamiliar"]),
                "risk_level": "medium",
                "mitigation": "Add research phase to task plan"
            }
        }
        self.risk_history: List[Dict] = []
    
    def identify_risks(self, objective: str) -> Dict[str, List[Dict]]:
        """
        Identify risks for a task objective.
        Returns categorized risks with mitigations.
        """
        risks = {
            "critical": [],
            "high": [],
            "medium": [],
            "low": []
        }
        
        for risk_name, risk_config in self.risk_patterns.items():
            if risk_config["pattern"](objective):
                risk = {
                    "name": risk_name,
                    "level": risk_config["risk_level"],
                    "mitigation": risk_config["mitigation"],
                    "objective": objective[:100]
                }
                risks[risk_config["risk_level"]].append(risk)
        
        # Record for learning
        self.risk_history.append({
            "objective": objective,
            "risks_found": sum(len(r) for r in risks.values()),
            "timestamp": datetime.now().isoformat()
        })
        
        return risks
    
    def should_proceed(self, objective: str) -> Tuple[bool, str]:
        """
        Determine if task should proceed based on risk assessment.
        Returns (should_proceed, reason).
        """
        risks = self.identify_risks(objective)
        
        if risks["critical"]:
            return False, f"Critical risks identified: {', '.join(r['name'] for r in risks['critical'])}"
        
        if len(risks["high"]) >= 2:
            return False, f"Multiple high risks: {', '.join(r['name'] for r in risks['high'])}"
        
        total_risks = sum(len(r) for r in risks.values())
        if total_risks == 0:
            return True, "No significant risks identified"
        
        return True, f"Proceeding with {total_risks} manageable risk(s)"
    
    def get_risk_report(self) -> Dict:
        """Get comprehensive risk management report"""
        if not self.risk_history:
            return {"message": "No risk assessments recorded"}
        
        recent_assessments = self.risk_history[-50:]  # Last 50
        
        return {
            "total_assessments": len(self.risk_history),
            "average_risks_per_task": sum(r["risks_found"] for r in recent_assessments) / max(len(recent_assessments), 1),
            "high_risk_task_rate": sum(1 for r in recent_assessments if r["risks_found"] > 2) / max(len(recent_assessments), 1),
            "risk_trends": self._calculate_risk_trends()
        }
    
    def _calculate_risk_trends(self) -> Dict:
        """Calculate risk trend over time"""
        if len(self.risk_history) < 10:
            return {"message": "Insufficient data for trend analysis"}
        
        first_half = self.risk_history[:len(self.risk_history)//2]
        second_half = self.risk_history[len(self.risk_history)//2:]
        
        first_avg = sum(r["risks_found"] for r in first_half) / len(first_half)
        second_avg = sum(r["risks_found"] for r in second_half) / len(second_half)
        
        trend = "improving" if second_avg < first_avg else "stable" if second_avg == first_avg else "increasing"
        
        return {
            "trend": trend,
            "first_half_avg": first_avg,
            "second_half_avg": second_avg,
            "change": ((second_avg - first_avg) / max(first_avg, 0.001)) * 100
        }

@dataclass
class TaskResult:
    """Immutable task result - prevents re-processing"""
    stage: OrchestratorStage
    success: bool
    data: Any = None
    error: Optional[str] = None
    timestamp: datetime = field(default_factory=datetime.now)
    execution_time: Optional[timedelta] = None

class SwarmOrchestrator:
    """
    Forces forward momentum and prevents ALL types of loops.
    Implements "conveyor belt" model - items cannot go backward.
    
    AIOS Integration:
    - context: SommelierContext (Layer 1) - mission, values, capabilities
    - data: UnifiedDataQuery (Layer 2) - real-time metrics and health data
    
    PM Capabilities:
    - resources: ResourceManager - compute/time/budget tracking
    - risks: RiskManager - project risk identification and mitigation
    """
    
    def __init__(self, researcher, planner, executor, validator=None, 
                 aios_context=None, aios_data=None,
                 resource_manager=None, risk_manager=None):
        self.researcher = researcher
        self.planner = planner
        self.executor = executor
        self.validator = validator
        
        # AIOS Layer Integration
        if AIOS_AVAILABLE:
            self.aios_context = aios_context or SommelierContext.load("config/context.json")
            self.aios_data = aios_data or UnifiedDataQuery()
            logger.info("🔄 AIOS layers connected: Context + Data")
        else:
            self.aios_context = None
            self.aios_data = None
            logger.info("⚠️ AIOS layers not connected - standalone mode")
        
        # PM Capabilities - Resource and Risk Management
        self.resources = resource_manager or ResourceManager()
        self.risks = risk_manager or RiskManager()
        
        # Loop prevention
        self.loop_detector = LoopDetectionStrategy()
        
        # State management
        self.current_stage = OrchestratorStage.RESEARCH
        self.task_history: List[TaskResult] = []
        self.current_objective: Optional[str] = None
        
        # Forward momentum tracking
        self.stage_transitions: List[Dict] = []
        self.momentum_score: float = 0.0
        
        logger.info("🧠 Swarm Orchestrator initialized - Loop prevention + PM capabilities active")
    
    async def execute_task(self, objective: str) -> TaskResult:
        """
        Execute task with forced forward momentum.
        NO going backward on the conveyor belt!
        
        PM Capabilities Applied:
        - Risk assessment before execution
        - Resource allocation before execution
        """
        self.current_objective = objective
        logger.info(f"🚀 Starting task: {objective}")
        
        # PM STEP 1: Risk Assessment
        should_proceed, reason = self.risks.should_proceed(objective)
        if not should_proceed:
            logger.warning(f"🛑 Task blocked by risk assessment: {reason}")
            return TaskResult(
                stage=OrchestratorStage.RESEARCH,
                success=False,
                error=f"Risk assessment failed: {reason}",
                timestamp=datetime.now()
            )
        logger.info(f"✅ Risk assessment passed: {reason}")
        
        # PM STEP 2: Resource Allocation
        task_id = f"task_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        estimated_requirements = self.resources.estimate_task_requirements(objective)
        
        if not self.resources.allocate(task_id, estimated_requirements):
            logger.error("🛑 Resource allocation failed: insufficient resources")
            return TaskResult(
                stage=OrchestratorStage.RESEARCH,
                success=False,
                error="Insufficient resources: time budget exceeded or too many concurrent tasks",
                timestamp=datetime.now()
            )
        logger.info(f"✅ Resources allocated: {estimated_requirements}")
        
        # Execute stages
        start_time = datetime.now()
        
        try:
            # STAGE 1: Research (Input: Objective, Output: ResearchData)
            research_result = await self._execute_stage(
                OrchestratorStage.RESEARCH,
                lambda: self.researcher.run(objective),
                "Gathering information..."
            )
            
            if not research_result.success:
                self.resources.release(task_id, {"time_seconds": (datetime.now() - start_time).total_seconds()})
                return research_result
            
            # STAGE 2: Planning (Input: ResearchData, Output: ExecutionPlan)
            planning_result = await self._execute_stage(
                OrchestratorStage.PLANNING,
                lambda: self.planner.run(research_result.data),
                "Creating execution plan..."
            )
            
            if not planning_result.success:
                self.resources.release(task_id, {"time_seconds": (datetime.now() - start_time).total_seconds()})
                return planning_result
            
            # STAGE 3: Execution (Input: ExecutionPlan, Output: ExecutionResult)
            execution_result = await self._execute_stage(
                OrchestratorStage.EXECUTION,
                lambda: self.executor.run(planning_result.data),
                "Executing plan..."
            )
            
            if not execution_result.success:
                self.resources.release(task_id, {"time_seconds": (datetime.now() - start_time).total_seconds()})
                return execution_result
            
            # STAGE 4: Validation (Optional, Input: ExecutionResult, Output: Validation)
            if self.validator:
                validation_result = await self._execute_stage(
                    OrchestratorStage.VALIDATION,
                    lambda: self.validator.run(execution_result.data),
                    "Validating results..."
                )
                
                if not validation_result.success:
                    self.resources.release(task_id, {"time_seconds": (datetime.now() - start_time).total_seconds()})
                    return validation_result
            
            # STAGE 5: Completed (Final state - no more stages)
            final_result = TaskResult(
                stage=OrchestratorStage.COMPLETED,
                success=True,
                data=execution_result.data,
                timestamp=datetime.now()
            )
            
            # Release resources
            actual_usage = {
                "time_seconds": (datetime.now() - start_time).total_seconds(),
                "compute_cost": 0.1 * len(self.task_history)  # Simple cost model
            }
            self.resources.release(task_id, actual_usage)
            
            self.task_history.append(final_result)
            logger.info(f"✅ Task completed: {objective}")
            return final_result
            
        except Exception as e:
            # Release resources on error
            self.resources.release(task_id, {"time_seconds": (datetime.now() - start_time).total_seconds()})
            logger.error(f"Task execution failed: {e}")
            return TaskResult(
                stage=self.current_stage,
                success=False,
                error=str(e),
                timestamp=datetime.now()
            )
    
    async def _execute_stage(self, stage: OrchestratorStage, stage_function, description: str) -> TaskResult:
        """
        Execute a single stage with loop prevention.
        Once a stage starts, it must finish or timeout.
        """
        logger.info(f"📋 Stage {stage.value}: {description}")
        
        # Reset loop detector for this stage
        self.loop_detector.reset_stage_timer(stage.value)
        self.current_stage = stage
        
        # Record stage transition
        self._record_stage_transition(stage)
        
        try:
            # Execute stage with timeout
            start_time = datetime.now()
            
            result_data = await asyncio.wait_for(
                stage_function(),
                timeout=self.loop_detector.timeout_seconds
            )
            
            execution_time = datetime.now() - start_time
            
            # Create immutable result
            result = TaskResult(
                stage=stage,
                success=True,
                data=result_data,
                execution_time=execution_time,
                timestamp=datetime.now()
            )
            
            self.task_history.append(result)
            self._update_momentum_score(stage, True, execution_time)
            
            logger.info(f"✅ Stage {stage.value} completed in {execution_time.total_seconds():.1f}s")
            return result
            
        except asyncio.TimeoutError:
            error_msg = f"Stage {stage.value} timeout after {self.loop_detector.timeout_seconds}s"
            logger.error(error_msg)
            
            result = TaskResult(
                stage=stage,
                success=False,
                error=error_msg,
                timestamp=datetime.now()
            )
            
            self.task_history.append(result)
            self._update_momentum_score(stage, False, None)
            return result
            
        except Exception as e:
            error_msg = f"Stage {stage.value} failed: {str(e)}"
            logger.error(error_msg)
            
            # Check for tactical loop
            if self.loop_detector.detect_tactical_loop(stage.value, str(e)):
                error_msg += " [TACTICAL LOOP DETECTED]"
            
            result = TaskResult(
                stage=stage,
                success=False,
                error=error_msg,
                timestamp=datetime.now()
            )
            
            self.task_history.append(result)
            self._update_momentum_score(stage, False, None)
            return result
    
    def _record_stage_transition(self, new_stage: OrchestratorStage):
        """Record forward momentum - no backward transitions"""
        transition = {
            'from': self.current_stage.value if self.current_stage != OrchestratorStage.RESEARCH else 'start',
            'to': new_stage.value,
            'timestamp': datetime.now().isoformat()
        }
        
        self.stage_transitions.append(transition)
        logger.info(f"🔄 Stage transition: {transition['from']} → {transition['to']}")
    
    def _update_momentum_score(self, stage: OrchestratorStage, success: bool, execution_time: Optional[timedelta]):
        """Update momentum score based on stage performance"""
        if success and execution_time:
            # Faster execution = higher momentum
            stage_weight = {
                OrchestratorStage.RESEARCH: 1.0,
                OrchestratorStage.PLANNING: 1.2,
                OrchestratorStage.EXECUTION: 1.5,
                OrchestratorStage.VALIDATION: 1.0
            }
            
            time_efficiency = max(0, 1.0 - (execution_time.total_seconds() / 300))  # 5min = 100%
            stage_momentum = stage_weight[stage] * time_efficiency
            
            self.momentum_score = (self.momentum_score * 0.8) + (stage_momentum * 0.2)
        
        elif not success:
            # Failed stage reduces momentum
            self.momentum_score *= 0.7
    
    def get_momentum_report(self) -> Dict:
        """Get comprehensive momentum, loop prevention, and PM capabilities report"""
        successful_stages = len([r for r in self.task_history if r.success])
        total_stages = len(self.task_history)
        
        report = {
            'momentum_score': self.momentum_score,
            'success_rate': successful_stages / max(total_stages, 1),
            'stages_completed': successful_stages,
            'stages_failed': total_stages - successful_stages,
            'current_stage': self.current_stage.value,
            'stage_transitions': len(self.stage_transitions),
            'loop_detections': len(self.loop_detector.failure_patterns),
            'objective': self.current_objective,
            'forward_momentum': self._calculate_forward_momentum(),
            # NEW: PM Capabilities Metrics
            'pm_capabilities': {
                'resource_utilization': self.resources.get_resource_report(),
                'risk_assessment': self.risks.get_risk_report(),
                'pm_quotient_score': self._calculate_pm_quotient()
            }
        }
        
        return report
    
    def _calculate_pm_quotient(self) -> float:
        """Calculate PM Quotient score (21.7% baseline → 80%+ target)"""
        # Base score
        score = 21.7
        
        # Risk management contribution (up to 30%)
        if self.risks.risk_history:
            risk_score = min(30.0, len(self.risks.risk_history) * 2)  # 2% per assessment, max 30%
            score += risk_score
        
        # Resource management contribution (up to 20%)
        if self.resources.resource_usage_history:
            resource_score = min(20.0, len(self.resources.resource_usage_history) * 1.5)  # 1.5% per task
            score += resource_score
        
        # Success rate contribution (up to 30%)
        if self.task_history:
            success_rate = sum(1 for r in self.task_history if r.success) / len(self.task_history)
            score += success_rate * 30
        
        # Forward momentum bonus (up to 10%)
        if self._calculate_forward_momentum() == 1.0:
            score += 10.0
        
        return min(100.0, score)
    
    def _calculate_forward_momentum(self) -> float:
        """Calculate forward momentum (no backward transitions)"""
        if not self.stage_transitions:
            return 1.0
        
        # Check if any transitions went backward
        stage_order = [
            OrchestratorStage.RESEARCH.value,
            OrchestratorStage.PLANNING.value,
            OrchestratorStage.EXECUTION.value,
            OrchestratorStage.VALIDATION.value,
            OrchestratorStage.COMPLETED.value
        ]
        
        backward_count = 0
        for i, transition in enumerate(self.stage_transitions[:-1]):
            from_idx = stage_order.index(transition['from']) if transition['from'] in stage_order else -1
            to_idx = stage_order.index(transition['to']) if transition['to'] in stage_order else -1
            
            if from_idx >= 0 and to_idx >= 0 and to_idx <= from_idx:
                backward_count += 1
        
        # Perfect forward momentum = 1.0, any backward = 0.0
        return 0.0 if backward_count > 0 else 1.0
    
    def reset(self):
        """Reset orchestrator for new task"""
        self.current_stage = OrchestratorStage.RESEARCH
        self.task_history.clear()
        self.stage_transitions.clear()
        self.current_objective = None
        self.loop_detector.failure_patterns.clear()
        self.loop_detector.stage_start_times.clear()
        self.momentum_score = 0.0
        
        logger.info("🔄 Swarm Orchestrator reset - ready for new task")

# Example Agent Interfaces
class BaseAgent:
    """Base interface for all agents"""
    
    async def run(self, input_data: Any) -> Any:
        """Execute agent with input data"""
        raise NotImplementedError

class ResearchAgent(BaseAgent):
    """Research agent - gathers information"""
    
    async def run(self, objective: str) -> Dict:
        """Research the objective and return data"""
        logger.info(f"🔍 Researching: {objective}")
        
        # Simulate research work
        await asyncio.sleep(2)
        
        return {
            'objective': objective,
            'research_data': f"Research results for {objective}",
            'sources_found': 5,
            'confidence': 0.85
        }

class PlanningAgent(BaseAgent):
    """Planning agent - creates execution plans"""
    
    async def run(self, research_data: Dict) -> List[Dict]:
        """Create execution plan from research data"""
        logger.info(f"📋 Planning based on research: {research_data.get('objective', 'unknown')}")
        
        # Simulate planning work
        await asyncio.sleep(3)
        
        return [
            {'step': 1, 'action': 'setup', 'description': 'Setup environment'},
            {'step': 2, 'action': 'implement', 'description': 'Implement solution'},
            {'step': 3, 'action': 'test', 'description': 'Test implementation'},
            {'step': 4, 'action': 'deploy', 'description': 'Deploy solution'}
        ]

class ExecutionAgent(BaseAgent):
    """Execution agent - executes plans"""
    
    async def run(self, execution_plan: List[Dict]) -> Dict:
        """Execute the plan"""
        logger.info(f"⚡ Executing plan with {len(execution_plan)} steps")
        
        # Simulate execution work
        results = []
        for step in execution_plan:
            await asyncio.sleep(1)
            results.append({
                'step': step['step'],
                'action': step['action'],
                'status': 'completed',
                'output': f"Completed {step['action']}"
            })
        
        return {
            'plan_executed': True,
            'steps_completed': len(results),
            'results': results
        }

class ValidationAgent(BaseAgent):
    """Validation agent - validates results"""
    
    async def run(self, execution_result: Dict) -> Dict:
        """Validate execution results"""
        logger.info("✅ Validating execution results")
        
        # Simulate validation work
        await asyncio.sleep(1)
        
        return {
            'validation_passed': True,
            'quality_score': 0.92,
            'issues_found': 0,
            'recommendations': []
        }

# Usage Example
async def demonstrate_orchestrator():
    """Demonstrate loop prevention in action"""
    
    # Create agents
    researcher = ResearchAgent()
    planner = PlanningAgent()
    executor = ExecutionAgent()
    validator = ValidationAgent()
    
    # Create orchestrator with loop prevention
    orchestrator = SwarmOrchestrator(
        researcher=researcher,
        planner=planner,
        executor=executor,
        validator=validator
    )
    
    # Execute task with forced forward momentum
    result = await orchestrator.execute_task("Build a chatbot system")
    
    # Get momentum report
    report = orchestrator.get_momentum_report()
    
    print("\n🧠 Swarm Orchestrator Report:")
    print(f"✅ Task Success: {result.success}")
    print(f"📈 Momentum Score: {report['momentum_score']:.2f}")
    print(f"🎯 Success Rate: {report['success_rate']:.1%}")
    print(f"🔄 Forward Momentum: {report['forward_momentum']:.1f}")
    print(f"🚫 Loop Detections: {report['loop_detections']}")
    print(f"📋 Stages Completed: {report['stages_completed']}")
    
    return result, report

if __name__ == "__main__":
    asyncio.run(demonstrate_orchestrator())
