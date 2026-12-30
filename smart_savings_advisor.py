"""
Smart Savings Advisor (EXPERIMENTAL)

This experimental module uses Groq to analyze a user's financial behavior
and recommend personalized savings strategies.
"""
import json
import os
import sys

try:
    _current_script_path = os.path.abspath(__file__)
    PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(_current_script_path)))
    if PROJECT_ROOT not in sys.path:
        sys.path.insert(0, PROJECT_ROOT)
except Exception as e:
    print(f'Error setting up project root: {e}')
from src.prompts.banking_prompts import ask_groq


class SmartSavingsAdvisor:
    """
    Experimental feature that provides AI-powered savings recommendations
    based on user's financial behavior and goals.
    """

    def __init__(self, user_id: str):
        """
        Initialize with a user ID.

        Args:
            user_id: The unique identifier for the user
        """
        self.user_id = user_id

    def get_user_financial_profile(self) -> Dict:
        """
        Gather comprehensive financial data about the user.

        Returns:
            Dictionary containing financial profile data
        """
        return {'income': {'monthly': 4500, 'sources': ['Primary Job', 'Side Gig']}, 'expenses': {'fixed': {'rent': 1500, 'car_payment': 350, 'insurance': 200, 'subscriptions': 75}, 'variable': {'groceries_avg': 450, 'dining_avg': 300, 'entertainment_avg': 200, 'shopping_avg': 250}}, 'savings': {'emergency_fund': 5000, 'retirement_monthly': 400, 'goals': [{'name': 'Vacation', 'target': 3000, 'saved': 1200}, {'name': 'New Laptop', 'target': 1500, 'saved': 500}]}, 'debt': {'credit_cards': 2500, 'student_loans': 15000, 'interest_rates': {'credit_cards': 18.99, 'student_loans': 4.5}}}

    def generate_savings_plan(self) -> Dict:
        """
        Generate a personalized savings plan using Groq.

        Returns:
            Dictionary containing the AI-generated savings plan
        """
        profile = self.get_user_financial_profile()
        savings_prompt = '\n        You are a financial savings advisor for a banking application.\n        Based on the following user financial profile, create a personalized savings plan:\n\n        {profile_json}\n\n        Your response should be in JSON format with the following structure:\n        {\n            "summary": "Brief overview of financial situation",\n            "recommendations": [\n                {\n                    "title": "Recommendation title",\n                    "description": "Detailed explanation",\n                    "potential_savings": "Estimated monthly savings",\n                    "difficulty": "Easy/Medium/Hard",\n                    "timeline": "Immediate/Short-term/Long-term"\n                }\n            ],\n            "debt_strategy": "Prioritized debt repayment strategy",\n            "savings_goals": {\n                "emergency_fund": "Recommendation for emergency fund",\n                "retirement": "Retirement savings advice",\n                "custom_goals": "Advice on user\'s custom savings goals"\n            }\n        }\n\n        Focus on practical, actionable advice that can help the user save more money.\n        '
        profile_json = json.dumps(profile, indent=2)
        response = ask_groq(prompt_template=savings_prompt, variables={'profile_json': profile_json}, system_message='You are a financial savings advisor. Provide practical, personalized advice in JSON format only.', temperature=0.2, max_tokens=1500)
        try:
            json_str = response
            if '```json' in response:
                json_str = response.split('```json')[1].split('```')[0].strip()
            elif '```' in response:
                json_str = response.split('```')[1].split('```')[0].strip()
            savings_plan = json.loads(json_str)
            return savings_plan
        except json.JSONDecodeError:
            return {'error': 'Failed to parse AI response as JSON', 'raw_response': response}

    def get_formatted_savings_plan(self) -> str:
        """
        Get a human-readable formatted version of the savings plan.

        Returns:
            Formatted string representation of the savings plan
        """
        plan = self.generate_savings_plan()
        if 'error' in plan:
            return f'Error generating savings plan: {plan['error']}'
        result = []
        result.append('=== SMART SAVINGS PLAN ===\n')
        result.append(f'Summary: {plan['summary']}\n')
        result.append('--- RECOMMENDATIONS ---')
        for i, rec in enumerate(plan['recommendations'], 1):
            result.append(f'{i}. {rec['title']} ({rec['difficulty']}, {rec['timeline']})')
            result.append(f'   {rec['description']}')
            result.append(f'   Potential savings: {rec['potential_savings']}\n')
        result.append('--- DEBT STRATEGY ---')
        result.append(plan['debt_strategy'])
        result.append('')
        result.append('--- SAVINGS GOALS ---')
        result.append(f'Emergency Fund: {plan['savings_goals']['emergency_fund']}')
        result.append(f'Retirement: {plan['savings_goals']['retirement']}')
        result.append(f'Custom Goals: {plan['savings_goals']['custom_goals']}')
        return '\n'.join(result)
if __name__ == '__main__':
    advisor = SmartSavingsAdvisor(user_id='user123')
    savings_plan = advisor.get_formatted_savings_plan()
    print('\n=== EXPERIMENTAL: AI-Generated Smart Savings Plan ===')
    print(savings_plan)
