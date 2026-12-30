"""
🩹 Healing Strategy Framework - Pluggable Strategies for Orchestrator

Provides pluggable healing strategies for the SwarmOrchestrator:
- Timeout fallback: Switch to lighter model/agent
- Error fallback: Escalate to specialized agent
- Confidence fallback: Request additional research/planning
- Loop prevention: Force forward momentum
"""

import asyncio
import logging
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from pathlib import Path
from typing import Any, Dict, List, Optional, Type, Callable

# Import Decision Framework for institutional memory logging
try:
    from src.core.decision_framework import DecisionRecord, DecisionOutcome, get_decision_framework
    DECISION_FRAMEWORK_AVAILABLE = True
except ImportError:
    DECISION_FRAMEWORK_AVAILABLE = False

logger = logging.getLogger(__name__)


class HealingTrigger(Enum):
    """Events that can trigger healing strategies"""
    TIMEOUT = "timeout"
    ERROR = "error"
    LOW_CONFIDENCE = "low_confidence"
    LOOP_DETECTED = "loop_detected"
    STAGE_FAILURE = "stage_failure"
    VALIDATION_FAILED = "validation_failed"


@dataclass
class HealingContext:
    """Context for healing strategy execution"""
    trigger: HealingTrigger
    stage: Optional[str] = None
    agent_id: Optional[str] = None
    error_message: Optional[str] = None
    confidence: float = 0.0
    attempt_count: int = 0
    max_attempts: int = 3
    task_objective: Optional[str] = None
    previous_results: List[Dict] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class HealingResult:
    """Result of healing strategy application"""
    success: bool
    strategy_name: str
    action_taken: str
    new_agent_id: Optional[str] = None
    modified_plan: Optional[Dict] = None
    confidence_boost: float = 0.0
    should_continue: bool = True
    escalation_level: int = 1
    metadata: Dict[str, Any] = field(default_factory=dict)


def log_healing_decision(
    context: HealingContext,
    strategy_name: str,
    result: HealingResult,
    workspace_path: Optional[Path] = None
) -> None:
    """
    Log a healing event as a DecisionRecord in the decision framework.
    
    This creates institutional memory for healing events, allowing the system
    to learn from failures and avoid them in the future.
    """
    if not DECISION_FRAMEWORK_AVAILABLE:
        logger.debug("Decision framework not available, skipping decision logging")
        return
    
    try:
        framework = get_decision_framework(workspace_path)
        
        # Map healing result to decision outcome
        if result.success and result.escalation_level < 2:
            outcome = DecisionOutcome.ADOPT
        elif result.success:
            outcome = DecisionOutcome.ADAPT
        else:
            outcome = DecisionOutcome.ABANDON
        
        # Create decision record
        decision = DecisionRecord(
            question=f"Healing triggered: {context.trigger.value} at stage '{context.stage}'",
            criteria_weights={
                "reliability": 0.4,
                "speed": 0.3,
                "user_experience": 0.3
            },
            options=["retry", "fallback", "escalate", "continue"],
            chosen_option=strategy_name,
            test_plan=f"Monitor next 10 tasks for similar {context.trigger.value} failures",
            success_metric="Same failure doesn't recur within 24h",
            outcome=outcome,
            lessons=[
                f"System fragile at: {context.stage}",
                f"Agent affected: {context.agent_id or 'unknown'}",
                f"Action taken: {result.action_taken}",
                f"Escalation level: {result.escalation_level}"
            ],
            test_results={
                "success": result.success,
                "confidence_boost": result.confidence_boost,
                "new_agent_id": result.new_agent_id
            }
        )
        
        framework.record_decision(decision)
        logger.info(f"Logged healing decision: {strategy_name} for {context.trigger.value}")
    except Exception as e:
        logger.warning(f"Failed to log healing decision: {e}")


class HealingStrategy(ABC):
    """
    Abstract base class for all healing strategies.
    
    Each strategy must implement:
    - can_handle(): Determine if this strategy can handle the healing context
    - apply(): Execute the healing action
    - get_priority(): Strategy priority (higher = more preferred)
    """
    
    def __init__(self, name: str, priority: int = 5):
        self.name = name
        self.priority = priority
        self.logger = logging.getLogger(f"healing.{name}")
    
    @abstractmethod
    def can_handle(self, context: HealingContext) -> bool:
        """Determine if this strategy can handle the given context"""
        pass
    
    @abstractmethod
    async def apply(self, context: HealingContext) -> HealingResult:
        """Apply the healing strategy"""
        pass
    
    def get_priority(self) -> int:
        """Get strategy priority (1-10)"""
        return self.priority


