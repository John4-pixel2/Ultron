"""
AI Data Collector für Integration Tests
und ergänzt sich mit dem Logging-Framework.
"""
import json
import os
import sys
from datetime import datetime
from typing import TYPE_CHECKING, List

_current_file_path = os.path.abspath(__file__)
_app_utils_dir = os.path.dirname(_current_file_path)
_src_dir = os.path.dirname(_app_utils_dir)
_project_root = os.path.dirname(_src_dir)
if _project_root not in sys.path:
    sys.path.insert(0, _project_root)
from app_utils.ai_logging import log_for_ai

if TYPE_CHECKING:
    from src.accounts.manage_accounts import BankAccount

class AIDataCollector:
    """Sammelt Daten für AI-Analyse während Integration Tests"""

    def __init__(self):
        self.collected_data = []

    def collect_test_step(self, step_name: str, data: dict, description: str=''):
        """Sammelt einen Test-Schritt für AI-Analyse"""
        entry = {'timestamp': datetime.now().isoformat(), 'step': step_name, 'data': data, 'description': description}
        self.collected_data.append(entry)
        log_for_ai(category='ai_data_collection', data={'event_type': 'test_step', 'step_details': entry}, description=f'AI Collector: {step_name} - {(description if description else 'No specific description')}')

    def collect_data(self, accounts: List['BankAccount']) -> dict:
        """
        Sammelt Daten von Bank-Accounts für AI-Analyse

        Args:
            accounts: Liste von BankAccount Objekten

        Returns:
            dict: Gesammelte Account-Daten
        """
        collected_accounts_summary = []
        all_collected_transactions = []
        from src.accounts.manage_accounts import BankAccount
        for account in accounts:
            if not isinstance(account, BankAccount):
                return {'success': False, 'error': f'Invalid object type in accounts list: {type(account).__name__}', 'accounts_summary': collected_accounts_summary, 'all_transactions_details': all_collected_transactions}
            account_data = {'id': account.id, 'owner': account.owner, 'customer_number': account.customer_number, 'total_balance': account.get_total_balance(), 'sub_accounts_summary': {}}
            if hasattr(account, 'sub_accounts') and isinstance(account.sub_accounts, dict):
                for sub_name, balance_value in account.sub_accounts.items():
                    current_sub_account_transaction_count = 0
                    if hasattr(account, 'transaction_history') and isinstance(account.transaction_history, list):
                        for tx in account.transaction_history:
                            if isinstance(tx, dict) and tx.get('sub_account') == sub_name:
                                current_sub_account_transaction_count += 1
                    account_data['sub_accounts_summary'][sub_name] = {'balance': balance_value, 'transaction_count': current_sub_account_transaction_count}
            collected_accounts_summary.append(account_data)
            if hasattr(account, 'transaction_history') and isinstance(account.transaction_history, list):
                for transaction_dict in account.transaction_history:
                    serializable_transaction = {}
                    if isinstance(transaction_dict, dict):
                        for k, v_tx in transaction_dict.items():
                            serializable_transaction[k] = str(v_tx)
                        all_collected_transactions.append({'account_id': account.id, 'sub_account_involved': transaction_dict.get('sub_account', 'N/A'), 'transaction_details': serializable_transaction})
                    else:
                        all_collected_transactions.append({'account_id': account.id, 'sub_account_involved': 'N/A', 'transaction_details': {'raw': str(transaction_dict)}})
        result = {'success': True, 'accounts_summary': collected_accounts_summary, 'all_transactions_details': all_collected_transactions, 'overall_summary': {'total_accounts_processed': len(collected_accounts_summary), 'total_detailed_transactions_collected': len(all_collected_transactions)}}
        self.collect_test_step('data_collection_summary', result, 'Collected account and transaction data summary')
        return result

    def clear_data(self):
        """Löscht alle gesammelten Daten"""
        self.collected_data = []

    def get_summary(self) -> dict:
        """Gibt eine Zusammenfassung der gesammelten Daten zurück"""
        if not self.collected_data:
            return {'total_steps': 0, 'steps': [], 'timestamp_range': {'first': None, 'last': None}}
        return {'total_steps': len(self.collected_data), 'steps': [step['step'] for step in self.collected_data], 'timestamp_range': {'first': self.collected_data[0]['timestamp'], 'last': self.collected_data[-1]['timestamp']}}
