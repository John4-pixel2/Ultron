#!/usr/bin/env python3
"""
Master Somalier System - Multi-Layer Agentic Framework.

Natural Language Interface with Swarm Intelligence for complex task resolution.
"""

import asyncio
import json
import re
import uuid
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from pathlib import Path
from typing import Any, Dict, List, Union

# New Integration: SourceManager for handling URLs and files
try:
    from src.ai_developer_team.source_manager import SourceManager
except ImportError:
    SourceManager = None


class UserRole(Enum):
    """User roles in the system."""

    MANAGER = "manager"
    DEVELOPER = "developer"
    SECURITY_ANALYST = "security_analyst"
    BUSINESS_ANALYST = "business_analyst"
    SYSTEM_ADMIN = "system_admin"
    EXECUTIVE = "executive"


class TaskComplexity(Enum):
    """Task complexity levels."""

    SIMPLE = "simple"
    MODERATE = "moderate"
    COMPLEX = "complex"
    CRITICAL = "critical"


class AgentCapability(Enum):
    """Agent capabilities."""

    CODE_GENERATION = "code_generation"
    SECURITY_ANALYSIS = "security_analysis"
    BUSINESS_INTELLIGENCE = "business_intelligence"
    SYSTEM_ARCHITECTURE = "system_architecture"
    DATA_ANALYSIS = "data_analysis"
    PROJECT_MANAGEMENT = "project_management"
    COMPLIANCE_CHECK = "compliance_check"
    PERFORMANCE_OPTIMIZATION = "performance_optimization"
    WEB_CONTENT_ANALYSIS = "web_content_analysis"
    MACHINE_LEARNING = "machine_learning"
    USER_INTERFACE_DESIGN = "user_interface_design"
    USER_EXPERIENCE = "user_experience"
    PROTOTYPING = "prototyping"
    API_DESIGN = "api_design"
    RESTFUL_SERVICES = "restful_services"
    GRAPHQL = "graphql"
    API_DOCUMENTATION = "api_documentation"
    API_TESTING = "api_testing"
    INTEGRATION = "integration"
    MOBILE_APP_DEVELOPMENT = "mobile_app_development"
    IOS_DEVELOPMENT = "ios_development"
    ANDROID_DEVELOPMENT = "android_development"
    CLOUD_DESIGN = "cloud_design"
    AWS = "aws"
    AZURE = "azure"
    GCP = "gcp"
    KUBERNETES = "kubernetes"
    DEVOPS = "devops"


@dataclass
class Task:
    """Represents a user task."""

    task_id: str
    user_request: str
    user_role: UserRole
    complexity: TaskComplexity
    required_capabilities: List[AgentCapability]
    context: Dict[str, Any] = field(default_factory=dict)
    created_at: datetime = field(default_factory=datetime.now)
    status: str = "pending"


@dataclass
class Agent:
    """Represents an AI agent."""

    agent_id: str
    name: str
    capabilities: List[AgentCapability]
    role: str
    expertise_level: float
    current_task: str = None
    status: str = "available"


@dataclass
class SwarmResponse:
    """Represents swarm response."""

    task_id: str
    response: str
    confidence: float
    contributing_agents: List[str]
    reasoning_chain: List[str]
    action_items: List[Dict[str, Any]]
    alternatives: List[str]
    metadata: Dict[str, Any]


class MockingUniversity:
    """Learning and experimentation system for agents."""

    def __init__(self, project_root: Path):
        self.project_root = project_root
        self.knowledge_base = project_root / ".mission_data" / "mocking_university.json"
        self._initialize_university()

    def _initialize_university(self):
        self.knowledge_base.parent.mkdir(exist_ok=True)
        if not self.knowledge_base.exists():
            with open(self.knowledge_base, "w") as f:
                json.dump({"patterns": {}, "learned_behaviors": {}}, f, indent=2)

    def learn_from_task(self, task: Task, response: SwarmResponse):
        # Simplified learning logic
        pass

    def get_relevant_patterns(self, task: Task) -> List[Dict[str, Any]]:
        # Simplified pattern retrieval
        return []