class TimeoutFallbackStrategy(HealingStrategy):
    """
    Strategy: On timeout, switch to lighter/faster agent
    
    Actions:
    1. Reduce complexity of task
    2. Switch to lighter model
    3. Reduce scope and continue
    """
    
    def __init__(self):
        super().__init__("timeout_fallback", priority=9)
        self.lighter_models = ["phi3:mini", "llama3:8b", "gemma:2b"]
        self.current_model_index = 0
    
    def can_handle(self, context: HealingContext) -> bool:
        return context.trigger == HealingTrigger.TIMEOUT
    
    async def apply(self, context: HealingContext) -> HealingResult:
        self.logger.info(f"Applying timeout fallback for stage: {context.stage}")
        
        # Reduce task scope
        modified_plan = {
            "original_objective": context.task_objective,
            "simplified_objective": self._simplify_objective(context.task_objective),
            "reduced_scope": True,
            "max_iterations": max(1, 3 - context.attempt_count)
        }
        
        # Select lighter model
        model = self._get_lighter_model(context.attempt_count)
        
        result = HealingResult(
            success=True,
            strategy_name=self.name,
            action_taken=f"Switched to lighter model ({model}) and reduced scope",
            new_agent_id=f"{context.agent_id}_light" if context.agent_id else "light_executor",
            modified_plan=modified_plan,
            confidence_boost=0.1,
            should_continue=True,
            escalation_level=context.attempt_count + 1
        )
        
        # Log as decision for institutional memory
        log_healing_decision(context, self.name, result)
        
        return result
    
    def _simplify_objective(self, objective: Optional[str]) -> str:
        """Simplify the task objective for faster execution"""
        if not objective:
            return "simplified_task"
        # Take first sentence or first 100 chars
        simplified = objective.split('.')[0] if '.' in objective else objective[:100]
        return f"Simplified: {simplified}"
    
    def _get_lighter_model(self, attempt_count: int) -> str:
        """Get progressively lighter model"""
        index = min(attempt_count, len(self.lighter_models) - 1)
        return self.lighter_models[index]


class ErrorFallbackStrategy(HealingStrategy):
    """
    Strategy: On error, escalate to specialized agent
    
    Actions:
    1. Route to specialized error-handling agent
    2. Record error pattern
    3. Apply learned fixes
    """
    
    def __init__(self):
        super().__init__("error_fallback", priority=8)
        self.specialized_agents = {
            "syntax": "syntax_agent",
            "import": "import_agent",
            "runtime": "runtime_agent",
            "logic": "logic_agent",
            "validation": "validation_agent"
        }
    
    def can_handle(self, context: HealingContext) -> bool:
        return context.trigger == HealingTrigger.ERROR
    
    async def apply(self, context: HealingContext) -> HealingResult:
        self.logger.info(f"Applying error fallback for error: {context.error_message}")
        
        # Categorize error
        error_category = self._categorize_error(context.error_message)
        specialized_agent = self.specialized_agents.get(error_category, "general_healer")
        
        # Build recovery plan
        modified_plan = {
            "error_category": error_category,
            "error_message": context.error_message,
            "recovery_actions": self._get_recovery_actions(error_category),
            "validation_required": True
        }
        
        result = HealingResult(
            success=True,
            strategy_name=self.name,
            action_taken=f"Escalated to specialized agent: {specialized_agent}",
            new_agent_id=specialized_agent,
            modified_plan=modified_plan,
            confidence_boost=0.15,
            should_continue=True,
            escalation_level=context.attempt_count + 1
        )
        
        # Log as decision for institutional memory
        log_healing_decision(context, self.name, result)
        
        return result
    
    def _categorize_error(self, error_message: Optional[str]) -> str:
        """Categorize error type"""
        if not error_message:
            return "general"
        
        error_lower = error_message.lower()
        if any(kw in error_lower for kw in ["syntax", "indent", "parse"]):
            return "syntax"
        elif any(kw in error_lower for kw in ["import", "module", "not found"]):
            return "import"
        elif any(kw in error_lower for kw in ["runtime", "execution", "fail"]):
            return "runtime"
        elif any(kw in error_lower for kw in ["logic", "assertion", "invalid"]):
            return "logic"
        else:
            return "general"
    
    def _get_recovery_actions(self, error_category: str) -> List[str]:
        """Get recovery actions based on error category"""
        actions = {
            "syntax": ["auto_fix_syntax", "reformat_code", "validate_structure"],
            "import": ["resolve_imports", "check_dependencies", "add_missing_imports"],
            "runtime": ["add_error_handling", "validate_inputs", "add_logging"],
            "logic": ["review_logic", "add_assertions", "simplify_approach"],
            "general": ["analyze_error", "attempt_recovery", "escalate_if_needed"]
        }
        return actions.get(error_category, actions["general"])


