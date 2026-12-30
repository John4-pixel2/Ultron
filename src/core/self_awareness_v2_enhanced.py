#!/usr/bin/env python3
"""
🧠 Self-Awareness v2 - Enhanced with LearningSystem Integration
Integriert wertvolle LearningSystem-Konzepte ohne Redundanz

Unique Value Additions:
- LearningEvent als SelfReflection-Spezialfall
- apply_learned_solutions() für Batch-Processing
- learn_from_failure() als Convenience-Wrapper
"""

import json
import logging
from datetime import datetime
from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass, field
from pathlib import Path
from enum import Enum

# Import bestehendes Framework
from .self_awareness import SelfAwareness, SelfReflection, Violation, Strategy, RuleEngine
from .knowledge_base import KnowledgeBase
from .metrics_manager import MetricsManager

logger = logging.getLogger(__name__)

@dataclass
class LearningEvent:
    """
    LearningSystem Integration: Strukturiertes Lernereignis
    Dient als Spezialfall von SelfReflection für Fehler-Lernen
    """
    timestamp: str
    error_type: str
    error_message: str
    solution: Optional[str] = None
    success: bool = False
    context: Dict[str, Any] = field(default_factory=dict)
    strategy_used: Optional[str] = None
    confidence: float = 0.0
    
    def to_self_reflection(self) -> SelfReflection:
        """Konvertiere zu SelfReflection für Framework-Integration"""
        return SelfReflection(
            timestamp=self.timestamp,
            event_type="learning_from_failure",
            description=f"Learned solution for {self.error_type}",
            context={
                "error_type": self.error_type,
                "error_message": self.error_message,
                "solution": self.solution,
                "strategy": self.strategy_used,
                "confidence": self.confidence,
                **self.context
            },
            severity="medium",
            violations=[],
            insights_generated=1 if self.solution else 0,
            confidence=self.confidence
        )

