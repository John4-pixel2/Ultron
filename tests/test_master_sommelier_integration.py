#!/usr/bin/env python3
"""
🍷 Master Sommelier Integration Tests
Testet die Integration der neuen Master Sommelier Komponenten
"""

import asyncio
from pathlib import Path
import sys

# Add project root to path
PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from src.tools.master_sommelier_question_template import (
    MasterSommelierQuestionTemplate,
    QuestionContext,
    ValidationResult
)
from src.tools.validation_request_system import (
    ValidationRequestSystem,
    ValidationLevel,
    ValidationType
)
from core.orchestrator.enhanced_agent_coordinator import (
    EnhancedAgentCoordinator,
    AgentTask,
    AgentState,
    create_standard_task_pipeline
)


class TestMasterSommelierQuestionTemplate:
    """Testet das Question Template System"""
    
    def test_question_template_initialization(self):
        """Testet die Initialisierung des Question Templates"""
        template = MasterSommelierQuestionTemplate()
        assert template is not None
        assert template.question_history == []
        print("✅ Question Template initialization test passed")
    
    def test_craft_enhanced_question(self):
        """Testet die Erstellung einer erweiterten Frage"""
        template = MasterSommelierQuestionTemplate()
        objective = "Analysiere die Swarm-Orchestrator Implementierung"
        
        enhanced_question = template.craft_enhanced_question(objective, priority="high")
        
        assert enhanced_question is not None
        assert objective in enhanced_question
        assert "RAG-Kontext" in enhanced_question
        assert "Risiko-Assessment" in enhanced_question
        assert len(template.question_history) == 1
        print("✅ Craft enhanced question test passed")
    
    def test_validate_question(self):
        """Testet die Validierung einer Frage"""
        template = MasterSommelierQuestionTemplate()
        
        # Gültige Frage
        valid_question = "Analysiere die Swarm-Orchestrator Implementierung und schlage Verbesserungen vor"
        result = template.validate_question(valid_question)
        
        assert result is not None
        assert result.trust_score >= 0.0
        assert result.trust_score <= 1.0
        print(f"✅ Validate question test passed (trust_score={result.trust_score:.2f})")
    
    def test_question_context_creation(self):
        """Testet die Erstellung eines Question Context"""
        context = QuestionContext(
            rag_context="Test Kontext",
            objective="Test Objective",
            agent_list=["Agent1", "Agent2"],
            risk_assessment={"risk_level": "low"},
            priority="high"
        )
        
        assert context.rag_context == "Test Kontext"
        assert context.objective == "Test Objective"
        assert len(context.agent_list) == 2
        assert context.priority == "high"
        print("✅ Question context creation test passed")


class TestValidationRequestSystem:
    """Testet das Validation Request System"""
    
    def test_validation_system_initialization(self):
        """Testet die Initialisierung des Validation Systems"""
        system = ValidationRequestSystem(ValidationLevel.STANDARD)
        assert system is not None
        assert system.default_level == ValidationLevel.STANDARD
        assert len(system.validation_rules) > 0
        print("✅ Validation System initialization test passed")
    
    def test_validate_request(self):
        """Testet die Validierung eines Requests"""
        system = ValidationRequestSystem(ValidationLevel.STANDARD)
        
        # Gültiger Request
        valid_request = "Analysiere die Swarm-Orchestrator Implementierung und schlage Verbesserungen für natürliche Sprache vor"
        result = system.validate_request(valid_request)
        
        assert result is not None
        assert result.trust_score >= 0.0
        assert result.trust_score <= 1.0
        assert result.validation_level == ValidationLevel.STANDARD
        print(f"✅ Validate request test passed (trust_score={result.trust_score:.2f})")
    
    def test_validate_question_specific(self):
        """Testet die frage-spezifische Validierung"""
        system = ValidationRequestSystem()
        
        question = "Was ist die Hauptaufgabe des Master Sommelier AI?"
        result = system.validate_question(question)
        
        assert result is not None
        assert result.trust_score >= 0.0
        print(f"✅ Validate question specific test passed (trust_score={result.trust_score:.2f})")
    
    def test_validate_answer_specific(self):
        """Testet die antwort-spezifische Validierung"""
        system = ValidationRequestSystem()
        
        question = "Was ist die Hauptaufgabe des Master Sommelier AI?"
        answer = "Die Hauptaufgabe ist die Koordination von Multi-Agent-Workflows und Qualitätssicherung."
        result = system.validate_answer(answer, question)
        
        assert result is not None
        assert result.trust_score >= 0.0
        print(f"✅ Validate answer specific test passed (trust_score={result.trust_score:.2f})")
    
    def test_custom_validator(self):
        """Testet das Hinzufügen eines custom Validators"""
        system = ValidationRequestSystem()
        
        def custom_check(text: str) -> bool:
            return "master" in text.lower()
        
        system.add_custom_validator(
            name="contains_master",
            validator=custom_check,
            error_message="Text muss 'master' enthalten",
            validation_type=ValidationType.SEMANTIC,
            weight=0.9
        )
        
        assert "contains_master" in system.custom_validators
        print("✅ Custom validator test passed")
    
    def test_validation_statistics(self):
        """Testet die Validierungs-Statistiken"""
        system = ValidationRequestSystem()
        
        # Ein paar Validierungen durchführen
        for i in range(5):
            system.validate_request(f"Test request {i}")
        
        stats = system.get_validation_statistics()
        
        assert stats is not None
        assert stats["total_validations"] == 5
        assert stats["total_rules"] > 0
        print(f"✅ Validation statistics test passed ({stats['total_validations']} validations)")


