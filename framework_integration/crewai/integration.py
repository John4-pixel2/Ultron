"""
CrewAI Integration for Master Somalier

Provides seamless integration with CrewAI for multi-agent collaboration.
"""

from typing import Any, Dict, List, Optional

from crewai import Agent, Crew, Process, Task

from ..core.somalier import MasterSomalierCore


class CrewAIIntegration:
    """CrewAI integration for enhanced analysis capabilities."""

    def __init__(self, sommelier_core: MasterSomalierCore):
        self.sommelier = sommelier_core
        self.agents = {}
        self.crews = {}

    def create_analysis_crew(self, analysis_type: str) -> Crew:
        """Create a specialized crew for analysis."""

        # Define agents
        tech_analyst = Agent(
            role="Technology Analyst",
            goal="Analyze technology stack and identify potentials",
            backstory="You are an expert technology analyst with deep knowledge of modern frameworks and their strategic implications.",
            verbose=True,
            allow_delegation=False,
        )

        strategist = Agent(
            role="Strategic Advisor",
            goal="Provide strategic recommendations and implementation roadmaps",
            backstory="You are a strategic advisor who understands business impact and can create actionable recommendations.",
            verbose=True,
            allow_delegation=True,
        )

        risk_assessor = Agent(
            role="Risk Assessor",
            goal="Assess risks and provide mitigation strategies",
            backstory="You are a risk assessment specialist who can identify potential issues and provide solutions.",
            verbose=True,
            allow_delegation=False,
        )

        # Define tasks
        analysis_task = Task(
            description=f"Analyze the technology stack for {analysis_type}",
            agent=tech_analyst,
            expected_output="Comprehensive technology analysis with potential scores",
        )

        strategy_task = Task(
            description="Create strategic recommendations based on the analysis",
            agent=strategist,
            expected_output="Strategic recommendations with implementation roadmap",
        )

        risk_task = Task(
            description="Assess risks and provide mitigation strategies",
            agent=risk_assessor,
            expected_output="Risk assessment with mitigation strategies",
        )

        # Create crew
        crew = Crew(
            agents=[tech_analyst, strategist, risk_assessor],
            tasks=[analysis_task, strategy_task, risk_task],
            process=Process.hierarchical,
            verbose=True,
        )

        self.crews[analysis_type] = crew
        return crew

    async def run_analysis(
        self, query: str, analysis_type: str = "general"
    ) -> Dict[str, Any]:
        """Run CrewAI-powered analysis."""

        if analysis_type not in self.crews:
            self.create_analysis_crew(analysis_type)

        crew = self.crews[analysis_type]

        try:
            result = crew.kickoff()
            return {
                "success": True,
                "result": result,
                "analysis_type": analysis_type,
                "query": query,
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "analysis_type": analysis_type,
                "query": query,
            }
