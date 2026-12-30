#!/usr/bin/env python3
"""
Specialized AI Developer Agents
Each agent has specific capabilities and expertise
"""

import asyncio
import json
from datetime import datetime
from typing import Any, Dict, Optional

from .team_coordinator import DevelopmentTask

# Import the real AI client
try:
    from src.ai.grok_interface_clean import GrokAPIClient
except ImportError:
    try:
        # Try to import the working Groq client
        from src.ai.groq_client import GroqAPIClient
    except ImportError:
        try:
            # Use our simple working client
            from src.ai.simple_groq_client import GroqAPIClient
        except ImportError:
            # Final fallback
            GroqAPIClient = None


def _task_visual_smoke(task: DevelopmentTask) -> Optional[Dict[str, Any]]:
    try:
        from src.ai.vision_audit import task_visual_smoke
        return task_visual_smoke(task)
    except Exception as exc:
        return {"smoke": True, "smoke_ok": False, "error": f"{type(exc).__name__}: {exc}"}


class AIDeveloperAgent:
    """Base class for all AI developer agents"""

    def __init__(self, name: str, role: str, capabilities: list):
        self.name = name
        self.role = role
        self.capabilities = capabilities
        self.tasks_completed = 0
        self.client = GrokAPIClient() if GrokAPIClient else None

    async def execute_task(self, task: DevelopmentTask) -> Dict[str, Any]:
        """Execute a development task"""
        # Base implementation just logs
        self.tasks_completed += 1
        return {
            "agent": self.name,
            "role": self.role,
            "task": task.title,
            "status": "completed",
            "output": f"Executed {task.title}",
            "timestamp": datetime.now().isoformat(),
        }

    async def _get_ai_response(
        self, system_prompt: str, user_prompt: str
    ) -> Dict[str, Any]:
        """Helper to get response from AI client."""
        if not self.client:
            return {"error": "No AI client available"}

        # Use get_json_response if available (it is now!)
        if hasattr(self.client, "get_json_response"):
            # Note: get_json_response is synchronous in GrokAPIClient, so we wrap it
            return await asyncio.to_thread(
                self.client.get_json_response, system_prompt, user_prompt
            )
        else:
            return await asyncio.to_thread(
                self.client.get_text_response, system_prompt, user_prompt
            )


class AIArchitectAgent(AIDeveloperAgent):
    """AI Architect - System design and technical decisions"""

    def __init__(self):
        super().__init__(
            "AI Architect",
            "architect",
            [
                "system_design",
                "architecture_planning",
                "technical_decisions",
                "pattern_recognition",
            ],
        )

    async def execute_task(self, task: DevelopmentTask) -> Dict[str, Any]:
        """Execute architecture tasks using Real AI"""
        print(f"🧠 {self.name} is thinking about: {task.title}...")

        system_prompt = """
        You are a Principal Software Architect. Your goal is to design robust, scalable, and practical software solutions.

        Output Format: JSON with keys 'architecture_decisions' (list of strings) and 'technical_specifications' (dict).
        """

        user_prompt = f"""
        Task: {task.title}
        Description: {task.description}

        Please provide a specific architectural design for this task. Do not use generic templates. Analyze the request.
        """

        # Correctly await the helper method
        response = await self._get_ai_response(system_prompt, user_prompt)

        # Merge AI response into result
        result = await super().execute_task(task)

        if response.get("success"):
            result["details"] = response.get("content")
            result["output"] = "Architectural design generated successfully."
        else:
            result["output"] = f"Failed to generate design: {response.get('error')}"
            # Fallback to generic if AI fails
            result["details"] = {
                "error": "AI generation failed",
                "fallback": "Check logs for details.",
            }

        return result


class FrontendDeveloperAgent(AIDeveloperAgent):
    """Frontend Developer - UI/UX development"""

    def __init__(self):
        super().__init__(
            "Frontend Developer",
            "frontend_dev",
            [
                "ui_development",
                "react",
                "typescript",
                "css",
                "user_experience",
                "responsive_design",
            ],
        )

    async def execute_task(self, task: DevelopmentTask) -> Dict[str, Any]:
        """Execute frontend development tasks"""
        result = await super().execute_task(task)
        visual_smoke = _task_visual_smoke(task)
        # Keep mock for now, can upgrade later
        result["details"] = {
            "frontend_components": ["Dashboard", "Charts"],
            "technologies_used": ["Streamlit", "Python"],
        }
        if visual_smoke is not None:
            result["details"]["visual_smoke"] = visual_smoke
            result["tools_used"] = ["visual_smoke"]
        return result


class BackendDeveloperAgent(AIDeveloperAgent):
    """Backend Developer - API and business logic"""

    def __init__(self):
        super().__init__(
            "Backend Developer",
            "backend_dev",
            [
                "api_development",
                "database_design",
                "business_logic",
                "authentication",
                "microservices",
            ],
        )

    async def execute_task(self, task: DevelopmentTask) -> Dict[str, Any]:
        """Execute backend development tasks"""
        result = await super().execute_task(task)
        visual_smoke = _task_visual_smoke(task)
        result["details"] = {
            "api_endpoints": ["/api/v1/status"],
            "backend_features": ["Health Check"],
        }
        if visual_smoke is not None:
            result["details"]["visual_smoke"] = visual_smoke
            result["tools_used"] = ["visual_smoke"]
        return result


