#!/usr/bin/env python3
"""
🍷 Self-Improving Swarm Types
Shared data structures for the 6-agent improvement loop
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Dict, List, Optional, Any
from pathlib import Path


class PatternType(Enum):
    """Types of automation patterns the Observer can detect"""
    REPETITIVE_COMMAND = "repetitive_command"
    HIGH_LATENCY = "high_latency"
    ERROR_PRONE = "error_prone"
    RESOURCE_WASTE = "resource_waste"
    USER_FRICTION = "user_friction"
    MANUAL_WORKAROUND = "manual_workaround"


class RecommendationAction(Enum):
    """Actions the Analyst can recommend"""
    IMPLEMENT = "implement"  # High confidence, high impact
    PROTOTYPE = "prototype"  # Medium confidence, needs validation
    MONITOR = "monitor"      # Low confidence, gather more data
    ABANDON = "abandon"      # Not worth pursuing


class DecisionOutcome(Enum):
    """Outcomes for decisions in the framework"""
    ADOPT = "adopt"
    ADAPT = "adapt"
    ABANDON = "abandon"
    PENDING = "pending"


@dataclass
class AutomationPattern:
    """
    Represents a detected automation opportunity
    """
    pattern_type: PatternType
    description: str
    estimated_time_saved_minutes: float
    confidence: float  # 0.0 - 1.0
    evidence: List[str] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)
    detected_at: datetime = field(default_factory=datetime.now)
    
    def to_dict(self) -> Dict:
        return {
            "pattern_type": self.pattern_type.value,
            "description": self.description,
            "estimated_time_saved_minutes": self.estimated_time_saved_minutes,
            "confidence": self.confidence,
            "evidence": self.evidence,
            "metadata": self.metadata,
            "detected_at": self.detected_at.isoformat()
        }


@dataclass
class RootCause:
    """
    Root cause analysis from the Analyst
    """
    primary_cause: str
    contributing_factors: List[str] = field(default_factory=list)
    system_boundary: str = ""  # e.g., "internal", "external", "integration"
    

@dataclass
class Impact:
    """
    Impact estimation from the Analyst
    """
    time_saved_minutes: float
    cost_reduction_percent: float = 0.0
    quality_improvement_score: float = 0.0  # 0.0 - 1.0
    user_satisfaction_delta: float = 0.0  # -1.0 to 1.0
    affected_users: int = 0
    frequency_per_day: float = 1.0


@dataclass
class Feasibility:
    """
    Feasibility assessment from the Analyst
    """
    score: float  # 0.0 - 1.0
    technical_complexity: str  # "low", "medium", "high"
    resource_requirements: Dict[str, Any] = field(default_factory=dict)
    blockers: List[str] = field(default_factory=list)
    prerequisites: List[str] = field(default_factory=list)


@dataclass
class Risk:
    """
    Risk evaluation from the Analyst
    """
    description: str
    severity: str  # "low", "medium", "high", "critical"
    probability: float  # 0.0 - 1.0
    mitigation: str = ""


@dataclass
class Recommendation:
    """
    Recommendation from the Analyst
    """
    action: RecommendationAction
    priority: str  # "low", "medium", "high", "critical"
    effort_estimate_hours: float
    expected_roi: float
    justification: str = ""


@dataclass
class AnalysisResult:
    """
    Complete analysis result from the Analyst
    """
    pattern: AutomationPattern
    root_cause: RootCause
    impact: Impact
    feasibility: Feasibility
    risks: List[Risk]
    recommendation: Recommendation
    analyzed_at: datetime = field(default_factory=datetime.now)


@dataclass
class CodeChange:
    """
    A single code change in an improvement proposal
    """
    file_path: str
    action: str  # "add", "modify", "delete"
    code_snippet: str = ""
    description: str = ""


@dataclass
class ImprovementProposal:
    """
    Concrete improvement proposal from the Proposer
    """
    title: str
    description: str
    changes: List[CodeChange]
    tests: List[str]
    rollback_plan: str
    human_approval_required: bool
    estimated_effort_hours: float
    expected_roi: float
    analysis_reference: Optional[AnalysisResult] = None
    created_at: datetime = field(default_factory=datetime.now)
    
    def to_dict(self) -> Dict:
        return {
            "title": self.title,
            "description": self.description,
            "changes": [
                {
                    "file_path": c.file_path,
                    "action": c.action,
                    "description": c.description
                }
                for c in self.changes
            ],
            "tests": self.tests,
            "rollback_plan": self.rollback_plan,
            "human_approval_required": self.human_approval_required,
            "estimated_effort_hours": self.estimated_effort_hours,
            "expected_roi": self.expected_roi,
            "created_at": self.created_at.isoformat()
        }


@dataclass
class ValidationCheck:
    """
    A single validation check result
    """
    name: str
    passed: bool
    details: str = ""
    duration_seconds: float = 0.0


@dataclass
class ValidationResult:
    """
    Complete validation result from the Validator
    """
    proposal: ImprovementProposal
    checks: List[ValidationCheck]
    passed: bool
    performance_impact: Dict[str, Any] = field(default_factory=dict)
    recommendation: str = ""  # "deploy", "revise", "reject"
    validated_at: datetime = field(default_factory=datetime.now)
    
    @property
    def failed_checks(self) -> List[ValidationCheck]:
        return [c for c in self.checks if not c.passed]


@dataclass
class ExecutionResult:
    """
    Execution result from the Executor
    """
    success: bool
    changes_applied: int = 0
    backup_id: str = ""
    rollback_performed: bool = False
    error: str = ""
    execution_time_seconds: float = 0.0
    executed_at: datetime = field(default_factory=datetime.now)


@dataclass
class ImprovementCycleResult:
    """
    Result of a complete self-improvement cycle
    """
    status: str  # "completed", "no_opportunities", "error"
    opportunities_found: int = 0
    improvements_made: int = 0
    cycle_duration_minutes: float = 0.0
    errors: List[str] = field(default_factory=list)
    completed_at: datetime = field(default_factory=datetime.now)
    pending_approvals: List[Dict[str, Any]] = field(default_factory=list)
    executed_approvals: List[Dict[str, Any]] = field(default_factory=list)
    decision_feedback: Dict[str, Any] = field(default_factory=dict)
    outcome_priors: List[Dict[str, Any]] = field(default_factory=list)
    
    def to_dict(self) -> Dict:
        return {
            "status": self.status,
            "opportunities_found": self.opportunities_found,
            "improvements_made": self.improvements_made,
            "cycle_duration_minutes": self.cycle_duration_minutes,
            "errors": self.errors,
            "completed_at": self.completed_at.isoformat(),
            "pending_approvals": self.pending_approvals,
            "executed_approvals": self.executed_approvals,
            "decision_feedback": self.decision_feedback,
            "outcome_priors": self.outcome_priors,
        }


# Import from existing decision framework
from src.core.decision_framework import DecisionRecord, DecisionOutcome as FrameworkDecisionOutcome

__all__ = [
    'PatternType',
    'RecommendationAction',
    'DecisionOutcome',
    'AutomationPattern',
    'RootCause',
    'Impact',
    'Feasibility',
    'Risk',
    'Recommendation',
    'AnalysisResult',
    'CodeChange',
    'ImprovementProposal',
    'ValidationCheck',
    'ValidationResult',
    'ExecutionResult',
    'ImprovementCycleResult',
    'DecisionRecord',
    'FrameworkDecisionOutcome'
]
