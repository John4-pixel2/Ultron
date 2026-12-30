"""
Tests for the CodeAnalyzer.
Ensures that the analyzer correctly identifies agents, dependencies, and patterns.
"""

import os
from pathlib import Path

import pytest
from src.ai.code_analyzer import CodeAnalyzer

PROJECT_ROOT = Path(__file__).parent.parent.parent.parent.resolve()


@pytest.fixture
def analyzer():
    return CodeAnalyzer(project_root=PROJECT_ROOT)


def test_discover_all_agents(analyzer):
    """Test that the analyzer finds known agents in the codebase."""
    agents = analyzer.analyze_agents()
    assert "AgentFactory" in agents, "Should find AgentFactory"
    assert "GrokAPIClient" in agents, "Should find GrokAPIClient"
    factory_info = agents["AgentFactory"]
    assert factory_info["name"] == "AgentFactory"
    assert "create_agents" in factory_info["methods"]
    assert "file_path" in factory_info


def test_analyze_dependencies(analyzer):
    """Test that dependencies between agents are detected."""
    deps = analyzer.analyze_dependencies()
    assert "AgentFactory" in deps
    factory_deps = deps["AgentFactory"]
    assert "DeveloperAI" in factory_deps or "ArchitectAgent" in factory_deps


def test_identify_patterns(analyzer):
    """Test that code patterns are correctly identified."""
    patterns = analyzer.analyze_patterns()
    assert "error_handling" in patterns
    assert "logging" in patterns
    assert "type_hints" in patterns
    logging_files = patterns["logging"]
    assert any(("agent_factory.py" in f for f in logging_files))


def test_is_agent_logic(analyzer):
    """Test the internal logic for determining if a class is an agent."""
    import ast

    node1 = ast.ClassDef(
        name="TestAgent", bases=[], keywords=[], body=[], decorator_list=[]
    )
    assert analyzer._is_agent(node1) is True
    node2 = ast.ClassDef(
        name="MyClass",
        bases=[ast.Name(id="BaseAgent", ctx=ast.Load())],
        keywords=[],
        body=[],
        decorator_list=[],
    )
    assert analyzer._is_agent(node2) is True
    node3 = ast.ClassDef(
        name="Worker",
        bases=[],
        keywords=[],
        body=[
            ast.FunctionDef(
                name="execute",
                args=ast.arguments(
                    args=[],
                    vararg=None,
                    kwonlyargs=[],
                    kw_defaults=[],
                    kwarg=None,
                    defaults=[],
                ),
                body=[],
                decorator_list=[],
            ),
            ast.FunctionDef(
                name="plan",
                args=ast.arguments(
                    args=[],
                    vararg=None,
                    kwonlyargs=[],
                    kw_defaults=[],
                    kwarg=None,
                    defaults=[],
                ),
                body=[],
                decorator_list=[],
            ),
        ],
        decorator_list=[],
    )
    assert analyzer._is_agent(node3) is True
    node4 = ast.ClassDef(
        name="DataHolder", bases=[], keywords=[], body=[], decorator_list=[]
    )
    assert analyzer._is_agent(node4) is False
