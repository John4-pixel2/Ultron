#!/usr/bin/env python3
"""
Design Workflow Manager
Systematic approach to leveraging AI design capabilities in the AQUAL system
"""
import asyncio
import json

# Add project root to path
import sys
from dataclasses import dataclass
from datetime import datetime
from enum import Enum
from pathlib import Path
from typing import Any, Dict, List, Optional

PROJECT_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from src.ai_developer_team.team_coordinator import (
    AgentRole,
    AIDeveloperTeam,
    DevelopmentTask,
    TaskStatus,
)


class DesignPhase(Enum):
    """Design workflow phases"""

    ANALYSIS = "analysis"
    ARCHITECTURE = "architecture"
    SPECIFICATION = "specification"
    IMPLEMENTATION_PLAN = "implementation_plan"
    REVIEW = "review"
    APPROVAL = "approval"


class DesignComplexity(Enum):
    """Design complexity levels"""

    SIMPLE = "simple"  # Single component, clear requirements
    MODERATE = "moderate"  # Multiple components, some integration
    COMPLEX = "complex"  # System-wide changes, multiple integrations
    CRITICAL = "critical"  # Core system changes, high risk


@dataclass
class DesignRequest:
    """Represents a design request"""

    id: str
    title: str
    description: str
    complexity: DesignComplexity
    priority: str
    requester: str
    requirements: List[str]
    constraints: List[str]
    context: Dict[str, Any]
    created_at: datetime
    status: str = "pending"


