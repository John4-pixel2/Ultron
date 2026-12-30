import logging
import os
from datetime import datetime


def setup_logging(module_name):
    """Richtet Logging für ein Modul ein"""
    log_dir = 'logs'
    if not os.path.exists(log_dir):
        os.makedirs(log_dir)
    log_file = f'{log_dir}/{module_name}_{datetime.now().strftime('%Y%m%d')}.log'
    logger = logging.getLogger(module_name)
    logger.setLevel(logging.INFO)
    file_handler = logging.FileHandler(log_file)
    file_handler.setFormatter(logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s'))
    logger.addHandler(file_handler)
    console_handler = logging.StreamHandler()
    console_handler.setFormatter(logging.Formatter('%(name)s - %(levelname)s - %(message)s'))
    logger.addHandler(console_handler)
    return logger
import datetime
import random
import string


class BankAccount:

    def __init__(self, id, owner, balance=0.0, account_type='Checking', address=None, customer_number=None):
        self.id = id
        self.owner = owner
        self.balance = float(balance)
        self.account_type = account_type
        self.transaction_history = []
        self.address = address or {}
        self.customer_number = customer_number or BankAccount._generate_customer_number()
        self.sub_accounts = {}
        self.sub_accounts['Main'] = float(balance)

    @staticmethod
    def _generate_customer_number():
        """Generate a unique customer number."""
        prefix = ''.join(random.choices(string.ascii_uppercase, k=2))
        numbers = ''.join(random.choices(string.digits, k=8))
        return f'{prefix}{numbers}'

    def deposit(self, amount, sub_account='Main'):
        """Deposit money into the account or a specific sub-account."""
        if amount <= 0:
            return (False, 'Deposit amount must be positive.')
        if sub_account not in self.sub_accounts:
            return (False, f"Sub-account '{sub_account}' does not exist.")
        self.balance += amount
        self.sub_accounts[sub_account] += amount
        transaction = {'type': 'deposit', 'amount': amount, 'date': datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S'), 'sub_account': sub_account}
        self.transaction_history.append(transaction)
        return (True, f'Successfully deposited {amount}€ to {sub_account} sub-account.')

    def withdraw(self, amount, sub_account='Main'):
        """Withdraw money from the account or a specific sub-account."""
        if amount <= 0:
            return (False, 'Withdrawal amount must be positive.')
        if sub_account not in self.sub_accounts:
            return (False, f"Sub-account '{sub_account}' does not exist.")
        if self.sub_accounts[sub_account] < amount:
            return (False, f'Insufficient funds in {sub_account} sub-account.')
        self.balance -= amount
        self.sub_accounts[sub_account] -= amount
        transaction = {'type': 'withdrawal', 'amount': amount, 'date': datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S'), 'sub_account': sub_account}
        self.transaction_history.append(transaction)
        return (True, f'Successfully withdrew {amount}€ from {sub_account} sub-account.')

    def create_sub_account(self, name, initial_amount=0.0):
        """Create a new sub-account."""
        if name in self.sub_accounts:
            return (False, f"Sub-account '{name}' already exists.")
        if initial_amount < 0:
            return (False, 'Initial amount cannot be negative.')
        if initial_amount > self.sub_accounts['Main']:
            return (False, 'Insufficient funds in Main account for initial transfer.')
        if initial_amount > 0:
            self.sub_accounts['Main'] -= initial_amount
        self.sub_accounts[name] = initial_amount
        if initial_amount > 0:
            transaction = {'type': 'transfer', 'amount': initial_amount, 'date': datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S'), 'from': 'Main', 'to': name}
            self.transaction_history.append(transaction)
        return (True, f"Sub-account '{name}' created successfully.")

    def rename_sub_account(self, old_name, new_name):
        """Rename a sub-account."""
        if old_name == 'Main':
            return (False, 'Cannot rename the Main account.')
        if old_name not in self.sub_accounts:
            return (False, f"Sub-account '{old_name}' does not exist.")
        if new_name in self.sub_accounts:
            return (False, f"Sub-account '{new_name}' already exists.")
        self.sub_accounts[new_name] = self.sub_accounts.pop(old_name)
        return (True, f"Sub-account renamed from '{old_name}' to '{new_name}' successfully.")

    def transfer_between_sub_accounts(self, from_account, to_account, amount):
        """Transfer money between sub-accounts."""
        if from_account not in self.sub_accounts:
            return (False, f"Source sub-account '{from_account}' does not exist.")
        if to_account not in self.sub_accounts:
            return (False, f"Destination sub-account '{to_account}' does not exist.")
        if amount <= 0:
            return (False, 'Transfer amount must be positive.')
        if self.sub_accounts[from_account] < amount:
            return (False, f'Insufficient funds in {from_account} sub-account.')
        self.sub_accounts[from_account] -= amount
        self.sub_accounts[to_account] += amount
        transaction = {'type': 'transfer', 'amount': amount, 'date': datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S'), 'from': from_account, 'to': to_account}
        self.transaction_history.append(transaction)
        return (True, f'Successfully transferred {amount}€ from {from_account} to {to_account}.')

    def get_sub_account_balance(self, sub_account='Main'):
        """Get the balance of a specific sub-account."""
        if sub_account not in self.sub_accounts:
            return None
        return self.sub_accounts[sub_account]

    def currency_calc(self, target_currency='EUR'):
        """Convert balance to the specified currency."""
        exchange_rates = {'EUR': {'rate': 1.0, 'symbol': '€'}, 'USD': {'rate': 1.08, 'symbol': '$'}, 'GBP': {'rate': 0.85, 'symbol': '£'}, 'JPY': {'rate': 160.0, 'symbol': '¥'}, 'CHF': {'rate': 0.96, 'symbol': 'CHF'}, 'CAD': {'rate': 1.47, 'symbol': 'C$'}, 'AUD': {'rate': 1.63, 'symbol': 'A$'}, 'CNY': {'rate': 7.82, 'symbol': '¥'}}
        if target_currency == 'ALL':
            result = {}
            for curr, data in exchange_rates.items():
                result[curr] = {'amount': self.balance * data['rate'], 'symbol': data['symbol']}
            return result
        if target_currency in exchange_rates:
            return {'amount': self.balance * exchange_rates[target_currency]['rate'], 'symbol': exchange_rates[target_currency]['symbol']}
        else:
            return {'error': f'Currency {target_currency} not supported.'}

    def to_dict(self):
        """Convert account to dictionary for JSON serialization."""
        return {'id': self.id, 'owner': self.owner, 'balance': self.balance, 'account_type': self.account_type, 'transaction_history': self.transaction_history, 'address': self.address, 'customer_number': self.customer_number, 'sub_accounts': self.sub_accounts}

    @classmethod
    def from_dict(cls, data):
        """Create an account from dictionary data."""
        account = cls(data['id'], data['owner'], data['balance'], data['account_type'], data.get('address'), data.get('customer_number'))
        account.transaction_history = data.get('transaction_history', [])
        account.sub_accounts = data.get('sub_accounts', {'Main': float(data['balance'])})
        return account
