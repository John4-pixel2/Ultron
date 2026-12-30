"""
🍷 Self-Improving Swarm - Master Sommelier
A 7-agent system for continuous autonomous improvement + learning

Agents:
- 👁️ Observer: Detects automation opportunities
- 🧠 Analyst: Analyzes root causes and impact
- 💡 Proposer: Generates improvement proposals
- 🧪 Validator: Tests in sandbox
- 🔧 Executor: Deploys safely with rollback
- 📚 Librarian: Documents and enables compound learning
- 🧠 Learning Agent: Project-based learning by doing

Usage:
    from swarm import SelfImprovingSwarm
    
    swarm = SelfImprovingSwarm()
    result = await swarm.run_improvement_cycle()
"""

from swarm.orchestrator import SelfImprovingSwarm
from swarm.agents.observer import ObserverAgent
from swarm.agents.analyst import AnalystAgent
from swarm.agents.proposer import ProposerAgent
from swarm.agents.validator import ValidatorAgent
from swarm.agents.executor import ExecutorAgent
from swarm.agents.librarian import LibrarianAgent
from swarm.agents.learning_agent import ProjectBasedLearningAgent, learn_by_doing
from swarm.types import (
    AutomationPattern, AnalysisResult, ImprovementProposal,
    ValidationResult, ExecutionResult, ImprovementCycleResult
)

__version__ = "1.1.0"
__all__ = [
    'SelfImprovingSwarm',
    'ObserverAgent',
    'AnalystAgent', 
    'ProposerAgent',
    'ValidatorAgent',
    'ExecutorAgent',
    'LibrarianAgent',
    'ProjectBasedLearningAgent',
    'learn_by_doing',
    'AutomationPattern',
    'AnalysisResult',
    'ImprovementProposal',
    'ValidationResult',
    'ExecutionResult',
    'ImprovementCycleResult'
]
