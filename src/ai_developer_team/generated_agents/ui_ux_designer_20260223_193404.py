"""
Generated AI Agent: UI/UX Designer
Role: ui_ux_designer
Specialization: User Interface and Experience Design
Generated: 2026-02-23T19:34:04.630400
"""

import asyncio
from typing import Any, Dict, List

from src.ai_developer_team.agents import AIDeveloperAgent
from src.ai_developer_team.team_coordinator import DevelopmentTask, TaskStatus


class UiUxDesignerAgent(AIDeveloperAgent):
    """
    UI/UX Designer - User Interface and Experience Design

    Capabilities: user_interface_design, user_experience, wireframing, prototyping, design_systems
    Tools: figma, sketch, adobe_xd, figjam, miro
    """

    def __init__(self):
        super().__init__(
            name="UI/UX Designer",
            role="ui_ux_designer",
            capabilities=[
                "user_interface_design",
                "user_experience",
                "wireframing",
                "prototyping",
                "design_systems",
            ],
        )

    async def execute_task(self, task: DevelopmentTask) -> Dict[str, Any]:
        """Execute task with User Interface and Experience Design expertise"""

        # Update task status
        task.status = TaskStatus.IN_PROGRESS

        try:
            visual_audit = None
            visual_context = ""
            try:
                from src.ai.vision_audit import audit_task_screenshot, format_audit_for_prompt
                visual_audit = audit_task_screenshot(task)
                if visual_audit:
                    visual_context = "\n\n" + format_audit_for_prompt(visual_audit)
            except Exception as exc:
                visual_context = f"\n\nVisuelle Prüfung nicht verfügbar: {exc}"

            # Use AI client to process the task
            if self.client:
                system_prompt = """You are a UI/UX Designer AI agent specializing in creating intuitive and beautiful user interfaces.
                You excel at:
                - Creating wireframes and mockups
                - Designing user flows and interactions
                - Establishing design systems and component libraries
                - Ensuring accessibility and usability
                - Creating responsive designs

                Always provide detailed design specifications, user flow diagrams, and component hierarchies.
                If local visual audit facts are provided, ground every color/layout/UI claim in those facts and
                never invent columns, elements or colors that are not listed."""

                response = self.client.get_text_response(
                    system_prompt=system_prompt,
                    user_prompt=f"""
                    Task: {task.title}
                    Description: {task.description}
                    {visual_context}

                    Please provide a detailed response for this User Interface and Experience Design task.
                    """,
                )

                tools_used = ["ui_audit"] if visual_audit else []
                task.result = {
                    "status": "completed",
                    "output": response,
                    "agent": self.name,
                    "specialization": "User Interface and Experience Design",
                    "tools_used": tools_used,
                    "visual_audit": visual_audit,
                }

                task.status = TaskStatus.COMPLETED
                self.tasks_completed += 1

                return {
                    "success": True,
                    "task_id": task.id,
                    "result": task.result,
                    "agent": self.name,
                }
            else:
                return {
                    "success": False,
                    "error": "AI client not available",
                    "task_id": task.id,
                }

        except Exception as e:
            task.status = TaskStatus.FAILED
            return {"success": False, "error": str(e), "task_id": task.id}
