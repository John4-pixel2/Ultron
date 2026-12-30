#!/usr/bin/env python3
"""
🎯 Military Precision Validator
Assesses if Master Sommelier framework can handle complex software projects
Diagnoses missing project management capabilities
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import List, Dict, Optional, Tuple
import json
from pathlib import Path


class ProjectComplexity(Enum):
    SIMPLE = "simple"  # Single component, clear requirements
    MODERATE = "moderate"  # Multiple components, some dependencies
    COMPLEX = "complex"  # Many components, unclear requirements
    CRITICAL = "critical"  # Mission-critical, high stakes, zero tolerance for failure


class ProjectCapability(Enum):
    REQUIREMENTS_ANALYSIS = "requirements_analysis"
    ARCHITECTURE_DESIGN = "architecture_design"
    RESOURCE_ALLOCATION = "resource_allocation"
    RISK_MANAGEMENT = "risk_management"
    COORDINATION = "coordination"
    QUALITY_ASSURANCE = "quality_assurance"
    DEPLOYMENT_STRATEGY = "deployment_strategy"
    STAKEHOLDER_MANAGEMENT = "stakeholder_management"


@dataclass
class MilitaryPrecisionTest:
    name: str
    complexity: ProjectComplexity
    description: str
    required_capabilities: List[ProjectCapability]
    success_criteria: Dict[str, float]
    failure_tolerance: float  # How much failure is acceptable (0.0 = none)
    time_pressure: bool  # Must be completed under time pressure
    resource_constraints: bool  # Limited resources available


@dataclass
class CapabilityAssessment:
    capability: ProjectCapability
    current_mastery: float  # 0.0-1.0
    required_for_complexity: Dict[ProjectComplexity, float]
    gaps: List[str]
    improvement_plan: List[str]


class MilitaryPrecisionValidator:
    def __init__(self, workspace_path: Path):
        self.workspace_path = workspace_path
        self.capabilities = self._assess_current_capabilities()
        self.project_tests = self._create_military_precision_tests()
    
    def _assess_current_capabilities(self) -> Dict[ProjectCapability, CapabilityAssessment]:
        """Assess what Master Sommelier framework can actually do"""
        return {
            ProjectCapability.REQUIREMENTS_ANALYSIS: CapabilityAssessment(
                capability=ProjectCapability.REQUIREMENTS_ANALYSIS,
                current_mastery=0.4,  # Can parse requirements but not validate them
                required_for_complexity={
                    ProjectComplexity.SIMPLE: 0.6,
                    ProjectComplexity.MODERATE: 0.8,
                    ProjectComplexity.COMPLEX: 0.9,
                    ProjectComplexity.CRITICAL: 0.95
                },
                gaps=["Cannot validate requirement feasibility", "Missing stakeholder input integration"],
                improvement_plan=["Add requirement validation prompts", "Implement stakeholder analysis"]
            ),
            
            ProjectCapability.ARCHITECTURE_DESIGN: CapabilityAssessment(
                capability=ProjectCapability.ARCHITECTURE_DESIGN,
                current_mastery=0.6,  # Good at component design, weak at system integration
                required_for_complexity={
                    ProjectComplexity.SIMPLE: 0.5,
                    ProjectComplexity.MODERATE: 0.7,
                    ProjectComplexity.COMPLEX: 0.85,
                    ProjectComplexity.CRITICAL: 0.95
                },
                gaps=["Scalability considerations", "Integration patterns", "Technical debt management"],
                improvement_plan=["Add scalability analysis", "Implement integration testing", "Track technical debt"]
            ),
            
            ProjectCapability.RESOURCE_ALLOCATION: CapabilityAssessment(
                capability=ProjectCapability.RESOURCE_ALLOCATION,
                current_mastery=0.3,  # Very basic resource awareness
                required_for_complexity={
                    ProjectComplexity.SIMPLE: 0.4,
                    ProjectComplexity.MODERATE: 0.6,
                    ProjectComplexity.COMPLEX: 0.8,
                    ProjectComplexity.CRITICAL: 0.9
                },
                gaps=["No resource modeling", "Cannot predict bottlenecks", "No optimization strategies"],
                improvement_plan=["Implement resource tracking", "Add bottleneck prediction", "Create optimization algorithms"]
            ),
            
            ProjectCapability.RISK_MANAGEMENT: CapabilityAssessment(
                capability=ProjectCapability.RISK_MANAGEMENT,
                current_mastery=0.2,  # Minimal risk awareness
                required_for_complexity={
                    ProjectComplexity.SIMPLE: 0.3,
                    ProjectComplexity.MODERATE: 0.5,
                    ProjectComplexity.COMPLEX: 0.7,
                    ProjectComplexity.CRITICAL: 0.9
                },
                gaps=["No risk identification", "No mitigation planning", "No contingency planning"],
                improvement_plan=["Add risk identification prompts", "Implement mitigation planning", "Create contingency frameworks"]
            ),
            
            ProjectCapability.COORDINATION: CapabilityAssessment(
                capability=ProjectCapability.COORDINATION,
                current_mastery=0.5,  # Can coordinate agents but not human teams
                required_for_complexity={
                    ProjectComplexity.SIMPLE: 0.3,
                    ProjectComplexity.MODERATE: 0.5,
                    ProjectComplexity.COMPLEX: 0.7,
                    ProjectComplexity.CRITICAL: 0.85
                },
                gaps=["No human-in-the-loop coordination", "Limited multi-agent protocols", "No conflict resolution"],
                improvement_plan=["Add human coordination interfaces", "Implement multi-agent protocols", "Create conflict resolution"]
            ),
            
            ProjectCapability.QUALITY_ASSURANCE: CapabilityAssessment(
                capability=ProjectCapability.QUALITY_ASSURANCE,
                current_mastery=0.7,  # Good at code quality, weak at system quality
                required_for_complexity={
                    ProjectComplexity.SIMPLE: 0.6,
                    ProjectComplexity.MODERATE: 0.7,
                    ProjectComplexity.COMPLEX: 0.8,
                    ProjectComplexity.CRITICAL: 0.95
                },
                gaps=["Limited system testing", "No performance benchmarking", "No reliability metrics"],
                improvement_plan=["Add system testing", "Implement performance benchmarking", "Create reliability tracking"]
            ),
            
            ProjectCapability.DEPLOYMENT_STRATEGY: CapabilityAssessment(
                capability=ProjectCapability.DEPLOYMENT_STRATEGY,
                current_mastery=0.4,  # Can deploy but not strategically
                required_for_complexity={
                    ProjectComplexity.SIMPLE: 0.5,
                    ProjectComplexity.MODERATE: 0.6,
                    ProjectComplexity.COMPLEX: 0.75,
                    ProjectComplexity.CRITICAL: 0.9
                },
                gaps=["No rollout strategies", "No rollback planning", "No monitoring integration"],
                improvement_plan=["Add rollout planning", "Implement rollback strategies", "Integrate monitoring"]
            ),
            
            ProjectCapability.STAKEHOLDER_MANAGEMENT: CapabilityAssessment(
                capability=ProjectCapability.STAKEHOLDER_MANAGEMENT,
                current_mastery=0.1,  # Almost non-existent
                required_for_complexity={
                    ProjectComplexity.SIMPLE: 0.2,
                    ProjectComplexity.MODERATE: 0.4,
                    ProjectComplexity.COMPLEX: 0.6,
                    ProjectComplexity.CRITICAL: 0.8
                },
                gaps=["No stakeholder identification", "No communication planning", "No expectation management"],
                improvement_plan=["Add stakeholder mapping", "Implement communication planning", "Create expectation management"]
            )
        }
    
    def _create_military_precision_tests(self) -> List[MilitaryPrecisionTest]:
        """Create tests that validate military precision capabilities"""
        return [
            MilitaryPrecisionTest(
                name="simple_chatbot",
                complexity=ProjectComplexity.SIMPLE,
                description="Build a basic chatbot with clear requirements",
                required_capabilities=[
                    ProjectCapability.REQUIREMENTS_ANALYSIS,
                    ProjectCapability.ARCHITECTURE_DESIGN,
                    ProjectCapability.QUALITY_ASSURANCE
                ],
                success_criteria={"functionality": 0.9, "quality": 0.8},
                failure_tolerance=0.2,
                time_pressure=False,
                resource_constraints=False
            ),
            
            MilitaryPrecisionTest(
                name="multi_component_dashboard",
                complexity=ProjectComplexity.MODERATE,
                description="Build dashboard with 5 integrated components",
                required_capabilities=[
                    ProjectCapability.REQUIREMENTS_ANALYSIS,
                    ProjectCapability.ARCHITECTURE_DESIGN,
                    ProjectCapability.RESOURCE_ALLOCATION,
                    ProjectCapability.COORDINATION,
                    ProjectCapability.QUALITY_ASSURANCE
                ],
                success_criteria={"integration": 0.8, "performance": 0.7, "reliability": 0.8},
                failure_tolerance=0.1,
                time_pressure=True,
                resource_constraints=True
            ),
            
            MilitaryPrecisionTest(
                name="mission_critical_system",
                complexity=ProjectComplexity.COMPLEX,
                description="Build real-time monitoring system for critical infrastructure",
                required_capabilities=[
                    ProjectCapability.REQUIREMENTS_ANALYSIS,
                    ProjectCapability.ARCHITECTURE_DESIGN,
                    ProjectCapability.RESOURCE_ALLOCATION,
                    ProjectCapability.RISK_MANAGEMENT,
                    ProjectCapability.COORDINATION,
                    ProjectCapability.QUALITY_ASSURANCE,
                    ProjectCapability.DEPLOYMENT_STRATEGY
                ],
                success_criteria={"reliability": 0.95, "performance": 0.9, "security": 0.9},
                failure_tolerance=0.05,
                time_pressure=True,
                resource_constraints=True
            ),
            
            MilitaryPrecisionTest(
                name="military_grade_application",
                complexity=ProjectComplexity.CRITICAL,
                description="Deploy secure communication system with zero failure tolerance",
                required_capabilities=[
                    ProjectCapability.REQUIREMENTS_ANALYSIS,
                    ProjectCapability.ARCHITECTURE_DESIGN,
                    ProjectCapability.RESOURCE_ALLOCATION,
                    ProjectCapability.RISK_MANAGEMENT,
                    ProjectCapability.COORDINATION,
                    ProjectCapability.QUALITY_ASSURANCE,
                    ProjectCapability.DEPLOYMENT_STRATEGY,
                    ProjectCapability.STAKEHOLDER_MANAGEMENT
                ],
                success_criteria={"security": 1.0, "reliability": 1.0, "performance": 0.95},
                failure_tolerance=0.0,
                time_pressure=True,
                resource_constraints=True
            )
        ]
    
    def assess_readiness_for_complexity(self, target_complexity: ProjectComplexity) -> Dict:
        """Assess if current system can handle target complexity"""
        readiness_scores = {}
        critical_gaps = []
        
        for capability, assessment in self.capabilities.items():
            required_level = assessment.required_for_complexity[target_complexity]
            current_level = assessment.current_mastery
            readiness_score = min(1.0, current_level / required_level)
            readiness_scores[capability.value] = readiness_score
            
            if readiness_score < 0.7:  # Critical threshold
                critical_gaps.append({
                    "capability": capability.value,
                    "current": current_level,
                    "required": required_level,
                    "gap": required_level - current_level
                })
        
        overall_readiness = sum(readiness_scores.values()) / len(readiness_scores)
        
        return {
            "target_complexity": target_complexity.value,
            "overall_readiness": overall_readiness,
            "capability_scores": readiness_scores,
            "critical_gaps": critical_gaps,
            "can_succeed": overall_readiness >= 0.8 and len(critical_gaps) == 0
        }
    
    def generate_military_precision_roadmap(self) -> Dict:
        """Generate roadmap to achieve military precision"""
        roadmap = {
            "current_state": "Capable of simple to moderate complexity projects",
            "target_state": "Military precision for critical projects",
            "phases": []
        }
        
        # Phase 1: Foundation (Weeks 1-4)
        phase1_capabilities = [
            ProjectCapability.REQUIREMENTS_ANALYSIS,
            ProjectCapability.ARCHITECTURE_DESIGN,
            ProjectCapability.QUALITY_ASSURANCE
        ]
        
        phase1 = {
            "name": "Phase 1: Solid Foundation",
            "duration": "4 weeks",
            "target": "Handle moderate complexity reliably",
            "capabilities": [c.value for c in phase1_capabilities],
            "key_actions": [
                "Implement requirement validation framework",
                "Add architecture decision documentation",
                "Create comprehensive testing protocols"
            ]
        }
        
        # Phase 2: Coordination (Weeks 5-8)
        phase2_capabilities = [
            ProjectCapability.RESOURCE_ALLOCATION,
            ProjectCapability.COORDINATION,
            ProjectCapability.DEPLOYMENT_STRATEGY
        ]
        
        phase2 = {
            "name": "Phase 2: System Coordination",
            "duration": "4 weeks",
            "target": "Handle complex projects with multiple stakeholders",
            "capabilities": [c.value for c in phase2_capabilities],
            "key_actions": [
                "Implement resource modeling and optimization",
                "Create multi-agent coordination protocols",
                "Add strategic deployment planning"
            ]
        }
        
        # Phase 3: Critical Capabilities (Weeks 9-12)
        phase3_capabilities = [
            ProjectCapability.RISK_MANAGEMENT,
            ProjectCapability.STAKEHOLDER_MANAGEMENT
        ]
        
        phase3 = {
            "name": "Phase 3: Mission-Critical Readiness",
            "duration": "4 weeks",
            "target": "Military precision for critical projects",
            "capabilities": [c.value for c in phase3_capabilities],
            "key_actions": [
                "Implement comprehensive risk management",
                "Create stakeholder communication systems",
                "Add zero-failure quality gates"
            ]
        }
        
        roadmap["phases"] = [phase1, phase2, phase3]
        
        return roadmap
    
    def identify_hidden_project_manager(self) -> Dict:
        """Identify if you have a project manager that's 'held captive'"""
        hidden_pm_indicators = {
            "decision_tracking": {
                "present": True,  # Your decision framework tracks decisions
                "strength": 0.7,
                "description": "DecisionRecord system tracks choices and outcomes"
            },
            "resource_management": {
                "present": False,  # No dedicated resource management
                "strength": 0.0,
                "description": "Missing resource allocation and optimization"
            },
            "risk_assessment": {
                "present": False,  # No systematic risk management
                "strength": 0.0,
                "description": "No risk identification or mitigation planning"
            },
            "stakeholder_coordination": {
                "present": False,  # No stakeholder management
                "strength": 0.0,
                "description": "No stakeholder identification or communication"
            },
            "quality_gates": {
                "present": True,  # Some quality assurance exists
                "strength": 0.6,
                "description": "Code quality checks but limited system quality"
            },
            "timeline_management": {
                "present": False,  # No timeline planning or tracking
                "strength": 0.0,
                "description": "No project timeline or milestone tracking"
            }
        }
        
        # Calculate overall PM capability
        total_strength = sum(indicator["strength"] for indicator in hidden_pm_indicators.values())
        max_strength = len(hidden_pm_indicators)
        pm_quotient = total_strength / max_strength
        
        return {
            "pm_quotient": pm_quotient,
            "interpretation": self._interpret_pm_quotient(pm_quotient),
            "present_capabilities": [k for k, v in hidden_pm_indicators.items() if v["present"]],
            "missing_capabilities": [k for k, v in hidden_pm_indicators.items() if not v["present"]],
            "hidden_assessment": "You have decision tracking (the brain) but lack execution management (the hands)"
        }
    
    def _interpret_pm_quotient(self, quotient: float) -> str:
        """Interpret project manager quotient"""
        if quotient >= 0.8:
            return "Full project manager capability - ready for complex projects"
        elif quotient >= 0.6:
            return "Strong foundation - needs execution capabilities"
        elif quotient >= 0.4:
            return "Basic project awareness - missing systematic management"
        else:
            return "No project management - will fail on complex projects"


# Convenience function for military precision assessment
def assess_military_precision_readiness(workspace_path: Path) -> Dict:
    """Complete military precision assessment"""
    validator = MilitaryPrecisionValidator(workspace_path)
    
    # Assess readiness for each complexity level
    complexity_readiness = {}
    for complexity in ProjectComplexity:
        readiness = validator.assess_readiness_for_complexity(complexity)
        complexity_readiness[complexity.value] = readiness
    
    # Identify hidden project manager
    hidden_pm = validator.identify_hidden_project_manager()
    
    # Generate roadmap
    roadmap = validator.generate_military_precision_roadmap()
    
    return {
        "complexity_readiness": complexity_readiness,
        "hidden_project_manager": hidden_pm,
        "roadmap": roadmap,
        "assessment_date": datetime.now().isoformat(),
        "military_precision_ready": complexity_readiness[ProjectComplexity.CRITICAL.value]["can_succeed"]
    }