class ConfidenceFallbackStrategy(HealingStrategy):
    """
    Strategy: On low confidence, request additional research/planning
    
    Actions:
    1. Re-run research phase with more context
    2. Add validation step
    3. Request human review if confidence remains low
    """
    
    def __init__(self, confidence_threshold: float = 0.6):
        super().__init__("confidence_fallback", priority=7)
        self.confidence_threshold = confidence_threshold
    
    def can_handle(self, context: HealingContext) -> bool:
        return (context.trigger == HealingTrigger.LOW_CONFIDENCE or 
                context.confidence < self.confidence_threshold)
    
    async def apply(self, context: HealingContext) -> HealingResult:
        self.logger.info(f"Applying confidence fallback (confidence: {context.confidence:.2f})")
        
        # Determine if we need human escalation
        needs_human = context.confidence < 0.3 or context.attempt_count >= context.max_attempts
        
        if needs_human:
            result = HealingResult(
                success=False,
                strategy_name=self.name,
                action_taken="Escalated to human review",
                should_continue=False,
                escalation_level=3,
                metadata={"reason": "confidence_too_low", "confidence": context.confidence}
            )
            # Log decision even for human escalation
            log_healing_decision(context, self.name, result)
            return result
        
        # Re-run with additional research
        modified_plan = {
            "enhanced_research": True,
            "additional_context": context.previous_results,
            "validation_required": True,
            "confidence_target": min(context.confidence + 0.2, 0.9)
        }
        
        result = HealingResult(
            success=True,
            strategy_name=self.name,
            action_taken="Re-running with enhanced research and validation",
            new_agent_id="researcher_enhanced",
            modified_plan=modified_plan,
            confidence_boost=0.2,
            should_continue=True,
            escalation_level=context.attempt_count + 1
        )
        
        # Log as decision for institutional memory
        log_healing_decision(context, self.name, result)
        
        return result


class LoopPreventionStrategy(HealingStrategy):
    """
    Strategy: Force forward momentum when loop detected
    
    Actions:
    1. Skip current stage if stuck
    2. Simplify and move forward
    3. Record loop pattern for learning
    """
    
    def __init__(self):
        super().__init__("loop_prevention", priority=10)
    
    def can_handle(self, context: HealingContext) -> bool:
        return context.trigger == HealingTrigger.LOOP_DETECTED
    
    async def apply(self, context: HealingContext) -> HealingResult:
        self.logger.warning(f"LOOP DETECTED! Forcing forward momentum for stage: {context.stage}")
        
        # Create minimal viable output to progress
        modified_plan = {
            "stage": context.stage,
            "forced_progression": True,
            "minimal_output": True,
            "skip_validation": context.attempt_count >= 2,
            "loop_detected": True
        }
        
        result = HealingResult(
            success=True,
            strategy_name=self.name,
            action_taken="Forced stage completion to prevent loop",
            modified_plan=modified_plan,
            confidence_boost=0.0,  # No confidence boost - we're forcing progress
            should_continue=True,
            escalation_level=2,
            metadata={"loop_stage": context.stage, "attempt_count": context.attempt_count}
        )
        
        # Log as decision for institutional memory
        log_healing_decision(context, self.name, result)
        
        return result


class ValidationRetryStrategy(HealingStrategy):
    """
    Strategy: Retry with corrections when validation fails
    
    Actions:
    1. Analyze validation errors
    2. Apply targeted fixes
    3. Re-validate
    """
    
    def __init__(self):
        super().__init__("validation_retry", priority=6)
    
    def can_handle(self, context: HealingContext) -> bool:
        return context.trigger == HealingTrigger.VALIDATION_FAILED
    
    async def apply(self, context: HealingContext) -> HealingResult:
        self.logger.info("Applying validation retry strategy")
        
        # Extract validation errors from metadata
        validation_errors = context.metadata.get("validation_errors", [])
        
        # Build correction plan
        correction_actions = []
        for error in validation_errors:
            correction_actions.append(f"fix_{error}")
        
        modified_plan = {
            "validation_failed": True,
            "errors": validation_errors,
            "correction_actions": correction_actions,
            "re_validate": True
        }
        
        result = HealingResult(
            success=True,
            strategy_name=self.name,
            action_taken=f"Retrying with corrections for {len(validation_errors)} issues",
            new_agent_id="corrector_agent",
            modified_plan=modified_plan,
            confidence_boost=0.1,
            should_continue=True,
            escalation_level=context.attempt_count + 1
        )
        
        # Log as decision for institutional memory
        log_healing_decision(context, self.name, result)
        
        return result


