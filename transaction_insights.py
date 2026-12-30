"""
Transaction Insights Module

This module enhances the banking app with AI-powered insights about
user transactions using the Groq API.
"""
import sys
from pathlib import Path

try:
    project_root = Path(__file__).resolve().parent
    if str(project_root) not in sys.path:
        sys.path.insert(0, str(project_root))
except Exception as e:
    print(f'Error setting up project root: {e}')
from src.ai_providers.groq_provider import GroqAIProvider
from src.data_providers.mock_provider import MockDataProvider
from src.interfaces import AIProvider, DataProvider
from src.prompts.banking_prompts import TRANSACTION_ANALYSIS_PROMPT


class TransactionInsights:
    """Provides AI-powered insights for user transactions."""

    def __init__(self, user_id: str, data_provider: DataProvider, ai_provider: AIProvider):
        """
        Initialize with a user ID and injected dependencies.

        Args:
            user_id: The unique identifier for the user
            data_provider: An object that conforms to the DataProvider interface.
            ai_provider: An object that conforms to the AIProvider interface.
        """
        self.user_id = user_id
        self.data_provider = data_provider
        self.ai_provider = ai_provider

    def format_transactions_for_prompt(self, transactions: List[Dict]) -> str:
        """
        Format transaction data for inclusion in a prompt.

        Args:
            transactions: List of transaction dictionaries

        Returns:
            Formatted string representation
        """
        result = []
        for tx in transactions:
            result.append(f'Date: {tx['date']}, Amount: ${tx['amount']:.2f}, Merchant: {tx['merchant']}, Category: {tx['category']}')
        return '\n'.join(result)

    def get_spending_insights(self) -> str:
        """
        Generate AI insights about the user's spending patterns.

        Returns:
            String containing AI-generated insights
        """
        transactions = self.data_provider.get_transactions(self.user_id, days=30)
        formatted_data = self.format_transactions_for_prompt(transactions)
        insights = self.ai_provider.get_insights(prompt=TRANSACTION_ANALYSIS_PROMPT, context=formatted_data)
        return insights

def main():
    """
    A demonstration of how to use the TransactionInsights class.
    This function sets up mock providers and prints the generated insights.
    """
    mock_data = MockDataProvider()
    groq_ai = GroqAIProvider()
    insights_engine = TransactionInsights(user_id='user123', data_provider=mock_data, ai_provider=groq_ai)
    user_insights = insights_engine.get_spending_insights()
    print('\n=== AI-Generated Spending Insights ===')
    print(user_insights)
if __name__ == '__main__':
    main()