class TestEnhancedAgentCoordinator:
    """Testet den Enhanced Agent Coordinator"""
    
    def test_coordinator_initialization(self):
        """Testet die Initialisierung des Coordinators"""
        # Mock Agent Class
        class MockAgent:
            def __init__(self, name):
                self.name = name
            
            async def handle_message(self, message):
                return f"Mock response from {self.name}"
        
        mock_agents = {
            "ShadowSommelierAgent": MockAgent("ShadowSommelierAgent"),
            "TestAgent": MockAgent("TestAgent")
        }
        
        coordinator = EnhancedAgentCoordinator(mock_agents)
        
        assert coordinator is not None
        assert len(coordinator.available_agents) == 2
        assert len(coordinator.agent_states) == 2
        print("✅ Coordinator initialization test passed")
    
    def test_agent_task_creation(self):
        """Testet die Erstellung eines Agent Tasks"""
        task = AgentTask(
            agent_name="TestAgent",
            task_description="Test Task",
            task_data={"key": "value"},
            priority=5,
            dependencies=[]
        )
        
        assert task.agent_name == "TestAgent"
        assert task.task_description == "Test Task"
        assert task.priority == 5
        assert len(task.dependencies) == 0
        print("✅ Agent task creation test passed")
    
    def test_task_execution_check(self):
        """Testet die Prüfung ob ein Task ausgeführt werden kann"""
        # Mock Agent Class
        class MockAgent:
            def __init__(self, name):
                self.name = name
            
            async def handle_message(self, message):
                return f"Mock response from {self.name}"
        
        mock_agents = {
            "TestAgent": MockAgent("TestAgent")
        }
        
        coordinator = EnhancedAgentCoordinator(mock_agents)
        
        task = AgentTask(
            agent_name="TestAgent",
            task_description="Test Task",
            task_data={}
        )
        
        can_execute, reason = coordinator._can_execute_task(task)
        
        assert can_execute == True
        assert reason == "Task can be executed"
        print("✅ Task execution check test passed")
    
    def test_standard_task_pipeline(self):
        """Testet die Standard Task Pipeline"""
        objective = "Analysiere die Swarm-Orchestrator Implementierung"
        tasks = create_standard_task_pipeline(objective)
        
        assert len(tasks) > 0
        # Check that tasks are created with proper structure
        for task in tasks:
            assert hasattr(task, 'agent_name')
            assert hasattr(task, 'task_description')
            assert hasattr(task, 'task_data')
        print(f"✅ Standard task pipeline test passed ({len(tasks)} tasks created)")
    
    def test_dependency_level_organization(self):
        """Testet die Organisation von Tasks in Dependency Levels"""
        # Mock Agent Class
        class MockAgent:
            def __init__(self, name):
                self.name = name
            
            async def handle_message(self, message):
                return f"Mock response from {self.name}"
        
        mock_agents = {
            "Agent1": MockAgent("Agent1"),
            "Agent2": MockAgent("Agent2"),
            "Agent3": MockAgent("Agent3")
        }
        
        coordinator = EnhancedAgentCoordinator(mock_agents)
        
        tasks = [
            AgentTask("Agent1", "Task1", {}, dependencies=[]),
            AgentTask("Agent2", "Task2", {}, dependencies=["Agent1"]),
            AgentTask("Agent3", "Task3", {}, dependencies=["Agent2"])
        ]
        
        levels = coordinator._organize_tasks_by_dependency_levels(tasks)
        
        assert len(levels) == 3
        assert len(levels[0]) == 1  # Agent1
        assert len(levels[1]) == 1  # Agent2
        assert len(levels[2]) == 1  # Agent3
        print(f"✅ Dependency level organization test passed ({len(levels)} levels)")
    
    def test_agent_status_report(self):
        """Testet den Agent Status Report"""
        # Mock Agent Class
        class MockAgent:
            def __init__(self, name):
                self.name = name
            
            async def handle_message(self, message):
                return f"Mock response from {self.name}"
        
        mock_agents = {
            "TestAgent": MockAgent("TestAgent")
        }
        
        coordinator = EnhancedAgentCoordinator(mock_agents)
        report = coordinator.get_agent_status_report()
        
        assert report is not None
        assert report["total_agents"] == 1
        assert "agent_states" in report
        print("✅ Agent status report test passed")


