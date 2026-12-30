"""
🧪 Comprehensive Test Suite for Master Sommelier System
Tests for: Swarm Commands, QnA Validation, Metrics, Security
"""

import pytest
import asyncio
from datetime import datetime
from pathlib import Path
import sys

PROJECT_ROOT = Path(__file__).parent.parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from src.ai.commands.enhanced_swarm_command import (
    EnhancedSwarmCommand,
    NaturalLanguageParser,
    CommandType
)
from src.ai.agents.qna_simulator import (
    QnASimulator,
    DynamicQuestionGenerator,
    AnswerValidator,
    DifficultyLevel,
    QuestionCategory,
    Answer
)
from src.dashboard.dynamic_metrics_dashboard import (
    DynamicMetricsDashboard,
    MetricsCollector,
    PredictiveAnalytics,
    MetricType
)
from src.core.security_enhancement import (
    SecurityEnhancementSystem,
    JWTManager,
    RowLevelSecurity,
    Role,
    Permission
)


@pytest.mark.asyncio
class TestSwarmCommand:
    """Test Enhanced Swarm Command System"""

    async def test_nlp_parser_german(self):
        """Test NLP parser with German input"""
        parser = NaturalLanguageParser()
        
        result = parser.parse_swarm_request("Erstelle einen Swarm für Banking App Security")
        
        assert result.command_type == CommandType.SWARM_CREATE
        assert result.parsed_params["domain"] in ["banking", "security"]
        assert result.confidence > 0.5
        assert result.context["language"] == "de"

    async def test_nlp_parser_english(self):
        """Test NLP parser with English input"""
        parser = NaturalLanguageParser()
        
        result = parser.parse_swarm_request("Create swarm to analyze payment vulnerabilities")
        
        assert result.command_type == CommandType.SWARM_CREATE
        assert result.parsed_params["domain"] == "banking"
        assert result.parsed_params["action"] == "analyze"
        assert result.context["language"] == "en"

    async def test_ask_command_parsing(self):
        """Test /ask command parsing"""
        parser = NaturalLanguageParser()
        
        result = parser.parse_swarm_request("/ask John What's the deployment status?")
        
        assert result.command_type == CommandType.ASK_AGENT
        assert result.parsed_params["agent_name"] == "John"
        assert "deployment" in result.parsed_params["question"]

    async def test_agent_lock_mechanism(self):
        """Test agent locking prevents conflicts"""
        command_system = EnhancedSwarmCommand()
        
        command_system._lock_agent("test_agent")
        assert command_system._is_agent_locked("test_agent")
        
        command_system._unlock_agent("test_agent")
        assert not command_system._is_agent_locked("test_agent")

    async def test_swarm_creation(self):
        """Test full swarm creation flow"""
        command_system = EnhancedSwarmCommand()
        
        result = await command_system.process_command(
            "Create swarm for UI optimization"
        )
        
        assert result.get("success") is not None
        assert "swarm_id" in result or "error" in result


@pytest.mark.asyncio
class TestQnASimulator:
    """Test QnA Simulator with Validation"""

    async def test_question_generation(self):
        """Test dynamic question generation"""
        generator = DynamicQuestionGenerator()
        
        question = generator.generate_question(
            QuestionCategory.TECHNICAL,
            DifficultyLevel.INTERMEDIATE
        )
        
        assert question.text_en != ""
        assert question.text_de != ""
        assert len(question.expected_keywords) > 0
        assert question.points > 0

    async def test_answer_validation_high_quality(self):
        """Test validation of high-quality answer"""
        generator = DynamicQuestionGenerator()
        validator = AnswerValidator()
        
        question = generator.generate_question(
            QuestionCategory.TECHNICAL,
            DifficultyLevel.BASIC
        )
        
        high_quality_answer = Answer(
            question_id=question.id,
            text=f"This is a comprehensive answer about {question.expected_keywords[0]} "
                 f"with detailed explanation of implementation, best practices, "
                 f"scalability, and security considerations. "
                 f"{' '.join(question.expected_keywords)}",
            language="en",
            timestamp=datetime.now().isoformat(),
            response_time_seconds=60.0
        )
        
        result = await validator.validate(high_quality_answer, question)
        
        assert result.validation_score > 70
        assert result.trust_score > 50
        assert len(result.matched_keywords) > 0
        assert result.confidence > 0.5

    async def test_answer_validation_low_quality(self):
        """Test validation of low-quality answer"""
        generator = DynamicQuestionGenerator()
        validator = AnswerValidator()
        
        question = generator.generate_question(
            QuestionCategory.TECHNICAL,
            DifficultyLevel.ADVANCED
        )
        
        low_quality_answer = Answer(
            question_id=question.id,
            text="I don't know, maybe use something, not sure",
            language="en",
            timestamp=datetime.now().isoformat(),
            response_time_seconds=3.0
        )
        
        result = await validator.validate(low_quality_answer, question)
        
        assert result.validation_score < 50
        assert len(result.red_flags) > 0

    async def test_qna_session_flow(self):
        """Test complete QnA session flow"""
        simulator = QnASimulator()
        
        session = await simulator.start_session(
            "test_session",
            num_questions=2,
            difficulty=DifficultyLevel.BASIC
        )
        
        assert session["success"]
        assert len(session["questions"]) == 2
        
        question = session["questions"][0]
        
        result = await simulator.submit_answer(
            "test_session",
            question["id"],
            "Test answer with relevant content",
            "en"
        )
        
        assert result.validation_score >= 0
        
        summary = await simulator.end_session("test_session")
        
        assert summary["total_questions"] == 2
        assert "average_score" in summary


