"""
Command-line interface to run the FinancialAdvisorAI for a specific customer.

This script allows testing the customer-facing AI by providing customer details
and investment parameters via command-line arguments.
"""

import argparse
import json
import os
import sys

_script_dir = os.path.dirname(os.path.abspath(__file__))
if _script_dir not in sys.path:
    sys.path.insert(0, _script_dir)
from src.ai.customer_ai import FinancialAdvisorAI
from src.core.banking_system import BankingSystem

from app_utils.ai_logging import setup_logging

logger = setup_logging(__name__)


def main(args):
    """Main function to run the financial advisor for a user."""
    advisor = FinancialAdvisorAI()
    if not advisor.is_available():
        logger.error(
            "Financial advisor AI is not available. Check logs for Grok client issues."
        )
        print("Financial advisor AI is not available.")
        return
    banking_system = BankingSystem()
    user_account = banking_system.get_account_by_customer_number(args.user_id)
    if not user_account:
        logger.error(f"User with customer number '{args.user_id}' not found.")
        print(f"Error: User with customer number '{args.user_id}' not found.")
        return
    user_profile = {
        "user_id": user_account.customer_number,
        "owner": user_account.owner,
        "account_type": user_account.account_type,
        "total_balance_eur": user_account.get_total_balance(),
        "sub_accounts": user_account.sub_accounts,
    }
    logger.info(
        f"Requesting investment advice for user {args.user_id} with amount {args.amount} and risk {args.risk}"
    )
    advice = advisor.get_investment_advice(
        user_profile=user_profile,
        investment_amount=args.amount,
        risk_tolerance=args.risk,
    )
    print(json.dumps(advice, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Get financial advice for a banking customer."
    )
    parser.add_argument("user_id", type=str, help="The customer number of the user.")
    parser.add_argument("amount", type=float, help="The amount to invest.")
    parser.add_argument(
        "risk",
        type=str,
        choices=["low", "medium", "high"],
        help="The user's risk tolerance.",
    )
    parsed_args = parser.parse_args()
    main(parsed_args)
