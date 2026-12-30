"""Module for banking api."""
import json
import os

from src.accounts.manage_accounts import BankAccount
from src.core.banking_system import BankingSystem

from app_utils.ai_logging import log_for_ai, setup_logging

logger = setup_logging(__name__)
logger.info('Banking API module initialized.')
_current_script_dir = os.path.dirname(os.path.abspath(__file__))
_src_dir = os.path.dirname(_current_script_dir)
PROJECT_ROOT_PATH = os.path.dirname(_src_dir)
_data_file_path = os.path.join(PROJECT_ROOT_PATH, 'bank_accounts.json')
_API_BANKING_SYSTEM_INSTANCE = None

def _get_system() -> BankingSystem:
    """
    Stellt eine BankingSystem-Instanz bereit und lädt die Konten.
    Lädt die Daten bei jedem Aufruf neu, um Aktualität zu gewährleisten.
    """
    global _api_banking_system_instance
    if _api_banking_system_instance is None:
        _api_banking_system_instance = BankingSystem(filename=_data_file_path)
    else:
        _api_banking_system_instance.load_accounts()
    return _api_banking_system_instance

def get_account_details(customer_number: str) -> dict | None:
    """
    Ruft Kontodetails für eine gegebene Kundennummer ab.
    Gibt ein Dictionary mit Kontoinformationen (mittels to_dict) oder None zurück.
    """
    system = _get_system()
    account = system.get_account_by_customer_number(customer_number)
    if account:
        logger.info(f'API: Retrieved details for account Customer #{customer_number}.')
        log_for_ai('api_get_account_details', {'customer_number': customer_number, 'status': 'success'})
        return account.to_dict()
    else:
        logger.warning(f'API: Account with Customer #{customer_number} not found.')
        log_for_ai('api_get_account_details', {'customer_number': customer_number, 'status': 'not_found'})
        return None

def get_transaction_history(customer_number: str, last_n: int=0) -> list | None:
    """
    Ruft die Transaktionshistorie für eine Kundennummer ab.
    'last_n': Anzahl der letzten Transaktionen (0 für alle).
    Gibt eine Liste von Transaktionen oder None zurück, wenn Konto nicht gefunden.
    """
    account_data = get_account_details(customer_number)
    if account_data:
        history = account_data.get('transaction_history', [])
        logger.info(f'API: Retrieved {len(history)} transactions for Customer #{customer_number}.')
        log_for_ai('api_get_transaction_history', {'customer_number': customer_number, 'count': len(history)})
        if last_n > 0 and len(history) > last_n:
            return history[-last_n:]
        return history
    else:
        logger.warning(f'API: Cannot retrieve history, account Customer #{customer_number} not found.')
        log_for_ai('api_get_transaction_history', {'customer_number': customer_number, 'status': 'account_not_found'})
        return None

def get_all_accounts_summary() -> list:
    """
    Gibt eine Liste von Zusammenfassungen aller Konten zurück.
    Enthält nur grundlegende, nicht-sensible Informationen.
    """
    system = _get_system()
    accounts_summary = []
    for acc in system.list_all_accounts():
        accounts_summary.append({'id': acc.id, 'owner': acc.owner, 'customer_number': acc.customer_number, 'total_balance': acc.get_total_balance(), 'account_type': acc.account_type})
    logger.info(f'API: Retrieved summary for {len(accounts_summary)} accounts.')
    log_for_ai('api_get_all_accounts_summary', {'count': len(accounts_summary)})
    return accounts_summary

