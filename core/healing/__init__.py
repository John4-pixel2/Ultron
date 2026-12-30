"""
Healing Strategies Framework

Pluggable healing strategies for SwarmOrchestrator:
- TimeoutFallbackStrategy: Switch to lighter models on timeout
- ErrorFallbackStrategy: Escalate to specialized agents on errors
- ConfidenceFallbackStrategy: Re-run with research on low confidence
- LoopPreventionStrategy: Force forward momentum when loops detected
- ValidationRetryStrategy: Retry with corrections on validation failure
"""

from .healing_strategies import (
    HealingTrigger,
    HealingContext,
    HealingResult,
    HealingStrategy,
    TimeoutFallbackStrategy,
    ErrorFallbackStrategy,
    ConfidenceFallbackStrategy,
    LoopPreventionStrategy,
    ValidationRetryStrategy,
    HealingStrategyRegistry,
    handle_timeout,
    handle_error,
    handle_low_confidence,
    handle_loop_detected,
)

__all__ = [
    "HealingTrigger",
    "HealingContext",
    "HealingResult",
    "HealingStrategy",
    "TimeoutFallbackStrategy",
    "ErrorFallbackStrategy",
    "ConfidenceFallbackStrategy",
    "LoopPreventionStrategy",
    "ValidationRetryStrategy",
    "HealingStrategyRegistry",
    "handle_timeout",
    "handle_error",
    "handle_low_confidence",
    "handle_loop_detected",
]