class HealingStrategyRegistry:
    """
    Registry for managing and selecting healing strategies.
    
    Maintains a collection of strategies and selects the best one
    for any given healing context.
    """
    
    def __init__(self):
        self.strategies: List[HealingStrategy] = []
        self.strategy_history: List[Dict] = []
        self._register_default_strategies()
    
    def _register_default_strategies(self):
        """Register all default healing strategies"""
        self.register(TimeoutFallbackStrategy())
        self.register(ErrorFallbackStrategy())
        self.register(ConfidenceFallbackStrategy())
        self.register(LoopPreventionStrategy())
        self.register(ValidationRetryStrategy())
    
    def register(self, strategy: HealingStrategy):
        """Register a new healing strategy"""
        self.strategies.append(strategy)
        # Sort by priority (highest first)
        self.strategies.sort(key=lambda s: s.get_priority(), reverse=True)
        logger.info(f"Registered healing strategy: {strategy.name} (priority: {strategy.priority})")
    
    def select_strategy(self, context: HealingContext) -> Optional[HealingStrategy]:
        """Select the best strategy for the given context"""
        for strategy in self.strategies:
            if strategy.can_handle(context):
                logger.info(f"Selected strategy: {strategy.name}")
                return strategy
        
        logger.warning(f"No strategy found for trigger: {context.trigger}")
        return None
    
    def get_strategy(self, name: str) -> Optional[HealingStrategy]:
        """Get a strategy by name"""
        for strategy in self.strategies:
            if strategy.name == name:
                return strategy
        return None
    
    async def apply_healing(self, context: HealingContext) -> HealingResult:
        """Apply healing for the given context"""
        strategy = self.select_strategy(context)
        
        if not strategy:
            return HealingResult(
                success=False,
                strategy_name="none",
                action_taken="No applicable strategy found",
                should_continue=False,
                escalation_level=3,
                metadata={"error": "no_strategy_available"}
            )
        
        # Apply the strategy
        result = await strategy.apply(context)
        
        # Record in history
        self.strategy_history.append({
            "timestamp": datetime.now().isoformat(),
            "trigger": context.trigger.value,
            "strategy": strategy.name,
            "success": result.success,
            "stage": context.stage
        })
        
        return result
    
    def get_registry_stats(self) -> Dict:
        """Get statistics about the registry"""
        return {
            "total_strategies": len(self.strategies),
            "strategy_names": [s.name for s in self.strategies],
            "history_count": len(self.strategy_history),
            "recent_applications": self.strategy_history[-10:]
        }


# Convenience functions for common healing scenarios
async def handle_timeout(
    stage: str,
    agent_id: str,
    objective: str,
    attempt_count: int = 0
) -> HealingResult:
    """Convenience function to handle timeout scenario"""
    registry = HealingStrategyRegistry()
    context = HealingContext(
        trigger=HealingTrigger.TIMEOUT,
        stage=stage,
        agent_id=agent_id,
        task_objective=objective,
        attempt_count=attempt_count
    )
    return await registry.apply_healing(context)


async def handle_error(
    stage: str,
    agent_id: str,
    error_message: str,
    attempt_count: int = 0
) -> HealingResult:
    """Convenience function to handle error scenario"""
    registry = HealingStrategyRegistry()
    context = HealingContext(
        trigger=HealingTrigger.ERROR,
        stage=stage,
        agent_id=agent_id,
        error_message=error_message,
        attempt_count=attempt_count
    )
    return await registry.apply_healing(context)


async def handle_low_confidence(
    stage: str,
    confidence: float,
    objective: str,
    previous_results: List[Dict] = None
) -> HealingResult:
    """Convenience function to handle low confidence scenario"""
    registry = HealingStrategyRegistry()
    context = HealingContext(
        trigger=HealingTrigger.LOW_CONFIDENCE,
        stage=stage,
        confidence=confidence,
        task_objective=objective,
        previous_results=previous_results or []
    )
    return await registry.apply_healing(context)


async def handle_loop_detected(
    stage: str,
    attempt_count: int
) -> HealingResult:
    """Convenience function to handle loop detection"""
    registry = HealingStrategyRegistry()
    context = HealingContext(
        trigger=HealingTrigger.LOOP_DETECTED,
        stage=stage,
        attempt_count=attempt_count
    )
    return await registry.apply_healing(context)
