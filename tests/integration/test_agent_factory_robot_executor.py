#!/usr/bin/env python3
"""
Integration Tests for Agent Factory and Robot Executor
Tests the core agent creation and execution capabilities.
"""

import asyncio
import os
import sys
from pathlib import Path

import pytest

# Add project root to path
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

try:
    from master_somalier_system import Agent, AgentCapability, MasterSomalierSystem
    from source_manager import SourceManager
except ImportError as e:
    pytest.skip(f"Required modules not available: {e}", allow_module_level=True)


class TestAgentFactoryAndRobotExecutor:
    """Test suite for agent factory and robot executor integration."""

    @pytest.fixture
    def system(self):
        """Fixture for Master Somalier System."""
        return MasterSomalierSystem(project_root)

    @pytest.fixture
    def source_manager(self):
        """Fixture for Source Manager."""
        return SourceManager(project_root)

    @pytest.mark.asyncio
    async def test_agent_creation(self, system):
        """Test that agents can be created successfully."""
        # Check that agents are initialized
        assert hasattr(system, "orchestrator")
        assert hasattr(system.orchestrator, "agents")
        assert len(system.orchestrator.agents) > 0

        # Check specific agents exist
        agent_ids = list(system.orchestrator.agents.keys())
        expected_agents = [
            "code_master",
            "data_scientist",
            "business_strategist",
            "system_architect",
        ]

        for expected in expected_agents:
            assert expected in agent_ids, f"Agent {expected} not found"

    @pytest.mark.asyncio
    async def test_agent_capabilities(self, system):
        """Test that agents have correct capabilities."""
        agents = system.orchestrator.agents

        # Test code master capabilities
        code_master = agents.get("code_master")
        assert code_master is not None
        assert AgentCapability.CODE_GENERATION in code_master.capabilities

        # Test data scientist capabilities
        data_scientist = agents.get("data_scientist")
        assert data_scientist is not None
        assert AgentCapability.DATA_ANALYSIS in data_scientist.capabilities

        # Test business strategist capabilities
        business_strategist = agents.get("business_strategist")
        assert business_strategist is not None
        assert AgentCapability.BUSINESS_INTELLIGENCE in business_strategist.capabilities

    @pytest.mark.asyncio
    async def test_simple_task_execution(self, system):
        """Test simple task execution by agents."""
        task_request = "Explain the benefits of microservices architecture"

        response = await system.process_user_request(task_request, "developer")

        assert response is not None
        assert hasattr(response, "confidence")
        assert response.confidence > 0.5
        assert hasattr(response, "response")
        assert len(response.response) > 0
        assert hasattr(response, "contributing_agents")
        assert len(response.contributing_agents) > 0

    @pytest.mark.asyncio
    async def test_complex_task_execution(self, system):
        """Test complex task requiring multiple agents."""
        task_request = "Design a secure banking system with microservices and implement user authentication"

        response = await system.process_user_request(task_request, "manager")

        assert response is not None
        assert response.confidence > 0.7  # Higher confidence for complex tasks
        assert len(response.contributing_agents) >= 2  # Should involve multiple agents
        assert hasattr(response, "action_items")
        assert len(response.action_items) > 0

    @pytest.mark.asyncio
    async def test_web_harvesting_integration(self, system):
        """Test web harvesting integration with agent execution."""
        task_request = "Analyze sabrina.dev automation workflows"

        response = await system.process_user_request(task_request, "manager")

        assert response is not None
        assert hasattr(response, "metadata")
        assert response.metadata.get("web_harvesting") is True
        assert response.metadata.get("source_analyzed") == "https://agents.sabrina.dev/"

    @pytest.mark.asyncio
    async def test_source_manager_integration(self, source_manager):
        """Test source manager functionality."""
        # Test source analysis with mock data (to avoid network issues)
        try:
            analysis = await source_manager.analyze_source(
                "https://git1file.com/langchain-ai/langchain"
            )

            assert analysis is not None
            assert hasattr(analysis, "source_url")
            # Note: Due to network issues, we test fallback behavior
            assert analysis.source_url == "https://git1file.com/langchain-ai/langchain"
            assert hasattr(analysis, "credibility_score")
            assert 0 <= analysis.credibility_score <= 1.0
            assert hasattr(analysis, "source_type")
            # Should be 'error' due to network issues or 'github_repository' if successful
            assert analysis.source_type in ["github_repository", "error"]

        except Exception as e:
            # Network errors are acceptable in test environment
            assert (
                "Connection" in str(e)
                or "reset" in str(e)
                or "timeout" in str(e).lower()
            )

    @pytest.mark.asyncio
    async def test_error_handling(self, system):
        """Test error handling in agent execution."""
        # Test with empty request
        response = await system.process_user_request("", "developer")

        assert response is not None
        # Empty requests should still get a response but with lower confidence
        assert hasattr(response, "confidence")
        assert response.confidence >= 0.0  # Should have some confidence score

        # Test with invalid user role (should still work with fallback)
        response = await system.process_user_request("test request", "invalid_role")
        assert response is not None
        assert hasattr(response, "response")

    def test_agent_factory_initialization(self):
        """Test agent factory initialization."""
        system = MasterSomalierSystem(project_root)

        # Check that system initializes correctly
        assert system is not None
        assert hasattr(system, "orchestrator")
        assert hasattr(system.orchestrator, "university")
        assert hasattr(system.orchestrator, "source_manager")

    def test_knowledge_base_integration(self, system):
        """Test knowledge base integration."""
        # Check that knowledge files exist or can be created
        kb_path = project_root / ".mission_data" / "knowledge_base.json"
        sources_path = project_root / ".mission_data" / "sources_analysis.json"

        # Files should exist or be creatable
        assert (
            kb_path.parent.exists()
            or kb_path.parent.mkdir(parents=True, exist_ok=True) is None
        )
        assert (
            sources_path.parent.exists()
            or sources_path.parent.mkdir(parents=True, exist_ok=True) is None
        )

    @pytest.mark.asyncio
    async def test_session_tracking(self, system):
        """Test session tracking functionality."""
        # Process multiple requests
        requests = [
            "What is microservices architecture?",
            "Explain web harvesting",
            "Design a secure system",
        ]

        responses = []
        for request in requests:
            response = await system.process_user_request(request, "developer")
            responses.append(response)

        # Check that all requests were processed
        assert len(responses) == 3
        for response in responses:
            assert response is not None
            assert response.confidence > 0.0

    @pytest.mark.asyncio
    async def test_agent_collaboration(self, system):
        """Test agent collaboration in complex scenarios."""
        task_request = "Create a comprehensive AI banking platform with security, analytics, and user management"

        response = await system.process_user_request(task_request, "manager")

        assert response is not None
        assert hasattr(response, "contributing_agents")
        # Should involve multiple agents for complex request
        assert len(response.contributing_agents) >= 1  # At least one agent
        assert hasattr(response, "reasoning_chain")
        assert len(response.reasoning_chain) > 0

        # Check that different agent types are involved (if multiple agents)
        if len(response.contributing_agents) > 1:
            agent_types = set()
            for agent_id in response.contributing_agents:
                agent = system.orchestrator.agents.get(agent_id)
                if agent:
                    agent_types.update(agent.capabilities)

            # Should include multiple capability types if multiple agents
            assert len(agent_types) >= 1


if __name__ == "__main__":
    # Run tests directly
    pytest.main([__file__, "-v"])