@pytest.mark.asyncio
class TestMetricsDashboard:
    """Test Dynamic Metrics Dashboard"""

    async def test_metrics_collection(self):
        """Test metric recording"""
        collector = MetricsCollector()
        
        await collector.record_metric(
            MetricType.TRUST_SCORE,
            85.5,
            {"source": "test"}
        )
        
        assert collector.current_metrics[MetricType.TRUST_SCORE] == 85.5
        
        history = collector.get_metric_history(MetricType.TRUST_SCORE)
        assert len(history) > 0

    async def test_alert_generation(self):
        """Test alert generation on threshold breach"""
        collector = MetricsCollector()
        
        await collector.record_metric(
            MetricType.TRUST_SCORE,
            45.0,
            {"source": "test"}
        )
        
        alerts = collector.get_active_alerts()
        
        assert len(alerts) > 0
        assert any(a.level.value == "critical" for a in alerts)

    async def test_predictive_analytics(self):
        """Test predictive trend analysis"""
        collector = MetricsCollector()
        
        for i in range(10):
            await collector.record_metric(
                MetricType.ACCURACY,
                80.0 + i,
                {"source": "test"}
            )
        
        analytics = PredictiveAnalytics(collector)
        
        trend = await analytics.predict_trend(MetricType.ACCURACY)
        
        assert trend.current_value > 0
        assert trend.predicted_value > 0
        assert trend.confidence > 0
        assert trend.trend_direction in ["up", "down", "stable"]

    async def test_dashboard_data_generation(self):
        """Test complete dashboard data"""
        dash = DynamicMetricsDashboard()
        
        await dash.collector.record_metric(
            MetricType.SYSTEM_HEALTH,
            95.0,
            {"source": "test"}
        )
        
        data = await dash.get_dashboard_data()
        
        assert "live_metrics" in data
        assert "predictions" in data
        assert "system_status" in data
        assert data["system_status"]["status"] in ["healthy", "warning", "critical"]


@pytest.mark.asyncio
class TestSecurity:
    """Test Security Enhancement System"""

    def test_jwt_token_creation(self):
        """Test JWT token generation"""
        from src.core.security_enhancement import User
        
        jwt_manager = JWTManager()
        
        user = User(
            id="test_user_123",
            username="testuser",
            email="test@example.com",
            role=Role.DEVELOPER,
            permissions=[Permission.READ, Permission.WRITE],
            created_at=datetime.now().isoformat()
        )
        
        token = jwt_manager.create_access_token(user)
        
        assert token != ""
        
        result = jwt_manager.verify_token(token)
        
        assert result["valid"]
        assert result["payload"]["sub"] == user.id
        assert result["payload"]["role"] == Role.DEVELOPER.value

    def test_rls_policies(self):
        """Test Row Level Security policy evaluation"""
        from src.core.security_enhancement import User
        
        rls = RowLevelSecurity()
        
        admin_user = User(
            id="admin_123",
            username="admin",
            email="admin@example.com",
            role=Role.ADMIN,
            permissions=[Permission.ADMIN],
            created_at=datetime.now().isoformat()
        )
        
        assert rls.can_access(admin_user, "users", "read")
        assert rls.can_access(admin_user, "users", "write")
        
        viewer_user = User(
            id="viewer_123",
            username="viewer",
            email="viewer@example.com",
            role=Role.VIEWER,
            permissions=[Permission.READ],
            created_at=datetime.now().isoformat()
        )
        
        assert rls.can_access(viewer_user, "users", "read")
        assert not rls.can_access(viewer_user, "users", "write")

    async def test_audit_logging(self):
        """Test audit log functionality"""
        system = SecurityEnhancementSystem()
        
        await system.audit_logger.log_action(
            user_id="test_user",
            action="test_action",
            resource="test_resource",
            details={"test": "data"},
            success=True
        )
        
        logs = await system.audit_logger.get_user_activity("test_user")
        
        assert len(logs) > 0
        assert logs[0].action == "test_action"

    async def test_security_scan(self):
        """Test security scanning"""
        system = SecurityEnhancementSystem()
        
        result = await system.run_security_scan()
        
        assert "scans_completed" in result
        assert "overall_passed" in result
        assert result["scans_completed"] > 0

    async def test_user_authentication_flow(self):
        """Test complete authentication flow"""
        system = SecurityEnhancementSystem()
        
        user = await system.create_user(
            "test_user",
            "test@example.com",
            Role.DEVELOPER,
            password="password"
        )
        
        assert user.username == "test_user"
        assert user.role == Role.DEVELOPER
        
        assert await system.authenticate_user("test_user", "wrong") is None

        auth_result = await system.authenticate_user("test_user", "password")
        
        assert auth_result is not None
        assert "access_token" in auth_result
        assert "refresh_token" in auth_result


@pytest.mark.asyncio
class TestIntegration:
    """Integration tests for complete system"""

    async def test_end_to_end_workflow(self):
        """Test complete workflow: Auth -> Swarm -> QnA -> Metrics"""
        
        security = SecurityEnhancementSystem()
        user = await security.create_user("integration_user", "int@test.com", Role.DEVELOPER, password="password")
        auth = await security.authenticate_user("integration_user", "password")
        
        assert auth is not None
        
        from src.ai.commands.enhanced_swarm_command import execute_swarm_command
        swarm_result = await execute_swarm_command("Create test swarm")
        
        assert swarm_result is not None
        
        qna = QnASimulator()
        session = await qna.start_session("int_session", num_questions=1)
        
        assert session["success"]
        
        dashboard_inst = DynamicMetricsDashboard()
        await dashboard_inst.collector.record_metric(
            MetricType.SUCCESS_RATE,
            95.0,
            {"integration_test": True}
        )
        
        data = await dashboard_inst.get_dashboard_data()
        
        assert data["live_metrics"]


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