def get_sub_account_balance(customer_number: str, sub_account_name: str='Main') -> float | None:
    """
    Ruft das Guthaben eines spezifischen Subkontos für eine Kundennummer ab.
    Gibt das Guthaben (float) oder None zurück, wenn Konto/Subkonto nicht gefunden.
    """
    system = _get_system()
    account = system.get_account_by_customer_number(customer_number)
    if account:
        balance = account.get_balance(sub_account_name)
        if balance is not None:
            logger.info(f"API: Retrieved balance for sub-account '{sub_account_name}' of Customer #{customer_number}.")
            log_for_ai('api_get_sub_account_balance', {'customer_number': customer_number, 'sub_account': sub_account_name, 'status': 'success'})
            return balance
        else:
            logger.warning(f"API: Sub-account '{sub_account_name}' not found for Customer #{customer_number}.")
            log_for_ai('api_get_sub_account_balance', {'customer_number': customer_number, 'sub_account': sub_account_name, 'status': 'sub_account_not_found'})
            return None
    else:
        logger.warning(f'API: Account with Customer #{customer_number} not found for sub-account balance query.')
        log_for_ai('api_get_sub_account_balance', {'customer_number': customer_number, 'status': 'account_not_found'})
        return None

def api_create_account(owner: str, initial_balance: float=0.0, account_type: str='Checking', address: dict=None) -> dict | None:
    """
    Erstellt ein neues Konto über die API.
    Gibt die Details des erstellten Kontos (mittels to_dict) oder None bei Fehler zurück.
    """
    system = _get_system()
    if not owner or initial_balance < 0:
        logger.error(f'API: Failed to create account - Invalid input data (owner: {owner}, balance: {initial_balance}).')
        log_for_ai('api_create_account', {'status': 'invalid_input', 'owner': owner, 'initial_balance': initial_balance})
        return None
    new_account = system.create_account(owner, initial_balance, account_type, address)
    if new_account:
        logger.info(f'API: Account created successfully for {owner} (Customer #{new_account.customer_number}).')
        log_for_ai('api_create_account', {'status': 'success', 'customer_number': new_account.customer_number, 'owner': owner})
        return new_account.to_dict()
    else:
        logger.error(f'API: Failed to create account for {owner} - BankingSystem method returned None.')
        log_for_ai('api_create_account', {'status': 'system_error', 'owner': owner})
        return None

def api_make_deposit(customer_number: str, amount: float, sub_account_name: str='Main') -> tuple[bool, str]:
    """
    Führt eine Einzahlung für ein Konto durch.
    Gibt (Erfolg_Status: bool, Nachricht: str) zurück.
    """
    system = _get_system()
    account = system.get_account_by_customer_number(customer_number)
    if not account:
        logger.warning(f'API: Deposit failed - Account Customer #{customer_number} not found.')
        log_for_ai('api_make_deposit', {'customer_number': customer_number, 'status': 'account_not_found'})
        return (False, 'Account not found.')
    success, message = account.deposit(amount, sub_account_name)
    if success:
        system.save_accounts()
        logger.info(f"API: Deposit successful for Customer #{customer_number} to '{sub_account_name}': {amount}.")
        log_for_ai('api_make_deposit', {'customer_number': customer_number, 'sub_account': sub_account_name, 'amount': amount, 'status': 'success'})
    else:
        logger.warning(f"API: Deposit failed for Customer #{customer_number} to '{sub_account_name}': {message}.")
        log_for_ai('api_make_deposit', {'customer_number': customer_number, 'sub_account': sub_account_name, 'amount': amount, 'status': 'failed', 'message': message})
    return (success, message)

def api_make_withdrawal(customer_number: str, amount: float, sub_account_name: str='Main') -> tuple[bool, str]:
    """
    Führt eine Abhebung für ein Konto durch.
    Gibt (Erfolg_Status: bool, Nachricht: str) zurück.
    """
    system = _get_system()
    account = system.get_account_by_customer_number(customer_number)
    if not account:
        logger.warning(f'API: Withdrawal failed - Account Customer #{customer_number} not found.')
        log_for_ai('api_make_withdrawal', {'customer_number': customer_number, 'status': 'account_not_found'})
        return (False, 'Account not found.')
    success, message = account.withdraw(amount, sub_account_name)
    if success:
        system.save_accounts()
        logger.info(f"API: Withdrawal successful for Customer #{customer_number} from '{sub_account_name}': {amount}.")
        log_for_ai('api_make_withdrawal', {'customer_number': customer_number, 'sub_account': sub_account_name, 'amount': amount, 'status': 'success'})
    else:
        logger.warning(f"API: Withdrawal failed for Customer #{customer_number} from '{sub_account_name}': {message}.")
        log_for_ai('api_make_withdrawal', {'customer_number': customer_number, 'sub_account': sub_account_name, 'amount': amount, 'status': 'failed', 'message': message})
    return (success, message)