class TestIntegrationScenarios:
    """Testet Integrationsszenarien zwischen den Komponenten"""
    
    def test_question_template_with_validation(self):
        """Testet Question Template mit Validation Integration"""
        template = MasterSommelierQuestionTemplate()
        validation_system = ValidationRequestSystem()
        
        objective = "Analysiere die Swarm-Orchestrator Implementierung"
        enhanced_question = template.craft_enhanced_question(objective)
        
        validation_result = validation_system.validate_question(enhanced_question)
        
        assert validation_result is not None
        assert validation_result.trust_score >= 0.0
        print(f"✅ Question template with validation integration test passed")
    
    def test_coordinator_with_validation(self):
        """Testet Coordinator mit Validation Integration"""
        from src.core.agents.shadow_sommelier_agent import ShadowSommelierAgent
        
        mock_agents = {
            "TestAgent": ShadowSommelierAgent(name="TestAgent")
        }
        
        coordinator = EnhancedAgentCoordinator(mock_agents)
        validation_system = ValidationRequestSystem()
        
        # Task erstellen und validieren
        task_description = "Analysiere die Implementierung"
        validation_result = validation_system.validate_request(task_description)
        
        assert validation_result is not None
        print("✅ Coordinator with validation integration test passed")


def run_integration_tests():
    """Führt alle Integration Tests aus"""
    print("=" * 80)
    print("🍷 Master Sommelier Integration Tests")
    print("=" * 80)
    
    # Question Template Tests
    print("\n📋 Testing Question Template System...")
    question_template_tests = TestMasterSommelierQuestionTemplate()
    question_template_tests.test_question_template_initialization()
    question_template_tests.test_craft_enhanced_question()
    question_template_tests.test_validate_question()
    question_template_tests.test_question_context_creation()
    
    # Validation System Tests
    print("\n🛡️ Testing Validation Request System...")
    validation_tests = TestValidationRequestSystem()
    validation_tests.test_validation_system_initialization()
    validation_tests.test_validate_request()
    validation_tests.test_validate_question_specific()
    validation_tests.test_validate_answer_specific()
    validation_tests.test_custom_validator()
    validation_tests.test_validation_statistics()
    
    # Enhanced Coordinator Tests
    print("\n🤖 Testing Enhanced Agent Coordinator...")
    coordinator_tests = TestEnhancedAgentCoordinator()
    coordinator_tests.test_coordinator_initialization()
    coordinator_tests.test_agent_task_creation()
    coordinator_tests.test_task_execution_check()
    coordinator_tests.test_standard_task_pipeline()
    coordinator_tests.test_dependency_level_organization()
    coordinator_tests.test_agent_status_report()
    
    # Integration Scenario Tests
    print("\n🔗 Testing Integration Scenarios...")
    integration_tests = TestIntegrationScenarios()
    integration_tests.test_question_template_with_validation()
    integration_tests.test_coordinator_with_validation()
    
    print("\n" + "=" * 80)
    print("✅ All Integration Tests Passed Successfully!")
    print("=" * 80)


if __name__ == "__main__":
    run_integration_tests()