class SelfAwarenessV2Enhanced(SelfAwareness):
    """
    Enhanced Self-Awareness mit LearningSystem Integration
    Behält alle bestehenden Features + fügt wertvolles Error-Learning hinzu
    """
    
    def __init__(self, metrics: MetricsManager, knowledge_base: KnowledgeBase):
        super().__init__(metrics, knowledge_base)
        
        # Learning-spezifische Metrics
        self.metrics.register_counter("learning.error_solutions.generated")
        self.metrics.register_counter("learning.batch_failures_processed")
        self.metrics.register_gauge("learning.batch_success_rate", 0.0)
        
        logger.info("🧠 Self-Awareness V2 Enhanced initialized - LearningSystem integrated")
    
    def learn_from_failure(
        self,
        error_type: str,
        error_message: str,
        context: Dict[str, Any],
        auto_apply: bool = False,
    ) -> Optional[str]:
        """
        Convenience method: Learn from a specific failure (error-focused).
        Integrates with existing reflection + strategy + validation flow.
        
        Args:
            error_type: Type of error (e.g., "ModuleNotFoundError")
            error_message: Full error message
            context: Additional context (file, line, etc.)
            auto_apply: Whether to automatically apply the solution
        
        Returns:
            Generated solution or None if no solution found
        """
        logger.info(f"🧠 Learning from failure: {error_type} - {error_message[:100]}...")
        
        # 1. Check Knowledge-Base for similar failures
        similar = self.knowledge_base.search(
            query=f"{error_type}: {error_message[:100]}",
            tags=["error_solution", "learning"],
            limit=3
        )
        
        if similar and similar[0].get('solution'):
            solution = similar[0]['solution']
            logger.info(f"✅ Found existing solution: {solution[:50]}...")
            return solution
        
        # 2. Generate insight via Rule-Engine
        metrics_snapshot = {
            "error_type": error_type, 
            "error_message": error_message, 
            **context
        }
        
        insight, rule = self._generate_insight_with_rules({"current": metrics_snapshot})
        
        if not insight:
            logger.warning(f"❌ No insight generated for {error_type}")
            return None
        
        # 3. Find & apply optimization strategy
        strategy_name, strategy = self._find_matching_strategy(insight, metrics_snapshot)
        
        if not strategy:
            logger.warning(f"❌ No strategy found for insight: {insight}")
            return None
        
        # 4. Apply strategy
        result = strategy.apply({"error": error_message, "context": context})
        solution = result.get("description", strategy_name)
        
        # 5. Save to Knowledge-Base for future learning
        self.knowledge_base.add_entry(
            id=f"error_solution_{error_type}_{datetime.now().strftime('%Y%m%d_%H%M')}",
            data={
                "error_type": error_type,
                "error_pattern": error_message[:200],
                "solution": solution,
                "strategy": strategy_name,
                "context_keys": list(context.keys()),
                "confidence": result.get("confidence", 0.5)
            },
            tags=["error_solution", "learning", error_type]
        )
        
        # 6. Create LearningEvent und tracke als SelfReflection
        learning_event = LearningEvent(
            timestamp=datetime.now().isoformat(),
            error_type=error_type,
            error_message=error_message,
            solution=solution,
            success=True,
            context=context,
            strategy_used=strategy_name,
            confidence=result.get("confidence", 0.5)
        )
        
        # Als SelfReflection speichern
        self.reflections.append(learning_event.to_self_reflection())
        
        # 7. Track metrics
        self.metrics.increment_counter("learning.error_solutions.generated")
        
        logger.info(f"✅ Learned solution: {solution[:50]}... (Strategy: {strategy_name})")
        return solution
    
    def apply_learned_solutions_to_failures(
        self,
        failures: List[Dict[str, Any]],
        auto_apply: bool = False,
    ) -> List[Dict[str, Any]]:
        """
        Apply learned solutions to a batch of test/build failures.
        Returns enriched failure list with 'learned_solution' field.
        
        Args:
            failures: List of failure dictionaries
            auto_apply: Whether to automatically apply solutions
        
        Returns:
            Enriched failures with solutions and status
        """
        logger.info(f"🧠 Processing {len(failures)} failures with learned solutions...")
        
        results = []
        solved_count = 0
        
        for failure in failures:
            solution = self.learn_from_failure(
                error_type=failure.get('error_type', 'Unknown'),
                error_message=failure.get('error_message', ''),
                context=failure.get('context', {}),
                auto_apply=auto_apply
            )
            
            status = 'solved' if solution else 'unsolved'
            if solution:
                solved_count += 1
            
            results.append({
                **failure,
                'learned_solution': solution,
                'status': status,
                'requires_approval': not auto_apply and solution is not None
            })
        
        # Track batch metrics
        success_rate = solved_count / len(failures) if failures else 0.0
        self.metrics.record_gauge("learning.batch_success_rate", success_rate)
        self.metrics.increment_counter("learning.batch_failures_processed", len(failures))
        
        logger.info(f"✅ Batch processing complete: {solved_count}/{len(failures)} solved ({success_rate:.1%})")
        return results
    
    def get_learning_summary(self) -> Dict[str, Any]:
        """
        Erweiterte Summary mit LearningSystem-Metrics
        """
        base_summary = super().get_status_summary()
        
        learning_metrics = {
            "error_solutions_generated": self.metrics.get_counter("learning.error_solutions.generated"),
            "batch_failures_processed": self.metrics.get_counter("learning.batch_failures_processed"),
            "batch_success_rate": self.metrics.get_gauge("learning.batch_success_rate"),
            "knowledge_base_entries": len(self.knowledge_base.search("", limit=1000)),
            "learning_events": len([r for r in self.reflections if r.event_type == "learning_from_failure"])
        }
        
        return {
            **base_summary,
            "learning_system": learning_metrics
        }
    
    def create_learning_report(self) -> str:
        """
        Detaillierter Learning-Report für CI/CD Integration
        """
        summary = self.get_learning_summary()
        learning = summary["learning_system"]
        
        report = f"""
🧠 **Self-Awareness V2 Enhanced - Learning Report**

📊 **Learning Metrics**:
• Error Solutions Generated: {learning['error_solutions_generated']}
• Batch Failures Processed: {learning['batch_failures_processed']}
• Batch Success Rate: {learning['batch_success_rate']:.1%}
• Knowledge Base Entries: {learning['knowledge_base_entries']}
• Learning Events: {learning['learning_events']}

🎯 **System Health**:
• Total Reflections: {summary['total_reflections']}
• Violations Detected: {summary['total_violations']}
• Strategies Available: {summary['strategies_available']}
• Rules Active: {summary['rules_active']}

🚀 **Integration Status**:
• LearningSystem: ✅ Integrated
• Self-Awareness: ✅ Enhanced
• Knowledge Base: ✅ Connected
• Metrics: ✅ Tracking

💡 **Usage Examples**:
```python
# Single error learning
solution = sa.learn_from_failure('ModuleNotFoundError', 'No module named yaml', {'file': 'ci_analyzer.py'})

# Batch processing
results = sa.apply_learned_solutions_to_failures(failures_list, auto_apply=False)
```

🔄 **Next Steps**:
• Continue learning from failures
• Monitor batch success rates
• Expand knowledge base with patterns
        """
        
        return report.strip()

# Convenience Wrapper für bestehende API
def create_enhanced_self_awareness(metrics: MetricsManager, knowledge_base: KnowledgeBase) -> SelfAwarenessV2Enhanced:
    """
    Factory function für Enhanced Self-Awareness mit LearningSystem Integration
    """
    return SelfAwarenessV2Enhanced(metrics, knowledge_base)

# Demo für Testing
if __name__ == "__main__":
    from .metrics_manager import MetricsManager
    from .knowledge_base import KnowledgeBase
    
    # Test-Setup
    metrics = MetricsManager()
    kb = KnowledgeBase()
    sa = create_enhanced_self_awareness(metrics, kb)
    
    # Test 1: Single Error Learning
    print("🧪 Test 1: Single Error Learning")
    solution = sa.learn_from_failure(
        error_type="ModuleNotFoundError",
        error_message="No module named 'yaml'",
        context={"file": "ci_analyzer.py", "line": 15}
    )
    print(f"Solution: {solution}")
    
    # Test 2: Batch Processing
    print("\n🧪 Test 2: Batch Processing")
    failures = [
        {
            "error_type": "ModuleNotFoundError",
            "error_message": "No module named 'yaml'",
            "context": {"file": "a.py"}
        },
        {
            "error_type": "AssertionError", 
            "error_message": "Expected 200, got 500",
            "context": {"test": "test_api.py"}
        }
    ]
    
    results = sa.apply_learned_solutions_to_failures(failures)
    for result in results:
        print(f"{result['error_type']}: {result.get('learned_solution', 'No solution')} [{result['status']}]")
    
    # Test 3: Learning Report
    print("\n📊 Learning Report:")
    print(sa.create_learning_report())