def api_transfer_funds(from_customer_number: str, to_customer_number: str, amount: float, from_sub_account: str='Main', to_sub_account: str='Main') -> tuple[bool, str]:
    """
    Führt einen Transfer zwischen zwei Konten (und optional Subkonten) durch.
    Gibt (Erfolg_Status: bool, Nachricht: str) zurück.
    """
    system = _get_system()
    from_account = system.get_account_by_customer_number(from_customer_number)
    to_account = system.get_account_by_customer_number(to_customer_number)
    if not from_account:
        logger.warning(f'API: Transfer failed - Source account Customer #{from_customer_number} not found.')
        log_for_ai('api_transfer_funds', {'from_customer': from_customer_number, 'to_customer': to_customer_number, 'status': 'source_not_found'})
        return (False, 'Source account not found.')
    if not to_account:
        logger.warning(f'API: Transfer failed - Target account Customer #{to_customer_number} not found.')
        log_for_ai('api_transfer_funds', {'from_customer': from_customer_number, 'to_customer': to_customer_number, 'status': 'target_not_found'})
        return (False, 'Target account not found.')
    if amount <= 0:
        logger.warning(f'API: Transfer failed for Customer #{from_customer_number} to #{to_customer_number} - Amount must be positive.')
        log_for_ai('api_transfer_funds', {'from_customer': from_customer_number, 'to_customer': to_customer_number, 'amount': amount, 'status': 'invalid_amount'})
        return (False, 'Transfer amount must be positive.')
    source_balance = from_account.get_balance(from_sub_account)
    if source_balance is None:
        logger.warning(f"API: Transfer failed for Customer #{from_customer_number} from '{from_sub_account}' - Source sub-account not found.")
        log_for_ai('api_transfer_funds', {'from_customer': from_customer_number, 'to_customer': to_customer_number, 'from_sub': from_sub_account, 'status': 'source_sub_not_found'})
        return (False, f"Source sub-account '{from_sub_account}' not found.")
    if source_balance < amount:
        logger.warning(f"API: Transfer failed for Customer #{from_customer_number} from '{from_sub_account}' - Insufficient funds.")
        log_for_ai('api_transfer_funds', {'from_customer': from_customer_number, 'to_customer': to_customer_number, 'from_sub': from_sub_account, 'amount': amount, 'status': 'insufficient_funds'})
        return (False, f"Insufficient funds in source sub-account '{from_sub_account}'.")
    withdraw_success, withdraw_message = from_account.withdraw(amount, from_sub_account)
    if not withdraw_success:
        logger.error(f"API: Transfer failed during withdrawal step for Customer #{from_customer_number} from '{from_sub_account}': {withdraw_message}")
        log_for_ai('api_transfer_funds', {'from_customer': from_customer_number, 'to_customer': to_customer_number, 'from_sub': from_sub_account, 'amount': amount, 'status': 'withdrawal_failed', 'message': withdraw_message})
        return (False, f'Transfer failed at withdrawal: {withdraw_message}')
    deposit_success, deposit_message = to_account.deposit(amount, to_sub_account)
    if deposit_success:
        system.save_accounts()
        logger.info(f"API: Transfer successful from Customer #{from_customer_number} ('{from_sub_account}') to Customer #{to_customer_number} ('{to_sub_account}'): {amount}.")
        log_for_ai('api_transfer_funds', {'from_customer': from_customer_number, 'to_customer': to_customer_number, 'from_sub': from_sub_account, 'to_sub': to_sub_account, 'amount': amount, 'status': 'success'})
        return (True, f'Transferred {amount} from Customer #{from_customer_number} to Customer #{to_customer_number}.')
    else:
        rollback_success, rollback_message = from_account.deposit(amount, from_sub_account)
        if rollback_success:
            logger.warning(f"API: Transfer failed at deposit step for Customer #{to_customer_number} to '{to_sub_account}': {deposit_message}. Successfully rolled back withdrawal from Customer #{from_customer_number}.")
            log_for_ai('api_transfer_funds', {'from_customer': from_customer_number, 'to_customer': to_customer_number, 'to_sub': to_sub_account, 'amount': amount, 'status': 'deposit_failed_rollback_success', 'deposit_message': deposit_message})
            system.save_accounts()
            return (False, f'Transfer failed at deposit: {deposit_message}. Withdrawal rolled back.')
        else:
            logger.critical(f"API: CRITICAL ERROR - Transfer failed at deposit for Customer #{to_customer_number} ('{to_sub_account}'): {deposit_message}. Rollback of withdrawal from Customer #{from_customer_number} ('{from_sub_account}') ALSO FAILED: {rollback_message}. Funds may be lost!")
            log_for_ai('api_transfer_funds', {'from_customer': from_customer_number, 'to_customer': to_customer_number, 'amount': amount, 'status': 'critical_failure_rollback_failed', 'deposit_message': deposit_message, 'rollback_message': rollback_message})
            system.save_accounts()
            return (False, f'CRITICAL ERROR: Transfer failed and rollback failed. Funds may be inconsistent. Deposit error: {deposit_message}, Rollback error: {rollback_message}')