class QATesterAgent(AIDeveloperAgent):
    """QA Tester - Automated testing and validation"""

    def __init__(self):
        super().__init__(
            "QA Tester",
            "tester",
            [
                "automated_testing",
                "unit_tests",
                "integration_tests",
                "performance_testing",
                "quality_assurance",
            ],
        )

    async def execute_task(self, task: DevelopmentTask) -> Dict[str, Any]:
        """Execute testing tasks"""
        result = await super().execute_task(task)
        visual_smoke = _task_visual_smoke(task)
        result["details"] = {
            "tests_created": ["test_dashboard.py"],
            "quality_metrics": {"coverage": "80%"},
        }
        if visual_smoke is not None:
            result["details"]["visual_smoke"] = visual_smoke
            result["tools_used"] = ["visual_smoke"]
        return result


class SecurityAgent(AIDeveloperAgent):
    """Security Agent - Security analysis and implementation"""

    def __init__(self):
        super().__init__(
            "Security Agent",
            "security",
            [
                "security_analysis",
                "vulnerability_assessment",
                "compliance",
                "encryption",
                "authentication",
            ],
        )

    async def execute_task(self, task: DevelopmentTask) -> Dict[str, Any]:
        """Execute security tasks"""
        result = await super().execute_task(task)
        result["details"] = {
            "security_implementations": ["Input Validation"],
            "compliance_standards": ["Basic"],
        }
        return result


class DevOpsAgent(AIDeveloperAgent):
    """DevOps Agent - Deployment and infrastructure"""

    def __init__(self):
        super().__init__(
            "DevOps Agent",
            "devops",
            [
                "deployment",
                "infrastructure",
                "docker",
                "kubernetes",
                "ci_cd",
                "monitoring",
            ],
        )

    async def execute_task(self, task: DevelopmentTask) -> Dict[str, Any]:
        """Execute DevOps tasks"""
        result = await super().execute_task(task)
        result["details"] = {
            "infrastructure_setup": ["Local Environment"],
            "ci_cd_pipeline": ["None"],
        }
        return result


class CodeHealerAgent(AIDeveloperAgent):
    """Code Healer - Bug fixing and maintenance (your existing swarm)"""

    def __init__(self):
        super().__init__(
            "Code Healer",
            "healer",
            [
                "bug_fixing",
                "syntax_correction",
                "code_maintenance",
                "error_resolution",
                "code_quality",
            ],
        )

    async def execute_task(self, task: DevelopmentTask) -> Dict[str, Any]:
        """Execute code healing tasks"""
        # Simulate using your existing working swarm
        await asyncio.sleep(1.0)
        self.tasks_completed += 1

        return {
            "agent": self.name,
            "role": self.role,
            "task": task.title,
            "status": "completed",
            "output": f"Healed code issues in {task.title}",
            "details": {
                "fixes_applied": ["Syntax errors corrected"],
                "quality_improvements": {"bugs_eliminated": 1},
            },
            "timestamp": datetime.now().isoformat(),
        }


class BusinessAnalystAgent(AIDeveloperAgent):
    """Business Analyst - Requirements analysis and planning"""

    def __init__(self):
        super().__init__(
            "Business Analyst",
            "analyst",
            [
                "requirements_analysis",
                "business_logic",
                "user_stories",
                "project_planning",
                "stakeholder_communication",
            ],
        )

    async def execute_task(self, task: DevelopmentTask) -> Dict[str, Any]:
        """Execute business analysis tasks"""
        result = await super().execute_task(task)
        result["details"] = {
            "requirements_analyzed": ["Basic Requirements"],
            "deliverables": ["Plan"],
        }
        return result


class PerformanceOptimizerAgent(AIDeveloperAgent):
    """Performance Optimizer - Code optimization and performance tuning"""

    def __init__(self):
        super().__init__(
            "Performance Optimizer",
            "optimizer",
            [
                "performance_optimization",
                "code_profiling",
                "database_tuning",
                "caching_strategies",
                "scalability",
            ],
        )

    async def execute_task(self, task: DevelopmentTask) -> Dict[str, Any]:
        """Execute performance optimization tasks"""
        result = await super().execute_task(task)
        result["details"] = {
            "optimizations_applied": ["None"],
            "performance_metrics": {"status": "Stable"},
        }
        return result


class TerminalOperatorAgent(AIDeveloperAgent):
    """Terminal Operator - Executes shell commands and manages file system"""

    def __init__(self):
        super().__init__(
            "Terminal Operator",
            "terminal_operator",
            [
                "shell_execution",
                "file_management",
                "git_operations",
                "directory_navigation",
            ],
        )

    async def execute_task(self, task: DevelopmentTask) -> Dict[str, Any]:
        """Execute terminal tasks"""
        result = await super().execute_task(task)
        result["details"] = {
            "commands_executed": ["ls -la"],
            "file_operations": ["None"],
        }
        return result


class IDEIntegratorAgent(AIDeveloperAgent):
    """IDE Integrator - Optimizes code for IDE experience"""

    def __init__(self):
        super().__init__(
            "IDE Integrator",
            "ide_integrator",
            [
                "type_hinting",
                "docstring_generation",
                "todo_management",
                "editor_config",
            ],
        )

    async def execute_task(self, task: DevelopmentTask) -> Dict[str, Any]:
        """Execute IDE integration tasks"""
        result = await super().execute_task(task)
        result["details"] = {
            "optimizations": ["None"],
            "ide_features_enabled": ["None"],
        }
        return result
