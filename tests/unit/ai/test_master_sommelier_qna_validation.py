"""Tests for Master Sommelier QnA validation integration."""

import unittest
from datetime import datetime
from unittest.mock import AsyncMock, Mock, patch

from src.ai.agents.master_sommelier import MasterSommelierAgent
from src.core.qna_validation_engine import (
    ValidationCriteria,
    ValidationResult,
    ValidationScore,
)


class TestMasterSommelierQnAValidation(unittest.IsolatedAsyncioTestCase):
    async def test_chat_response_includes_validation_metadata(self):
        agent = MasterSommelierAgent.__new__(MasterSommelierAgent)
        agent.knowledge = Mock()
        agent.knowledge.search.return_value = []
        agent.last_analysis = {
            "insights": [],
            "timestamp": datetime.now().isoformat(),
        }
        agent.project_context = {}
        agent.qna_validator = Mock()
        agent.outcome_pipeline = Mock()
        agent.outcome_pipeline.record_interaction.return_value = "interaction-123"
        agent.outcome_pipeline.calibrate_trust_score.return_value = 75.0
        agent.qna_validator.validate.return_value = ValidationResult(
            question="How should I proceed?",
            answer="Use the tested path.",
            overall_score=0.75,
            criterion_scores=[
                ValidationScore(
                    criterion=ValidationCriteria.RELEVANCE,
                    score=0.75,
                    reason="Relevant",
                )
            ],
            trust_score=75.0,
            recommendations=["Keep the answer focused"],
        )
        agent._analyze_intent = Mock(return_value="information_request")
        agent._generate_contextual_response = Mock(return_value="Use the tested path.")
        agent._apply_trust_calibration = Mock(return_value="Use the tested path.")
        agent._generate_suggestions = Mock(return_value=[])
        agent._log_interaction = Mock()

        dashboard = Mock()
        dashboard.record_llm_response_time = AsyncMock()
        dashboard.record_qna_validation = AsyncMock()
        with patch(
            "src.ai.agents.master_sommelier.dashboard",
            dashboard,
        ):
            response = await agent.chat_with_context(
                "How should I proceed?",
                user_context={"source": "test"},
            )

        agent.qna_validator.validate.assert_called_once_with(
            "How should I proceed?",
            "Use the tested path.",
            context={"source": "test"},
        )
        self.assertEqual(response["trust_score"], 75.0)
        self.assertEqual(response["interaction_id"], "interaction-123")
        self.assertEqual(response["validation"]["overall_score"], 0.75)
        self.assertEqual(
            response["validation"]["criterion_scores"][0]["criterion"],
            "relevance",
        )
        self.assertEqual(
            response["validation"]["recommendations"],
            ["Keep the answer focused"],
        )
        dashboard.record_llm_response_time.assert_awaited_once()
        dashboard.record_qna_validation.assert_awaited_once_with(75.0)
        agent.outcome_pipeline.record_interaction.assert_called_once()
        agent.outcome_pipeline.calibrate_trust_score.assert_called_once_with(
            75.0,
            intent="information_request",
        )
        agent.record_outcome(
            "interaction-123",
            actual_success=1.0,
            human_correction="No correction",
        )
        agent.outcome_pipeline.record_outcome.assert_called_once_with(
            "interaction-123",
            1.0,
            human_correction="No correction",
        )


if __name__ == "__main__":
    unittest.main()
