"""
Customer-Facing Financial Advisor AI

This module provides AI-powered financial advice to banking customers,
analyzing transactions, balances, and providing budgeting recommendations.
"""

import json
import logging
import os
import re
import sys
import time
from datetime import datetime
from typing import Any, Dict, List, Optional

_project_root = os.path.dirname(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
)
if _project_root not in sys.path:
    sys.path.insert(0, _project_root)
from src.ai.chatbot_manager import ChatbotManager
from src.ai.grok_interface import GrokAPIClient

from app_utils.ai_logging import log_for_ai
from app_utils.i18n import get_text


class FinancialAdvisorAI:
    """AI-powered financial advisor for customers"""

    def __init__(self):
        """Initialize the financial advisor AI"""
        self.logger = logging.getLogger(__name__)
        self.chatbot_manager = ChatbotManager()
        self.max_retries = 3
        self.grok_client = None
        if self.chatbot_manager.is_feature_enabled("customer_advisor"):
            try:
                self.grok_client = GrokAPIClient()
            except Exception as e:
                error_msg = f"Failed to initialize Grok client: {str(e)}"
                self.logger.error(error_msg)
                log_for_ai(
                    "grok_error",
                    {"error": error_msg},
                    "Grok client initialization error",
                )

    def is_available(self) -> bool:
        """Check if the financial advisor AI is available

        Returns:
            True if available, False otherwise
        """
        return (
            self.chatbot_manager.is_feature_enabled("customer_advisor")
            and self.grok_client is not None
        )

    def _sanitize_input(self, data: Any) -> Any:
        """Sanitize user input to prevent injection attacks

        Args:
            data: The input data to sanitize

        Returns:
            Sanitized data
        """
        if isinstance(data, str):
            sanitized = re.sub("[^\\w\\s.,?!;:()\\[\\]{}\\'\"-]", "", data)
            return sanitized[:1000]
        elif isinstance(data, dict):
            return {k: self._sanitize_input(v) for k, v in data.items()}
        elif isinstance(data, list):
            return [self._sanitize_input(item) for item in data]
        else:
            return data

    def _categorize_amount(self, amount: float) -> str:
        """Categorize investment amount for logging purposes

        Args:
            amount: The investment amount

        Returns:
            Category of the amount (low, medium, high, very_high)
        """
        if amount < 1000:
            return "low"
        elif amount < 10000:
            return "medium"
        elif amount < 100000:
            return "high"
        else:
            return "very_high"

    def get_investment_advice(
        self,
        user_profile: Dict[str, Any],
        investment_amount: float,
        risk_tolerance: str,
    ) -> Dict[str, Any]:
        """Get investment advice based on user profile and preferences

        Args:
            user_profile: User profile information
            investment_amount: Amount to invest
            risk_tolerance: Risk tolerance level (low, medium, high)

        Returns:
            Investment advice
        """
        if not self.is_available():
            return {
                "error": get_text("customer_ai.not_available"),
                "timestamp": datetime.now().isoformat(),
            }
        sanitized_profile = self._sanitize_input(user_profile)
        sanitized_risk = self._sanitize_input(risk_tolerance)
        try:
            investment_amount = float(investment_amount)
            if investment_amount <= 0:
                return {
                    "error": get_text("customer_ai.invalid_amount"),
                    "timestamp": datetime.now().isoformat(),
                }
        except (ValueError, TypeError):
            return {
                "error": get_text("customer_ai.invalid_amount"),
                "timestamp": datetime.now().isoformat(),
            }
        for attempt in range(self.max_retries):
            try:
                financial_data = {
                    "user_profile": sanitized_profile,
                    "investment_amount": investment_amount,
                    "risk_tolerance": sanitized_risk,
                    "request_type": "investment_advice",
                }
                system_prompt = "You are a financial analyst. Based on the user's profile, investment amount, and risk tolerance, provide investment recommendations, a brief explanation, and a risk assessment. Return the response as a JSON object with keys: 'recommendations', 'explanation', and 'risk_assessment'."
                user_prompt = f"Analyze the following financial data: {json.dumps(financial_data, indent=2)}"
                result = self.grok_client.query(
                    system_prompt, user_prompt, temperature=0.5
                )
                advice = {
                    "recommendations": result.get("recommendations", []),
                    "explanation": result.get("explanation", ""),
                    "risk_assessment": result.get("risk_assessment", ""),
                    "timestamp": datetime.now().isoformat(),
                }
                log_for_ai(
                    "investment_advice",
                    {
                        "user_id": sanitized_profile.get("user_id", "unknown"),
                        "risk_tolerance": sanitized_risk,
                        "amount_range": self._categorize_amount(investment_amount),
                    },
                    "Investment advice provided to customer",
                )
                return advice
            except Exception as e:
                error_msg = f"Error getting investment advice (attempt {attempt + 1}/{self.max_retries}): {str(e)}"
                self.logger.error(error_msg)
                log_for_ai(
                    "grok_error",
                    {"error": error_msg, "attempt": attempt + 1},
                    "Investment advice error",
                )
                if attempt < self.max_retries - 1:
                    time.sleep(2**attempt)
        return {
            "error": get_text("customer_ai.service_unavailable"),
            "timestamp": datetime.now().isoformat(),
        }


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    advisor = FinancialAdvisorAI()
    if advisor.is_available():
        user_profile = {
            "user_id": "demo123",
            "age": 35,
            "income_bracket": "middle",
            "existing_investments": ["stocks", "bonds"],
        }
        advice = advisor.get_investment_advice(
            user_profile=user_profile,
            investment_amount=10000.0,
            risk_tolerance="medium",
        )
        print(json.dumps(advice, indent=2))
    else:
        print("Financial advisor AI is not available")