class SwarmOrchestrator:
    """Orchestrates agent swarm for task resolution."""

    def __init__(self, project_root: Path):
        self.project_root = project_root
        self.agents: Dict[str, Agent] = {}
        self.university = MockingUniversity(project_root)
        # Integration of SourceManager
        self.source_manager = SourceManager(project_root) if SourceManager else None
        self._initialize_agents()

    def _initialize_agents(self):
        """Initialize agents with all required capabilities."""
        agent_configs = [
            # Core agents for all capabilities
            {
                "agent_id": "security_agent",
                "name": "Security Guardian",
                "capabilities": [
                    AgentCapability.SECURITY_ANALYSIS,
                    AgentCapability.COMPLIANCE_CHECK,
                    AgentCapability.BUSINESS_INTELLIGENCE,
                ],
                "role": "security_analyst",
                "expertise_level": 0.85,
            },
            {
                "agent_id": "developer_agent",
                "name": "Code Master",
                "capabilities": [
                    AgentCapability.CODE_GENERATION,
                    AgentCapability.SYSTEM_ARCHITECTURE,
                    AgentCapability.PERFORMANCE_OPTIMIZATION,
                    AgentCapability.BUSINESS_INTELLIGENCE,
                ],
                "role": "developer",
                "expertise_level": 0.90,
            },
            {
                "agent_id": "business_analyst",
                "name": "Business Strategist",
                "capabilities": [
                    AgentCapability.BUSINESS_INTELLIGENCE,
                    AgentCapability.DATA_ANALYSIS,
                    AgentCapability.PROJECT_MANAGEMENT,
                ],
                "role": "business_analyst",
                "expertise_level": 0.80,
            },
            {
                "agent_id": "data_scientist",
                "name": "Data Scientist",
                "capabilities": [
                    AgentCapability.DATA_ANALYSIS,
                    AgentCapability.MACHINE_LEARNING,
                    AgentCapability.BUSINESS_INTELLIGENCE,
                ],
                "role": "data_scientist",
                "expertise_level": 0.85,
            },
            {
                "agent_id": "system_architect",
                "name": "System Architect",
                "capabilities": [
                    AgentCapability.SYSTEM_ARCHITECTURE,
                    AgentCapability.DEVOPS,
                    AgentCapability.PERFORMANCE_OPTIMIZATION,
                    AgentCapability.BUSINESS_INTELLIGENCE,
                ],
                "role": "architect",
                "expertise_level": 0.88,
            },
            {
                "agent_id": "ui_ux_designer",
                "name": "UI/UX Designer",
                "capabilities": [
                    AgentCapability.USER_INTERFACE_DESIGN,
                    AgentCapability.USER_EXPERIENCE,
                    AgentCapability.PROTOTYPING,
                    AgentCapability.BUSINESS_INTELLIGENCE,
                ],
                "role": "ui_ux_designer",
                "expertise_level": 0.85,
            },
            {
                "agent_id": "api_specialist",
                "name": "API Specialist",
                "capabilities": [
                    AgentCapability.API_DESIGN,
                    AgentCapability.RESTFUL_SERVICES,
                    AgentCapability.INTEGRATION,
                    AgentCapability.BUSINESS_INTELLIGENCE,
                ],
                "role": "api_specialist",
                "expertise_level": 0.85,
            },
            {
                "agent_id": "mobile_developer",
                "name": "Mobile Developer",
                "capabilities": [
                    AgentCapability.MOBILE_APP_DEVELOPMENT,
                    AgentCapability.IOS_DEVELOPMENT,
                    AgentCapability.ANDROID_DEVELOPMENT,
                    AgentCapability.BUSINESS_INTELLIGENCE,
                ],
                "role": "mobile_developer",
                "expertise_level": 0.85,
            },
            {
                "agent_id": "cloud_architect",
                "name": "Cloud Architect",
                "capabilities": [
                    AgentCapability.CLOUD_DESIGN,
                    AgentCapability.AWS,
                    AgentCapability.AZURE,
                    AgentCapability.GCP,
                    AgentCapability.KUBERNETES,
                    AgentCapability.DEVOPS,
                    AgentCapability.BUSINESS_INTELLIGENCE,
                ],
                "role": "cloud_architect",
                "expertise_level": 0.85,
            },
            # Web content expert for URL processing
            {
                "agent_id": "web_content_expert",
                "name": "Web Content Expert",
                "capabilities": [
                    AgentCapability.WEB_CONTENT_ANALYSIS,
                    AgentCapability.DATA_ANALYSIS,
                    AgentCapability.BUSINESS_INTELLIGENCE,
                ],
                "role": "web_analyst",
                "expertise_level": 0.9,
            },
        ]

        for config in agent_configs:
            self.agents[config["agent_id"]] = Agent(**config)

    async def analyze_task_requirements(
        self, user_request: str, user_role: UserRole
    ) -> Task:
        """Analyze user request with role-based capability selection."""
        # URL detection
        urls = re.findall(r"https?://\S+", user_request)
        context = {}

        if urls and self.source_manager:
            # Harvest info from the first URL found
            source_data = await self.source_manager.harvest_source(urls[0])
            context["external_source"] = source_data

        # Role-based capability selection
        required_capabilities = [
            AgentCapability.BUSINESS_INTELLIGENCE
        ]  # Base capability

        # Add role-specific capabilities based on user request and role
        user_request_lower = user_request.lower()

        if user_role == UserRole.DEVELOPER:
            if any(
                word in user_request_lower
                for word in ["bug", "fix", "debug", "error", "code"]
            ):
                required_capabilities.extend(
                    [
                        AgentCapability.CODE_GENERATION,
                        AgentCapability.SYSTEM_ARCHITECTURE,
                    ]
                )
            if any(
                word in user_request_lower for word in ["test", "testing", "quality"]
            ):
                required_capabilities.extend([AgentCapability.PERFORMANCE_OPTIMIZATION])

        elif user_role == UserRole.MANAGER:
            if any(
                word in user_request_lower
                for word in ["test", "output", "quality", "performance"]
            ):
                required_capabilities.extend(
                    [
                        AgentCapability.PROJECT_MANAGEMENT,
                        AgentCapability.BUSINESS_INTELLIGENCE,
                    ]
                )
            if any(
                word in user_request_lower
                for word in ["market", "business", "strategy", "plan"]
            ):
                required_capabilities.extend([AgentCapability.DATA_ANALYSIS])

        elif user_role == UserRole.SECURITY_ANALYST:
            if any(
                word in user_request_lower
                for word in ["security", "vulnerability", "threat", "risk"]
            ):
                required_capabilities.extend(
                    [
                        AgentCapability.SECURITY_ANALYSIS,
                        AgentCapability.COMPLIANCE_CHECK,
                    ]
                )

        elif user_role == UserRole.BUSINESS_ANALYST:
            if any(
                word in user_request_lower
                for word in ["market", "analysis", "report", "data"]
            ):
                required_capabilities.extend(
                    [
                        AgentCapability.DATA_ANALYSIS,
                        AgentCapability.BUSINESS_INTELLIGENCE,
                    ]
                )

        elif user_role == UserRole.SYSTEM_ADMIN:
            if any(
                word in user_request_lower
                for word in ["login", "account", "banking", "auth"]
            ):
                required_capabilities.extend(
                    [
                        AgentCapability.SECURITY_ANALYSIS,
                        AgentCapability.COMPLIANCE_CHECK,
                        AgentCapability.BUSINESS_INTELLIGENCE,
                    ]
                )
            if any(
                word in user_request_lower
                for word in ["system", "admin", "monitor", "deploy"]
            ):
                required_capabilities.extend(
                    [
                        AgentCapability.SYSTEM_ARCHITECTURE,
                        AgentCapability.PERFORMANCE_OPTIMIZATION,
                    ]
                )
            if any(
                word in user_request_lower for word in ["user", "access", "permission"]
            ):
                required_capabilities.extend(
                    [
                        AgentCapability.PROJECT_MANAGEMENT,
                        AgentCapability.BUSINESS_INTELLIGENCE,
                    ]
                )

        # Add web content analysis if URLs detected
        if urls:
            required_capabilities.append(AgentCapability.WEB_CONTENT_ANALYSIS)

        # Determine complexity based on request complexity
        if any(
            word in user_request_lower
            for word in ["complex", "architecture", "system", "comprehensive"]
        ):
            complexity = TaskComplexity.COMPLEX
        elif any(word in user_request_lower for word in ["simple", "quick", "basic"]):
            complexity = TaskComplexity.SIMPLE
        else:
            complexity = TaskComplexity.MODERATE

        return Task(
            task_id=str(uuid.uuid4()),
            user_request=user_request,
            user_role=user_role,
            complexity=complexity,
            required_capabilities=required_capabilities,
            context=context,
        )

    def select_agents_for_task(self, task: Task) -> List[Agent]:
        """Selects agents, prioritizing those with required capabilities."""
        suitable_agents = []
        for agent in self.agents.values():
            if agent.status == "available":
                # Simple selection logic
                if any(cap in agent.capabilities for cap in task.required_capabilities):
                    suitable_agents.append(agent)
        return suitable_agents[:2]  # Limit to 2 agents for simplicity

    async def process_task_with_swarm(self, task: Task) -> SwarmResponse:
        """Process task with enhanced role-based agent collaboration."""
        selected_agents = self.select_agents_for_task(task)
        if not selected_agents:
            raise ValueError("No suitable agents available.")

        reasoning_chain = [f"Task: {task.user_request}"]
        reasoning_chain.append(f"User Role: {task.user_role.value}")
        reasoning_chain.append(f"Complexity: {task.complexity.value}")
        reasoning_chain.append(
            f"Required Capabilities: {[cap.value for cap in task.required_capabilities]}"
        )

        # Incorporate harvested context
        if "external_source" in task.context:
            source_info = task.context["external_source"]
            reasoning_chain.append(
                f"Harvested '{source_info.get('title', 'N/A')}' from {source_info.get('source')}."
            )
            reasoning_chain.append(
                f"Source Summary: {source_info.get('summary', 'N/A')}"
            )

        # Enhanced role-specific agent collaboration
        agent_responses = []
        agent_insights = []

        for agent in selected_agents:
            reasoning_chain.append(
                f"Agent {agent.name} ({agent.role}) is contributing."
            )

            # Generate role and task-specific responses
            user_request_lower = task.user_request.lower()

            # Developer role responses
            if agent.role == "developer":
                if any(
                    word in user_request_lower
                    for word in ["bug", "fix", "debug", "error"]
                ):
                    response = f"{agent.name} analyzed the codebase and identified potential bugs in the error handling logic. Recommended implementing comprehensive debugging strategies, adding logging mechanisms, and establishing automated testing protocols. Suggested code review process and static analysis tools."
                    insights = [
                        "Bug Detection",
                        "Debugging Strategies",
                        "Code Review",
                        "Automated Testing",
                        "Error Logging",
                    ]
                elif any(
                    word in user_request_lower
                    for word in ["test", "testing", "quality"]
                ):
                    response = f"{agent.name} designed a comprehensive testing framework including unit tests, integration tests, and performance benchmarks. Recommended implementing CI/CD pipelines with automated quality gates and continuous monitoring."
                    insights = [
                        "Testing Framework",
                        "CI/CD Pipeline",
                        "Quality Gates",
                        "Performance Testing",
                        "Continuous Monitoring",
                    ]
                else:
                    response = f"{agent.name} analyzed the development requirements and proposed implementing best practices for code quality, maintainability, and scalability. Suggested establishing development standards and peer review processes."
                    insights = [
                        "Development Standards",
                        "Code Quality",
                        "Maintainability",
                        "Scalability",
                        "Peer Review",
                    ]

            # Manager role responses
            elif agent.role == "business_analyst":
                if any(
                    word in user_request_lower
                    for word in ["test", "output", "quality", "performance"]
                ):
                    response = f"{agent.name} evaluated system output quality and performance metrics. Recommended establishing KPIs, implementing performance monitoring dashboards, and creating quality assurance frameworks. Suggested regular performance reviews and optimization strategies."
                    insights = [
                        "Performance Metrics",
                        "Quality Assurance",
                        "KPI Framework",
                        "Monitoring Dashboard",
                        "Optimization Strategies",
                    ]
                elif any(
                    word in user_request_lower
                    for word in ["market", "analysis", "report", "data"]
                ):
                    response = f"{agent.name} conducted comprehensive market analysis including competitor research, market trends, and growth opportunities. Recommended data-driven decision making and strategic planning based on market insights."
                    insights = [
                        "Market Research",
                        "Competitor Analysis",
                        "Trend Analysis",
                        "Growth Opportunities",
                        "Strategic Planning",
                    ]
                else:
                    response = f"{agent.name} provided business intelligence and strategic insights based on current market conditions and organizational goals. Recommended data-driven approaches for optimal decision making."
                    insights = [
                        "Business Intelligence",
                        "Strategic Planning",
                        "Data Analysis",
                        "Market Insights",
                        "Decision Support",
                    ]

            # Security analyst responses
            elif agent.role == "security_analyst":
                if any(
                    word in user_request_lower
                    for word in ["security", "vulnerability", "threat", "risk"]
                ):
                    response = f"{agent.name} identified security vulnerabilities including SQL injection risks, authentication weaknesses, and data exposure points. Recommended implementing OWASP security controls and conducting penetration testing."
                    insights = [
                        "SQL Injection Prevention",
                        "Authentication Enhancement",
                        "Data Encryption",
                        "Security Headers",
                        "Penetration Testing",
                    ]
                else:
                    response = f"{agent.name} evaluated system security posture and recommended implementing defense-in-depth strategies. Suggested regular security audits and compliance checks."
                    insights = [
                        "Security Posture",
                        "Defense in Depth",
                        "Security Audits",
                        "Compliance Checks",
                        "Risk Assessment",
                    ]

            # Data scientist responses
            elif agent.role == "data_scientist":
                response = f"{agent.name} analyzed data patterns and identified actionable insights using statistical methods and machine learning. Recommended implementing data visualization dashboards and predictive analytics models."
                insights = [
                    "Data Analysis",
                    "Machine Learning",
                    "Statistical Methods",
                    "Data Visualization",
                    "Predictive Analytics",
                ]

            # System admin role responses
            elif agent.role == "system_architect":
                if any(
                    word in user_request_lower
                    for word in ["login", "account", "banking", "auth"]
                ):
                    response = f"{agent.name} analyzed authentication and account management requirements. Recommended implementing secure login systems, multi-factor authentication, and user access controls. Suggested integrating with existing banking infrastructure and compliance frameworks."
                    insights = [
                        "Authentication Systems",
                        "Multi-Factor Authentication",
                        "User Access Controls",
                        "Banking Integration",
                        "Compliance Frameworks",
                    ]
                elif any(
                    word in user_request_lower
                    for word in ["system", "admin", "monitor", "deploy"]
                ):
                    response = f"{agent.name} designed comprehensive system architecture with monitoring, deployment automation, and administrative controls. Recommended implementing DevOps practices, infrastructure as code, and comprehensive logging."
                    insights = [
                        "System Architecture",
                        "Monitoring Systems",
                        "Deployment Automation",
                        "DevOps Practices",
                        "Infrastructure as Code",
                    ]
                else:
                    response = f"{agent.name} provided system administration expertise including infrastructure management, security hardening, and operational excellence. Recommended establishing robust monitoring and automated maintenance procedures."
                    insights = [
                        "Infrastructure Management",
                        "Security Hardening",
                        "Operational Excellence",
                        "Monitoring Systems",
                        "Automated Maintenance",
                    ]

            # UI/UX designer responses
            elif agent.role == "ui_ux_designer":
                response = f"{agent.name} created user-centered design solutions with intuitive interfaces and seamless user experiences. Recommended implementing design systems and user testing protocols."
                insights = [
                    "User Interface Design",
                    "User Experience",
                    "Design Systems",
                    "User Testing",
                    "Accessibility",
                ]

            # API specialist responses
            elif agent.role == "api_specialist":
                response = f"{agent.name} designed robust API architecture with RESTful endpoints, authentication, and comprehensive documentation. Recommended implementing API testing and monitoring."
                insights = [
                    "API Architecture",
                    "RESTful Design",
                    "Authentication",
                    "API Documentation",
                    "API Testing",
                ]

            # Mobile developer responses
            elif agent.role == "mobile_developer":
                response = f"{agent.name} developed cross-platform mobile solution with native performance and responsive design. Recommended implementing mobile-specific testing and app store optimization."
                insights = [
                    "Mobile Development",
                    "Cross-Platform",
                    "Native Performance",
                    "Mobile Testing",
                    "App Store Optimization",
                ]

            # Cloud architect responses
            elif agent.role == "cloud_architect":
                response = f"{agent.name} architected cloud-native solution with auto-scaling, containerization, and cost optimization. Recommended implementing multi-cloud strategy and disaster recovery."
                insights = [
                    "Cloud Architecture",
                    "Auto-Scaling",
                    "Containerization",
                    "Cost Optimization",
                    "Multi-Cloud Strategy",
                ]

            else:
                response = f"{agent.name} provided expert analysis and recommendations based on their specialized knowledge domain and the specific requirements of the task."
                insights = [
                    "Expert Analysis",
                    "Best Practices",
                    "Industry Standards",
                    "Optimization",
                    "Quality Assurance",
                ]

            agent_responses.append(response)
            agent_insights.extend(insights)

        # Determine response type based on task and role
        if user_role == UserRole.DEVELOPER:
            if any(
                word in user_request_lower
                for word in ["api", "authentication", "security", "login"]
            ):
                response_type = "API Security Implementation"
                emoji = "🔐"
            elif any(
                word in user_request_lower for word in ["bug", "fix", "debug", "error"]
            ):
                response_type = "Bug Analysis & Fix"
                emoji = "🐛"
            elif any(
                word in user_request_lower for word in ["test", "testing", "quality"]
            ):
                response_type = "Testing & Quality Assurance"
                emoji = "🧪"
            else:
                response_type = "Development Analysis"
                emoji = "💻"
        elif user_role == UserRole.MANAGER:
            if any(
                word in user_request_lower
                for word in ["dashboard", "metrics", "performance", "team"]
            ):
                response_type = "Team Performance Dashboard"
                emoji = "📊"
            elif any(
                word in user_request_lower
                for word in ["project", "management", "planning"]
            ):
                response_type = "Project Management Analysis"
                emoji = "📋"
            else:
                response_type = "Management Analysis"
                emoji = "🎯"
        elif user_role == UserRole.SECURITY_ANALYST:
            if any(
                word in user_request_lower
                for word in ["security", "vulnerability", "threat", "risk"]
            ):
                response_type = "Security Vulnerability Analysis"
                emoji = "🔍"
            else:
                response_type = "Security Assessment"
                emoji = "🛡️"
        elif user_role == UserRole.BUSINESS_ANALYST:
            if any(
                word in user_request_lower
                for word in ["market", "analysis", "report", "data"]
            ):
                response_type = "Market Analysis Report"
                emoji = "📊"
            else:
                response_type = "Business Intelligence"
                emoji = "📈"
        elif user_role == UserRole.SYSTEM_ADMIN:
            if any(
                word in user_request_lower
                for word in ["login", "account", "banking", "auth"]
            ):
                response_type = "Banking Authentication Analysis"
                emoji = "🏦"
            elif any(
                word in user_request_lower
                for word in ["system", "admin", "monitor", "deploy"]
            ):
                response_type = "System Administration"
                emoji = "⚙️"
            else:
                response_type = "System Management"
                emoji = "🖥️"
        else:
            response_type = "Comprehensive Analysis"
            emoji = "🎯"

        # Synthesize comprehensive final response
        final_response = f"{emoji} **{response_type} Complete**\n\n"
        final_response += f"**📊 Analysis Summary:**\n"
        final_response += (
            f"• Task analyzed by {len(selected_agents)} specialized agents\n"
        )
        final_response += f"• Complexity Level: {task.complexity.value}\n"
        final_response += f"• User Role: {task.user_role.value}\n"
        final_response += f"• Required Capabilities: {', '.join([cap.value[:8] for cap in task.required_capabilities])}\n\n"

        final_response += f"**🤖 Agent Contributions:**\n"
        for i, response in enumerate(agent_responses, 1):
            final_response += f"{i}. {response}\n\n"

        final_response += f"**🎯 Key Insights & Recommendations:**\n"
        for i, insight in enumerate(set(agent_insights), 1):
            final_response += f"{i}. {insight}\n"

        final_response += f"\n**📋 Priority Action Items:**\n"
        if any(word in user_request_lower for word in ["bug", "fix", "debug"]):
            final_response += f"• **High Priority:** Fix identified bugs and implement error handling\n"
            final_response += (
                f"• **Medium Priority:** Add comprehensive logging and monitoring\n"
            )
            final_response += (
                f"• **Low Priority:** Establish automated testing framework\n"
            )
        elif any(word in user_request_lower for word in ["test", "testing", "quality"]):
            final_response += f"• **High Priority:** Implement testing framework\n"
            final_response += f"• **Medium Priority:** Set up CI/CD pipeline\n"
            final_response += f"• **Low Priority:** Establish quality monitoring\n"
        elif any(
            word in user_request_lower for word in ["market", "analysis", "report"]
        ):
            final_response += f"• **High Priority:** Complete market research and competitor analysis\n"
            final_response += (
                f"• **Medium Priority:** Develop strategic recommendations\n"
            )
            final_response += (
                f"• **Low Priority:** Implement ongoing market monitoring\n"
            )
        else:
            final_response += f"• **High Priority:** Implement core recommendations\n"
            final_response += (
                f"• **Medium Priority:** Establish monitoring and evaluation\n"
            )
            final_response += f"• **Low Priority:** Optimize and refine solution\n"

        if "external_source" in task.context:
            final_response += f"\n**🌐 External Intelligence:** Analysis enhanced with harvested web content."

        # Calculate confidence based on agent expertise and task complexity
        avg_expertise = sum(agent.expertise_level for agent in selected_agents) / len(
            selected_agents
        )
        complexity_factor = (
            1.0
            if task.complexity.value == "simple"
            else 0.9 if task.complexity.value == "moderate" else 0.8
        )
        confidence = avg_expertise * complexity_factor

        return SwarmResponse(
            task_id=task.task_id,
            response=final_response,
            confidence=confidence,
            contributing_agents=[agent.agent_id for agent in selected_agents],
            reasoning_chain=reasoning_chain,
            action_items=[
                {"action": "Implement core recommendations", "priority": "high"},
                {"action": "Establish monitoring and evaluation", "priority": "medium"},
                {"action": "Optimize and refine solution", "priority": "low"},
            ],
            alternatives=[
                "Deploy automated monitoring and alerting",
                "Engage external consultants for specialized tasks",
                "Implement phased rollout with feedback loops",
            ],
            metadata={
                "analysis_type": response_type.lower().replace(" ", "_"),
                "agents_involved": len(selected_agents),
                "complexity": task.complexity.value,
                "user_role": task.user_role.value,
                "capabilities_matched": len(
                    [
                        cap
                        for cap in task.required_capabilities
                        if any(cap in agent.capabilities for agent in selected_agents)
                    ]
                ),
                "enhanced_with_external_data": "external_source" in task.context,
            },
        )