class DesignWorkflowManager:
    """Manages systematic design workflows using AI agents"""

    def __init__(self, project_root: Path):
        self.project_root = project_root
        self.team = AIDeveloperTeam(project_root)
        self.design_history = []
        self.active_requests = {}

    def create_design_request(
        self,
        title: str,
        description: str,
        complexity: DesignComplexity,
        requirements: List[str] = None,
        constraints: List[str] = None,
        context: Dict[str, Any] = None,
    ) -> str:
        """Create a new design request"""

        request_id = f"design_{datetime.now().strftime('%Y%m%d_%H%M%S')}"

        request = DesignRequest(
            id=request_id,
            title=title,
            description=description,
            complexity=complexity,
            priority="high" if complexity == DesignComplexity.CRITICAL else "medium",
            requester="dashboard_user",
            requirements=requirements or [],
            constraints=constraints or [],
            context=context or {},
            created_at=datetime.now(),
        )

        self.active_requests[request_id] = request
        return request_id

    async def execute_design_workflow(self, request_id: str) -> Dict[str, Any]:
        """Execute the complete design workflow for a request"""

        if request_id not in self.active_requests:
            return {"success": False, "error": "Request not found"}

        request = self.active_requests[request_id]
        workflow_results = {}

        try:
            # Phase 1: Analysis
            workflow_results["analysis"] = await self._execute_analysis_phase(request)

            # Phase 2: Architecture Design
            workflow_results["architecture"] = await self._execute_architecture_phase(
                request, workflow_results["analysis"]
            )

            # Phase 3: Specification
            workflow_results["specification"] = await self._execute_specification_phase(
                request, workflow_results["architecture"]
            )

            # Phase 4: Implementation Planning
            workflow_results["implementation_plan"] = (
                await self._execute_implementation_phase(
                    request, workflow_results["specification"]
                )
            )

            # Phase 5: Review
            workflow_results["review"] = await self._execute_review_phase(
                request, workflow_results
            )

            # Update request status
            request.status = "completed"
            self.design_history.append(
                {
                    "request_id": request_id,
                    "request": request.__dict__,
                    "results": workflow_results,
                    "completed_at": datetime.now().isoformat(),
                }
            )

            return {
                "success": True,
                "request_id": request_id,
                "workflow_results": workflow_results,
                "summary": self._generate_workflow_summary(workflow_results),
            }

        except Exception as e:
            request.status = "failed"
            return {"success": False, "error": str(e)}

    async def _execute_analysis_phase(self, request: DesignRequest) -> Dict[str, Any]:
        """Execute the analysis phase using Business Analyst"""

        task = DevelopmentTask(
            id=f"{request.id}_analysis",
            title=f"Analyze: {request.title}",
            description=f"""
            Analyze this design request:

            Description: {request.description}
            Requirements: {request.requirements}
            Constraints: {request.constraints}
            Context: {request.context}

            Provide:
            1. Stakeholder analysis
            2. Functional requirements breakdown
            3. Non-functional requirements
            4. Risk assessment
            5. Success criteria
            """,
            assigned_agent=AgentRole.ANALYST.value,
            status=TaskStatus.PENDING,
            priority=request.priority,
            dependencies=[],
            created_at=datetime.now(),
        )

        analyst = self.team.team[AgentRole.ANALYST.value]
        return await analyst.execute_task(task)

    async def _execute_architecture_phase(
        self, request: DesignRequest, analysis_results: Dict
    ) -> Dict[str, Any]:
        """Execute the architecture design phase using AI Architect"""

        task = DevelopmentTask(
            id=f"{request.id}_architecture",
            title=f"Design Architecture: {request.title}",
            description=f"""
            Based on the analysis results, design the system architecture:

            Original Request: {request.description}
            Analysis Results: {analysis_results.get('details', {})}

            Complexity Level: {request.complexity.value}

            Provide:
            1. High-level architecture decisions
            2. Component design
            3. Integration patterns
            4. Technology recommendations
            5. Technical specifications
            """,
            assigned_agent=AgentRole.ARCHITECT.value,
            status=TaskStatus.PENDING,
            priority=request.priority,
            dependencies=[],
        )

        architect = self.team.team[AgentRole.ARCHITECT.value]
        return await architect.execute_task(task)

    async def _execute_specification_phase(
        self, request: DesignRequest, arch_results: Dict
    ) -> Dict[str, Any]:
        """Execute the specification phase using Frontend and Backend developers"""

        # Frontend specifications
        frontend_task = DevelopmentTask(
            id=f"{request.id}_frontend_spec",
            title=f"Frontend Specifications: {request.title}",
            description=f"""
            Create detailed frontend specifications based on architecture:

            Architecture: {arch_results.get('details', {})}

            Provide:
            1. UI/UX design specifications
            2. Component hierarchy
            3. User interaction flows
            4. Frontend technology stack
            5. Responsive design requirements
            """,
            assigned_agent=AgentRole.FRONTEND_DEV.value,
            status=TaskStatus.PENDING,
            priority=request.priority,
            dependencies=[],
        )

        # Backend specifications
        backend_task = DevelopmentTask(
            id=f"{request.id}_backend_spec",
            title=f"Backend Specifications: {request.title}",
            description=f"""
            Create detailed backend specifications based on architecture:

            Architecture: {arch_results.get('details', {})}

            Provide:
            1. API specifications
            2. Database schema
            3. Business logic flows
            4. Security requirements
            5. Integration endpoints
            """,
            assigned_agent=AgentRole.BACKEND_DEV.value,
            status=TaskStatus.PENDING,
            priority=request.priority,
            dependencies=[],
        )

        # Execute both in parallel
        frontend_dev = self.team.team[AgentRole.FRONTEND_DEV.value]
        backend_dev = self.team.team[AgentRole.BACKEND_DEV.value]

        frontend_results, backend_results = await asyncio.gather(
            frontend_dev.execute_task(frontend_task),
            backend_dev.execute_task(backend_task),
        )

        return {"frontend": frontend_results, "backend": backend_results}

    async def _execute_implementation_plan(
        self, request: DesignRequest, spec_results: Dict
    ) -> Dict[str, Any]:
        """Create detailed implementation plan"""

        task = DevelopmentTask(
            id=f"{request.id}_implementation_plan",
            title=f"Implementation Plan: {request.title}",
            description=f"""
            Create detailed implementation plan based on specifications:

            Frontend Specs: {spec_results.get('frontend', {}).get('details', {})}
            Backend Specs: {spec_results.get('backend', {}).get('details', {})}

            Provide:
            1. Step-by-step implementation tasks
            2. Task dependencies
            3. Resource requirements
            4. Timeline estimates
            5. Testing strategy
            """,
            assigned_agent=AgentRole.DEVOPS.value,
            status=TaskStatus.PENDING,
            priority=request.priority,
            dependencies=[],
        )

        devops = self.team.team[AgentRole.DEVOPS.value]
        return await devops.execute_task(task)

    async def _execute_review_phase(
        self, request: DesignRequest, all_results: Dict
    ) -> Dict[str, Any]:
        """Execute comprehensive review phase"""

        task = DevelopmentTask(
            id=f"{request.id}_review",
            title=f"Design Review: {request.title}",
            description=f"""
            Review the complete design package:

            Analysis: {all_results.get('analysis', {}).get('details', {})}
            Architecture: {all_results.get('architecture', {}).get('details', {})}
            Specifications: {all_results.get('specification', {})}
            Implementation Plan: {all_results.get('implementation_plan', {}).get('details', {})}

            Provide:
            1. Design quality assessment
            2. Risk analysis
            3. Recommendations for improvement
            4. Final approval/rejection with reasoning
            5. Next steps
            """,
            assigned_agent=AgentRole.TESTER.value,
            status=TaskStatus.PENDING,
            priority=request.priority,
            dependencies=[],
        )

        tester = self.team.team[AgentRole.TESTER.value]
        return await tester.execute_task(task)

    def _generate_workflow_summary(
        self, workflow_results: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Generate a summary of the workflow results"""

        return {
            "phases_completed": len(workflow_results),
            "success_rate": sum(
                1 for r in workflow_results.values() if r.get("status") == "completed"
            )
            / len(workflow_results),
            "key_decisions": self._extract_key_decisions(workflow_results),
            "estimated_effort": self._estimate_effort(workflow_results),
            "next_steps": self._extract_next_steps(workflow_results),
        }

    def _extract_key_decisions(self, results: Dict) -> List[str]:
        """Extract key decisions from workflow results"""
        decisions = []

        # Extract from architecture
        arch_details = (
            results.get("architecture", {})
            .get("details", {})
            .get("architecture_decisions", [])
        )
        if isinstance(arch_details, list):
            decisions.extend(arch_details[:3])  # Top 3 decisions

        return decisions

    def _estimate_effort(self, results: Dict) -> str:
        """Estimate implementation effort"""
        complexity_factors = {
            "simple": "2-4 hours",
            "moderate": "1-2 days",
            "complex": "3-5 days",
            "critical": "1-2 weeks",
        }

        # This is a simplified estimation - in real implementation would be more sophisticated
        return complexity_factors.get("moderate", "1-2 days")

    def _extract_next_steps(self, results: Dict) -> List[str]:
        """Extract next steps from workflow results"""
        review_details = results.get("review", {}).get("details", {})

        if isinstance(review_details, dict):
            return review_details.get("next_steps", ["Begin implementation"])

        return ["Begin implementation"]

    def get_design_history(self) -> List[Dict]:
        """Get the history of all completed designs"""
        return self.design_history

    def get_active_requests(self) -> Dict[str, DesignRequest]:
        """Get all active design requests"""
        return self.active_requests


# Global instance for easy access
design_manager = DesignWorkflowManager(PROJECT_ROOT)