if __name__ == '__main__':
    print('--- Banking API Example Usage ---')
    print('\nGetting all accounts summary:')
    all_accounts = get_all_accounts_summary()
    for acc_summary in all_accounts:
        print(f'- Owner: {acc_summary['owner']}, Customer No: {acc_summary['customer_number']}, Balance: {acc_summary['total_balance']:.2f}')
    TEST_CUSTOMER_NUMBER = '63616032'
    print(f'\nGetting details for Customer #{test_customer_number}:')
    account_details = get_account_details(test_customer_number)
    if account_details:
        print(json.dumps(account_details, indent=2))
    else:
        print(f'Account with Customer #{test_customer_number} not found.')
    print(f'\nGetting transaction history for Customer #{test_customer_number}:')
    history = get_transaction_history(test_customer_number, last_n=3)
    if history:
        for tx in history:
            print(f'- {tx.get('timestamp', 'N/A')} | {tx.get('type', 'N/A')} | Amount: {tx.get('amount', 'N/A')} | Sub-account: {tx.get('sub_account', 'N/A')}')
    else:
        print(f'History not available or account not found for Customer #{test_customer_number}.')
    TEST_SUB_ACCOUNT = 'Insurance'
    print(f"\nGetting balance for sub-account '{test_sub_account}' of Customer #{test_customer_number}:")
    sub_balance = get_sub_account_balance(test_customer_number, test_sub_account)
    if sub_balance is not None:
        print(f'Balance: {sub_balance:.2f}')
    else:
        print(f"Sub-account '{test_sub_account}' not found for Customer #{test_customer_number}.")
    DEPOSIT_CUSTOMER_NUMBER = '52635325'
    DEPOSIT_AMOUNT = 50.0
    print(f'\nAttempting API deposit of {deposit_amount} to Customer #{deposit_customer_number}:')
    success, message = api_make_deposit(deposit_customer_number, deposit_amount)
    print(f'Result: {message}')
    if success:
        updated_details = get_account_details(deposit_customer_number)
        if updated_details:
            print(f'New Main balance: {updated_details['sub_accounts'].get('Main', 0.0):.2f}')
    FROM_CUST = '52635325'
    TO_CUST = '63616032'
    TRANSFER_AMOUNT = 10.0
    print(f'\nAttempting API transfer of {transfer_amount} from Customer #{from_cust} to Customer #{to_cust}:')
    success, message = api_transfer_funds(from_cust, to_cust, transfer_amount)
    print(f'Result: {message}')
    if success:
        from_details = get_account_details(from_cust)
        to_details = get_account_details(to_cust)
        if from_details:
            print(f'New balance for Customer #{from_cust}: {from_details['sub_accounts'].get('Main', 0.0):.2f}')
        if to_details:
            print(f'New balance for Customer #{to_cust}: {to_details['sub_accounts'].get('Main', 0.0):.2f}')
    print('\n--- End of Banking API Example Usage ---')