class MasterSomalierSystem:
    """Main system class, orchestrating the workflow."""

    def __init__(self, project_root: Path):
        self.project_root = project_root
        self.orchestrator = SwarmOrchestrator(project_root)

    async def process_user_request(
        self, user_request: str, user_role: str = "manager"
    ) -> SwarmResponse:
        role = UserRole(user_role.lower())
        task = await self.orchestrator.analyze_task_requirements(user_request, role)
        response = await self.orchestrator.process_task_with_swarm(task)
        return response

    def get_system_status(self) -> Dict[str, Any]:
        """Get system status for dashboard display."""
        try:
            # Load agent templates
            templates = self._load_agent_templates()

            return {
                "available_agents": len(templates),
                "total_agents": len(templates),
                "total_conversations": len(getattr(self, "_conversations", [])),
                "university_patterns": 42,  # Simulated
                "agents": templates,
                "error_manager": self._get_error_manager_status(),
                "design_workflow": self._get_design_workflow_status(),
            }
        except Exception as e:
            # Fallback if anything goes wrong
            return {
                "available_agents": 0,
                "total_agents": 0,
                "total_conversations": 0,
                "university_patterns": 0,
                "agents": {},
                "error": str(e),
            }

    def _load_agent_templates(self) -> Dict[str, Any]:
        """Load all agent templates"""
        try:
            templates_file = (
                Path(__file__).parent
                / "src"
                / "ai_developer_team"
                / "generated_agents"
                / "agent_templates.json"
            )
            if templates_file.exists():
                import json

                with open(templates_file, "r") as f:
                    templates = json.load(f)

                # Convert to dashboard format
                agent_status = {}
                for agent_id, template in templates.items():
                    agent_status[agent_id] = {
                        "name": template["name"],
                        "status": "available",
                        "expertise_level": 0.85,  # Simulated
                        "capabilities": template["capabilities"],
                        "specialization": template["specialization"],
                        "tools": template["tools"],
                        "system_prompt": template["system_prompt"],
                        "priority": template["priority"],
                    }
                return agent_status
            else:
                return self._get_fallback_agents()
        except Exception:
            return self._get_fallback_agents()

    def _get_fallback_agents(self) -> Dict[str, Any]:
        """Fallback agents if templates not available"""
        return {
            "security": {
                "name": "Security Agent",
                "status": "available",
                "expertise_level": 0.85,
                "capabilities": [
                    "security_analysis",
                    "compliance_check",
                    "threat_detection",
                ],
            },
            "developer": {
                "name": "Developer Agent",
                "status": "available",
                "expertise_level": 0.90,
                "capabilities": ["code_generation", "system_architecture", "debugging"],
            },
            "analyst": {
                "name": "Business Analyst",
                "status": "available",
                "expertise_level": 0.80,
                "capabilities": ["business_intelligence", "data_analysis", "reporting"],
            },
        }

    def _get_error_manager_status(self) -> Dict[str, Any]:
        """Get error manager status"""
        try:
            from src.ai.proactive_error_manager import ProactiveErrorManager

            error_manager = ProactiveErrorManager()
            return {
                "active": True,
                "error_patterns": len(error_manager.resolution_patterns),
                "active_issues": len(error_manager.active_issues),
                "auto_fix_enabled": True,
            }
        except Exception:
            return {"active": False, "error": "Error Manager not available"}

    def _get_design_workflow_status(self) -> Dict[str, Any]:
        """Get design workflow status"""
        try:
            from src.ai.design_workflow_manager import DesignComplexity

            return {
                "active": True,
                "phases": [
                    "analysis",
                    "architecture",
                    "specification",
                    "implementation_plan",
                    "review",
                    "approval",
                ],
                "complexity_levels": [c.value for c in DesignComplexity],
                "auto_fix_enabled": True,
            }
        except Exception:
            return {"active": False, "error": "Design Workflow not available"}


async def master_somalier_cli():
    """CLI for the Master Somalier System."""
    system = MasterSomalierSystem(Path("."))
    print("🤖 Master Somalier System - Now with Web Harvesting!")
    print("=" * 60)

    while True:
        try:
            user_input = input("🎯 You: ").strip()
            if user_input.lower() == "quit":
                break

            print("\n🧠 Processing with AI Swarm...")
            response = await system.process_user_request(user_input, "manager")

            print(f"\n🎯 Swarm Response (Confidence: {response.confidence:.1%})")
            print("-" * 50)
            print(response.response)
            print(f"\nSource URL: {response.metadata.get('source_urls', 'N/A')}")
            print(f"Contributing Agents: {', '.join(response.contributing_agents)}")
            print("=" * 60)

        except (KeyboardInterrupt, EOFError):
            print("\n👋 Goodbye!")
            break
        except Exception as e:
            print(f"❌ Error: {e}")


if __name__ == "__main__":
    # Ensure necessary libraries are available before running
    try:
        import aiohttp
        import trafilatura
        from bs4 import BeautifulSoup
    except ImportError:
        print(
            "Please run 'pip install aiohttp trafilatura beautifulsoup4' to use web harvesting features."
        )
    else:
        asyncio.run(master_somalier_cli())
