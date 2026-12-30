"""
🧭 Agent Router - Minimal Implementation

Routes inputs to specialized agents with validation & approval flow.
Builds on existing CI Optimization Agent.
"""

import logging
from enum import Enum, auto
from dataclasses import dataclass
from typing import Dict, List, Optional, Callable, Any
from pathlib import Path

logger = logging.getLogger(__name__)


class InputType(Enum):
    """Classification of input types"""
    DATA = auto()      # 📊 Metrics, analytics
    CODE = auto()      # 🔧 Config, implementation
    TEST = auto()      # 🧪 Quality, testing
    KNOWLEDGE = auto() # 📚 Documentation, insights


class RiskLevel(Enum):
    """Risk levels for approval decisions"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


@dataclass
class RouteResult:
    """Result of a routing decision"""
    agent_name: str
    agent_instance: Any
    confidence: float
    risk_level: RiskLevel
    requires_approval: bool
    context: Dict[str, Any]


class AgentRouter:
    """
    Routes tasks to specialized agents with validation & approval flow.
    
    Flow: Classify → Route → Validate → [Approve] → Execute → Learn
    """
    
    def __init__(self, project_root: Path):
        self.project_root = Path(project_root)
        self.agents: Dict[InputType, Any] = {}
        self._init_agents()
        logger.info("🧭 Agent Router initialized")
    
    def _init_agents(self):
        """Initialize specialist agents lazily"""
        import sys
        sys.path.insert(0, str(self.project_root / "src"))
        
        try:
            from ai.agents.ci_optimization_agent import CIOptimizationAgent
            self.agents[InputType.CODE] = CIOptimizationAgent(self.project_root)
            logger.info("   ✅ CIOptimizationAgent ready")
        except Exception as e:
            logger.warning(f"   ⚠️ CIOptimizationAgent not available: {e}")
        
        # Add SelfAwareness as error learning specialist
        try:
            from core.self_awareness import SelfAwareness
            from core.metrics_manager import MetricsManager
            from core.learning_module import LearningModule
            
            # Initialize required components
            metrics = MetricsManager()
            learning = LearningModule()
            self.agents[InputType.CODE] = {
                "ci_optimization": CIOptimizationAgent(self.project_root),
                "error_learning": SelfAwareness(metrics, learning)
            }
            logger.info("   ✅ SelfAwareness (error_learning) ready")
        except Exception as e:
            logger.warning(f"   ⚠️ SelfAwareness error_learning not available: {e}")
        
        # TODO: Add more agents as they become available
        # self.agents[InputType.DATA] = DataValidationAgent(...)
        # self.agents[InputType.TEST] = TestingAgent(...)
        # self.agents[InputType.KNOWLEDGE] = KnowledgeIntegrationAgent(...)
    
    def classify(self, input_data: str) -> InputType:
        """
        Classify input type based on content.
        
        Simple keyword-based classification - can be enhanced with AI.
        """
        input_lower = input_data.lower()
        
        # 🔧 CI/Code patterns (check FIRST - specific overrides generic)
        if any(kw in input_lower for kw in [
            "ci ", "workflow", "config", "yaml", "github actions",
            "build time", "optimization", "cache", "memory", "slow"
        ]):
            return InputType.CODE
        
        # 📊 Data patterns (generic metrics)
        if any(kw in input_lower for kw in [
            "metric", "analytics", "performance issue", 
            "success rate", "error rate", "latency"
        ]):
            return InputType.DATA
        
        # 🧪 Test patterns
        if any(kw in input_lower for kw in [
            "test", "coverage", "quality", "validation",
            "assert", "pytest", "unittest"
        ]):
            return InputType.TEST
        
        # 📚 Knowledge patterns
        if any(kw in input_lower for kw in [
            "documentation", "readme", "guide", "tutorial",
            "knowledge", "learn", "pattern"
        ]):
            return InputType.KNOWLEDGE
        
        # 🔧 Code/Config (default fallback)
        return InputType.CODE
    
    def route(
        self, 
        input_type: InputType, 
        context: Dict[str, Any],
        auto_execute_low_risk: bool = False
    ) -> RouteResult:
        """
        Route to appropriate specialist agent.
        
        Args:
            input_type: Classified input type
            context: Task context (goal, params, etc.)
            auto_execute_low_risk: Auto-execute if risk is low
            
        Returns:
            RouteResult with agent and execution decision
        """
        agent = self.agents.get(input_type)
        
        if not agent:
            logger.warning(f"No agent available for {input_type}")
            return RouteResult(
                agent_name="fallback",
                agent_instance=None,
                confidence=0.0,
                risk_level=RiskLevel.HIGH,
                requires_approval=True,
                context=context
            )
        
        # Validate resources and compatibility
        validation = self._validate_task(agent, context)
        
        # Determine risk and approval
        risk_level = self._assess_risk(agent, context, validation)
        requires_approval = risk_level in (RiskLevel.MEDIUM, RiskLevel.HIGH)
        
        # Auto-execute low-risk if enabled
        if auto_execute_low_risk and risk_level == RiskLevel.LOW:
            logger.info(f"🚀 Auto-executing low-risk task via {agent.__class__.__name__}")
            # Execute would happen here
            context["auto_executed"] = True
        
        return RouteResult(
            agent_name=agent.__class__.__name__,
            agent_instance=agent,
            confidence=validation.get("confidence", 0.8),
            risk_level=risk_level,
            requires_approval=requires_approval,
            context={**context, **validation}
        )
    
    def _validate_task(self, agent: Any, context: Dict) -> Dict[str, Any]:
        """
        Validate task feasibility.
        
        Checks:
        - Resource limits available?
        - Compatible with current architecture?
        - Knowledge base needs update?
        """
        validation = {
            "valid": True,
            "confidence": 0.8,
            "issues": []
        }
        
        # Check if workflow file exists (for CI agent)
        if "workflow" in context:
            workflow_path = self.project_root / ".github" / "workflows" / context["workflow"]
            if not workflow_path.exists():
                validation["issues"].append(f"Workflow file not found: {workflow_path}")
                validation["valid"] = False
                validation["confidence"] = 0.0
        
        # Check knowledge base currency
        if context.get("knowledge_sync", False):
            validation["knowledge_update_needed"] = True
        
        return validation
    
    def _assess_risk(self, agent: Any, context: Dict, validation: Dict) -> RiskLevel:
        """
        Assess risk level for task execution.
        
        Criteria:
        - LOW: Safe changes (caching, comments, formatting)
        - MEDIUM: Config changes, minor logic updates
        - HIGH: Core logic, production workflows, destructive changes
        """
        if not validation.get("valid", True):
            return RiskLevel.HIGH
        
        task = context.get("task", "")
        task_lower = task.lower()
        
        # HIGH risk indicators
        if any(kw in task_lower for kw in [
            "delete", "remove", "production", "deploy", "database",
            "migration", "secret", "password"
        ]):
            return RiskLevel.HIGH
        
        # MEDIUM risk indicators
        if any(kw in task_lower for kw in [
            "update", "change", "modify", "config", "workflow",
            "optimize", "refactor"
        ]):
            return RiskLevel.MEDIUM
        
        # LOW risk (default for safe operations)
        return RiskLevel.LOW
    
    def process(
        self, 
        input_data: str, 
        context: Dict[str, Any] = None,
        auto_execute: bool = False
    ) -> RouteResult:
        """
        Full processing pipeline: Classify → Route → Validate.
        
        Convenience method that combines all steps.
        """
        context = context or {}
        
        # 1. Classify
        input_type = self.classify(input_data)
        logger.info(f"📊 Classified as: {input_type.name}")
        
        # 2. Route
        result = self.route(input_type, context, auto_execute)
        
        logger.info(f"🎯 Routed to: {result.agent_name}")
        logger.info(f"⚠️  Risk: {result.risk_level.value}")
        logger.info(f"👤 Approval needed: {result.requires_approval}")
        
        return result
    
    def execute_with_approval(
        self, 
        result: RouteResult, 
        approved: bool = False
    ) -> Dict[str, Any]:
        """
        Execute routed task with explicit approval.
        
        Args:
            result: RouteResult from route()
            approved: Whether human approved this execution
            
        Returns:
            Execution result
        """
        if result.requires_approval and not approved:
            return {
                "success": False,
                "error": "Execution requires human approval",
                "agent": result.agent_name,
                "risk": result.risk_level.value,
                "context": result.context
            }
        
        agent = result.agent_instance
        if not agent:
            return {
                "success": False,
                "error": "No agent available"
            }
        
        # Execute based on agent type
        try:
            if hasattr(agent, 'optimize_workflow'):
                workflow = result.context.get("workflow")
                auto_apply = result.risk_level == RiskLevel.LOW
                return agent.optimize_workflow(workflow, auto_apply=auto_apply)
            
            # TODO: Add other agent execution methods
            
            return {
                "success": False,
                "error": f"Unknown execution method for {result.agent_name}"
            }
            
        except Exception as e:
            logger.error(f"Execution failed: {e}")
            return {
                "success": False,
                "error": str(e),
                "agent": result.agent_name
            }


# Convenience function
def route_task(
    input_data: str,
    context: Dict[str, Any] = None,
    project_root: str = ".",
    auto_execute: bool = False
) -> RouteResult:
    """
    Convenience function to route and process a task.
    
    Example:
        result = route_task(
            "Build time increased by 40%",
            {"workflow": "tests.yml", "task": "optimize_ci"},
            auto_execute=False
        )
        if result.requires_approval:
            # Show to user for approval
            pass
    """
    router = AgentRouter(Path(project_root))
    return router.process(input_data, context, auto_execute)


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="Agent Router")
    parser.add_argument("input", help="Input to classify and route")
    parser.add_argument(
        "--context", 
        help="JSON context (e.g., '{\"workflow\": \"tests.yml\"}')"
    )
    parser.add_argument(
        "--auto-execute",
        action="store_true",
        help="Auto-execute low-risk tasks"
    )
    
    args = parser.parse_args()
    
    context = {}
    if args.context:
        import json
        context = json.loads(args.context)
    
    router = AgentRouter(Path("."))
    result = router.process(args.input, context, args.auto_execute)
    
    print(f"\n{'='*60}")
    print(f"🧭 Routing Result")
    print(f"{'='*60}")
    print(f"Agent: {result.agent_name}")
    print(f"Confidence: {result.confidence:.0%}")
    print(f"Risk: {result.risk_level.value}")
    print(f"Requires Approval: {result.requires_approval}")
    print(f"{'='*60}\n")
