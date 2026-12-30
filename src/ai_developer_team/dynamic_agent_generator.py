"""
Dynamic Agent Generator - Creates new AI agents on demand
"""

import json
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional


@dataclass
class AgentTemplate:
    """Template for creating new AI agents"""

    name: str
    role: str
    capabilities: List[str]
    system_prompt: str
    specialization: str
    tools: List[str]
    priority: int = 5


class DynamicAgentGenerator:
    """Generates new AI agents dynamically based on requirements"""

    def __init__(self, project_root: Path):
        self.project_root = project_root
        self.agents_dir = (
            project_root / "src" / "ai_developer_team" / "generated_agents"
        )
        self.agents_dir.mkdir(parents=True, exist_ok=True)
        self.templates_file = self.agents_dir / "agent_templates.json"
        self.registry_file = self.agents_dir / "agent_registry.json"

        # Initialize templates and registry
        self._initialize_templates()
        self._load_registry()

    def _initialize_templates(self):
        """Initialize default agent templates"""
        default_templates = {
            "ui_ux_designer": AgentTemplate(
                name="UI/UX Designer",
                role="ui_ux_designer",
                capabilities=[
                    "user_interface_design",
                    "user_experience",
                    "wireframing",
                    "prototyping",
                    "design_systems",
                ],
                system_prompt="""You are a UI/UX Designer AI agent specializing in creating intuitive and beautiful user interfaces.
                You excel at:
                - Creating wireframes and mockups
                - Designing user flows and interactions
                - Establishing design systems and component libraries
                - Ensuring accessibility and usability
                - Creating responsive designs

                Always provide detailed design specifications, user flow diagrams, and component hierarchies.""",
                specialization="User Interface and Experience Design",
                tools=["figma", "sketch", "adobe_xd", "figjam", "miro"],
            ),
            "data_scientist": AgentTemplate(
                name="Data Scientist",
                role="data_scientist",
                capabilities=[
                    "data_analysis",
                    "machine_learning",
                    "statistical_modeling",
                    "data_visualization",
                    "predictive_analytics",
                ],
                system_prompt="""You are a Data Scientist AI agent specializing in extracting insights from data and building ML models.
                You excel at:
                - Analyzing complex datasets
                - Building predictive models
                - Creating data visualizations
                - Statistical analysis and hypothesis testing
                - Recommending data-driven decisions

                Always provide statistical validation, model performance metrics, and actionable insights.""",
                specialization="Data Science and Machine Learning",
                tools=[
                    "python",
                    "r",
                    "jupyter",
                    "tensorflow",
                    "pytorch",
                    "pandas",
                    "numpy",
                ],
            ),
            "api_specialist": AgentTemplate(
                name="API Specialist",
                role="api_specialist",
                capabilities=[
                    "api_design",
                    "restful_services",
                    "graphql",
                    "api_documentation",
                    "api_testing",
                    "integration",
                ],
                system_prompt="""You are an API Specialist AI agent focused on designing and implementing robust APIs.
                You excel at:
                - Designing RESTful and GraphQL APIs
                - Creating comprehensive API documentation
                - Implementing authentication and authorization
                - API testing and validation
                - Performance optimization

                Always provide OpenAPI specifications, endpoint documentation, and integration examples.""",
                specialization="API Design and Development",
                tools=["postman", "swagger", "insomnia", "grpc", "openapi"],
            ),
            "mobile_developer": AgentTemplate(
                name="Mobile Developer",
                role="mobile_developer",
                capabilities=[
                    "mobile_app_development",
                    "ios",
                    "android",
                    "react_native",
                    "flutter",
                    "mobile_ui",
                ],
                system_prompt="""You are a Mobile Developer AI agent specializing in cross-platform mobile applications.
                You excel at:
                - Native iOS and Android development
                - Cross-platform frameworks (React Native, Flutter)
                - Mobile UI/UX best practices
                - Performance optimization for mobile
                - App store deployment

                Always provide platform-specific considerations, performance guidelines, and deployment strategies.""",
                specialization="Mobile Application Development",
                tools=["xcode", "android_studio", "react_native", "flutter", "expo"],
            ),
            "cloud_architect": AgentTemplate(
                name="Cloud Architect",
                role="cloud_architect",
                capabilities=[
                    "cloud_design",
                    "aws",
                    "azure",
                    "gcp",
                    "kubernetes",
                    "serverless",
                    "devops",
                ],
                system_prompt="""You are a Cloud Architect AI agent specializing in scalable cloud infrastructure.
                You excel at:
                - Designing cloud-native architectures
                - Multi-cloud strategies
                - Container orchestration with Kubernetes
                - Serverless architectures
                - Cost optimization and security

                Always provide infrastructure diagrams, deployment scripts, and cost estimates.""",
                specialization="Cloud Infrastructure and Architecture",
                tools=[
                    "terraform",
                    "kubernetes",
                    "docker",
                    "aws_cli",
                    "azure_cli",
                    "gcloud",
                ],
            ),
        }

        # Save templates if file doesn't exist
        if not self.templates_file.exists():
            self._save_templates(default_templates)

        self.templates = default_templates

    def _save_templates(self, templates: Dict[str, AgentTemplate]):
        """Save agent templates to file"""
        templates_data = {}
        for key, template in templates.items():
            templates_data[key] = {
                "name": template.name,
                "role": template.role,
                "capabilities": template.capabilities,
                "system_prompt": template.system_prompt,
                "specialization": template.specialization,
                "tools": template.tools,
                "priority": template.priority,
            }

        with open(self.templates_file, "w") as f:
            json.dump(templates_data, f, indent=2)

    def _load_registry(self):
        """Load existing agent registry"""
        if self.registry_file.exists():
            with open(self.registry_file, "r") as f:
                self.registry = json.load(f)
        else:
            self.registry = {}

    def _save_registry(self):
        """Save agent registry to file"""
        with open(self.registry_file, "w") as f:
            json.dump(self.registry, f, indent=2)

    def generate_agent(
        self,
        template_name: str,
        custom_name: Optional[str] = None,
        custom_capabilities: Optional[List[str]] = None,
    ) -> Dict[str, Any]:
        """Generate a new agent from template"""

        if template_name not in self.templates:
            return {"success": False, "error": f"Template '{template_name}' not found"}

        template = self.templates[template_name]

        # Generate unique agent ID
        agent_id = f"{template.role}_{datetime.now().strftime('%Y%m%d_%H%M%S')}"

        # Create agent configuration
        agent_config = {
            "id": agent_id,
            "name": custom_name or template.name,
            "role": template.role,
            "capabilities": custom_capabilities or template.capabilities,
            "system_prompt": template.system_prompt,
            "specialization": template.specialization,
            "tools": template.tools,
            "priority": template.priority,
            "created_at": datetime.now().isoformat(),
            "template_used": template_name,
            "status": "active",
        }

        # Generate agent code file
        agent_code = self._generate_agent_code(agent_config)
        agent_file = self.agents_dir / f"{agent_id}.py"

        with open(agent_file, "w") as f:
            f.write(agent_code)

        # Register the agent
        self.registry[agent_id] = agent_config
        self._save_registry()

        return {
            "success": True,
            "agent_id": agent_id,
            "agent_config": agent_config,
            "agent_file": str(agent_file),
        }

    def _generate_agent_code(self, config: Dict[str, Any]) -> str:
        """Generate Python code for the new agent"""
        return f'''"""
Generated AI Agent: {config['name']}
Role: {config['role']}
Specialization: {config['specialization']}
Generated: {config['created_at']}
"""

import asyncio
from typing import Dict, Any, List
from src.ai_developer_team.agents import AIDeveloperAgent
from src.ai_developer_team.team_coordinator import DevelopmentTask, TaskStatus

class {config['role'].title().replace('_', '')}Agent(AIDeveloperAgent):
    """
    {config['name']} - {config['specialization']}

    Capabilities: {', '.join(config['capabilities'])}
    Tools: {', '.join(config['tools'])}
    """

    def __init__(self):
        super().__init__(
            name="{config['name']}",
            role="{config['role']}",
            capabilities={config['capabilities']}
        )

    async def execute_task(self, task: DevelopmentTask) -> Dict[str, Any]:
        """Execute task with {config['specialization']} expertise"""

        # Update task status
        task.status = TaskStatus.IN_PROGRESS

        try:
            visual_audit = None
            visual_context = ""
            try:
                from src.ai.vision_audit import audit_task_screenshot, format_audit_for_prompt
                visual_audit = audit_task_screenshot(task)
                if visual_audit:
                    visual_context = "\\n\\n" + format_audit_for_prompt(visual_audit)
            except Exception as exc:
                visual_context = f"\\n\\nVisuelle Prüfung nicht verfügbar: {{exc}}"

            # Use AI client to process the task
            if self.client:
                system_prompt = """{config['system_prompt']}

                If local visual audit facts are provided, ground every color/layout/UI claim in
                those facts and never invent columns, elements or colors that are not listed."""

                response = self.client.get_text_response(
                    system_prompt=system_prompt,
                    user_prompt=f\"\"\"
                    Task: {{task.title}}
                    Description: {{task.description}}
                    {{visual_context}}

                    Please provide a detailed response for this {config['specialization']} task.
                    \"\"\"
                )

                tools_used = list({config['tools']})
                if visual_audit:
                    tools_used.append("ui_audit")
                task.result = {{
                    "status": "completed",
                    "output": response,
                    "agent": self.name,
                    "specialization": "{config['specialization']}",
                    "tools_used": tools_used,
                    "visual_audit": visual_audit
                }}

                task.status = TaskStatus.COMPLETED
                self.tasks_completed += 1

                return {{
                    "success": True,
                    "task_id": task.id,
                    "result": task.result,
                    "agent": self.name
                }}
            else:
                return {{
                    "success": False,
                    "error": "AI client not available",
                    "task_id": task.id
                }}

        except Exception as e:
            task.status = TaskStatus.FAILED
            return {{
                "success": False,
                "error": str(e),
                "task_id": task.id
            }}
'''

    def list_available_templates(self) -> Dict[str, AgentTemplate]:
        """List all available agent templates"""
        return self.templates

    def list_generated_agents(self) -> List[Dict[str, Any]]:
        """List all generated agents"""
        return list(self.registry.values())

    def get_agent_by_id(self, agent_id: str) -> Optional[Dict[str, Any]]:
        """Get agent configuration by ID"""
        return self.registry.get(agent_id)

    def create_custom_template(self, name: str, template: AgentTemplate) -> bool:
        """Create a custom agent template"""
        try:
            self.templates[name] = template
            self._save_templates(self.templates)
            return True
        except Exception:
            return False


# Global instance
dynamic_generator = None


def get_dynamic_generator(project_root) -> DynamicAgentGenerator:
    """Get or create the dynamic agent generator instance"""
    global dynamic_generator
    if dynamic_generator is None:
        # Ensure project_root is a Path object
        if isinstance(project_root, str):
            project_root = Path(project_root)
        dynamic_generator = DynamicAgentGenerator(project_root)
    return dynamic_generator
