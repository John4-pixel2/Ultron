import json
import os
import uuid
from datetime import datetime

DATA_FILE = 'bank_data_oop.json'
LOG_FILE = 'transaction_log_oop.txt'

def log_message(message, log_file=LOG_FILE):
    timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    with open(log_file, 'a') as f:
        f.write(f'{timestamp} - {message}\n')

class InsufficientFundsError(Exception):
    """Custom exception for insufficient funds."""
    pass

class AccountNotFoundError(Exception):
    """Custom exception for account not found."""
    pass

class AccountExistsError(Exception):
    """Custom exception for account already existing."""
    pass

class BankAccount:

    def __init__(self, owner, initial_balance=0.0, account_number=None, address=None):
        if initial_balance < 0:
            raise ValueError('Initial balance cannot be negative.')
        self.owner = owner
        self.account_number = account_number if account_number else str(uuid.uuid4())
        self.balance = float(initial_balance)
        self.transactions = []
        self.address = address if address else {}
        log_message(f'Account {self.account_number} created for {self.owner} with initial balance: {self.balance:.2f}')

    def deposit(self, amount):
        if amount <= 0:
            raise ValueError('Deposit amount must be positive.')
        self.balance += float(amount)
        self._add_transaction('deposit', amount)
        log_message(f'Deposited {amount:.2f} to account {self.account_number} ({self.owner}). New balance: {self.balance:.2f}')
        return (True, f'Successfully deposited {amount:.2f}. New balance: {self.balance:.2f}')

    def withdraw(self, amount):
        if amount <= 0:
            raise ValueError('Withdrawal amount must be positive.')
        if self.balance < amount:
            raise InsufficientFundsError(f'Insufficient funds for account {self.account_number}. Available: {self.balance:.2f}, Requested: {amount:.2f}')
        self.balance -= float(amount)
        self._add_transaction('withdrawal', amount)
        log_message(f'Withdrew {amount:.2f} from account {self.account_number} ({self.owner}). New balance: {self.balance:.2f}')
        return (True, f'Successfully withdrew {amount:.2f}. New balance: {self.balance:.2f}')

    def get_balance(self):
        return self.balance

    def _add_transaction(self, tx_type, amount):
        self.transactions.append({'type': tx_type, 'amount': float(amount), 'timestamp': datetime.now().isoformat()})

    def get_transaction_history(self):
        if not self.transactions:
            return 'No transactions found.'
        history_str = f'Transaction History for {self.owner} (Account: {self.account_number}):\n'
        for tx in self.transactions:
            history_str += f'  - Type: {tx['type']}, Amount: {tx['amount']:.2f}, Timestamp: {tx['timestamp']}\n'
        return history_str.strip()

    def to_dict(self):
        """Serializes account data to a dictionary for JSON storage."""
        return {'owner': self.owner, 'account_number': self.account_number, 'balance': self.balance, 'transactions': self.transactions, 'address': self.address}

    @classmethod
    def from_dict(cls, data):
        """Creates a BankAccount instance from a dictionary (e.g., from JSON)."""
        account = cls(data['owner'], data['balance'], data['account_number'], data.get('address', {}))
        account.transactions = data.get('transactions', [])
        return account

class BankingSystem:

    def __init__(self, data_file=DATA_FILE):
        self.data_file = data_file
        self.accounts = self._load_data()

    def _load_data(self):
        if not os.path.exists(self.data_file):
            return {}
        try:
            with open(self.data_file, 'r') as f:
                raw_data = json.load(f)
            accounts_obj = {}
            for acc_num, acc_data in raw_data.items():
                accounts_obj[acc_num] = BankAccount.from_dict(acc_data)
            log_message(f'Loaded {len(accounts_obj)} accounts from {self.data_file}')
            return accounts_obj
        except (FileNotFoundError, json.JSONDecodeError) as e:
            log_message(f'Error loading data from {self.data_file}: {e}. Starting with empty data.')
            return {}

    def _save_data(self):
        data_to_save = {acc_num: acc.to_dict() for acc_num, acc in self.accounts.items()}
        with open(self.data_file, 'w') as f:
            json.dump(data_to_save, f, indent=4)
        log_message(f'Saved {len(self.accounts)} accounts to {self.data_file}')

    def create_account(self, owner, initial_balance=0.0, address=None):
        new_account = BankAccount(owner, initial_balance, address=address)
        if new_account.account_number in self.accounts:
            raise AccountExistsError(f'Account number {new_account.account_number} somehow already exists.')
        self.accounts[new_account.account_number] = new_account
        self._save_data()
        return (new_account, f'Account for {owner} created successfully with Account Number: {new_account.account_number} and balance: {initial_balance:.2f}')

    def find_account_by_owner(self, owner_name):
        """Finds accounts by owner name. Can return multiple if names are not unique."""
        found = [acc for acc in self.accounts.values() if acc.owner.lower() == owner_name.lower()]
        return found

    def get_account(self, account_number):
        """Gets an account by its account number."""
        account = self.accounts.get(account_number)
        if not account:
            raise AccountNotFoundError(f'Account with number {account_number} not found.')
        return account

    def login(self, owner_name):
        accounts_found = self.find_account_by_owner(owner_name)
        if not accounts_found:
            return (None, 'Account not found for this owner. Please create an account first.')
        if len(accounts_found) > 1:
            log_message(f'Multiple accounts found for {owner_name}. Returning the first one for login.')
        account_to_login = accounts_found[0]
        log_message(f'User {account_to_login.owner} (Account: {account_to_login.account_number}) logged in.')
        return (account_to_login, f'Welcome back, {account_to_login.owner} (Account: {account_to_login.account_number})!')

    def deposit(self, account_number, amount):
        account = self.get_account(account_number)
        success, message = account.deposit(amount)
        if success:
            self._save_data()
        return (success, message)

    def withdraw(self, account_number, amount):
        account = self.get_account(account_number)
        success, message = account.withdraw(amount)
        if success:
            self._save_data()
        return (success, message)

    def view_balance(self, account_number):
        account = self.get_account(account_number)
        balance = account.get_balance()
        log_message(f'User {account.owner} (Account: {account_number}) viewed balance: {balance:.2f}')
        return f'Your current balance is: {balance:.2f}'

    def view_transaction_history(self, account_number):
        account = self.get_account(account_number)
        history = account.get_transaction_history()
        log_message(f'User {account.owner} (Account: {account_number}) viewed transaction history.')
        return history

def main_oop():
    banking_system = BankingSystem()
    current_account_obj: BankAccount | None = None
    print('Welcome to the Simple OOP Banking System!')
    while True:
        print('\n--- Main Menu ---')
        if current_account_obj:
            print(f'Logged in as: {current_account_obj.owner} (Account: {current_account_obj.account_number})')
            print('1. Deposit')
            print('2. Withdraw')
            print('3. View Balance')
            print('4. View Transaction History')
            print('5. Logout')
            print('6. Exit')
        else:
            print('1. Create Account')
            print('2. Login')
            print('3. Exit')
        choice = input('Enter your choice: ')
        try:
            if current_account_obj:
                if choice == '1':
                    amount = float(input('Enter deposit amount: '))
                    _, message = banking_system.deposit(current_account_obj.account_number, amount)
                    print(message)
                elif choice == '2':
                    amount = float(input('Enter withdrawal amount: '))
                    _, message = banking_system.withdraw(current_account_obj.account_number, amount)
                    print(message)
                elif choice == '3':
                    message = banking_system.view_balance(current_account_obj.account_number)
                    print(message)
                elif choice == '4':
                    message = banking_system.view_transaction_history(current_account_obj.account_number)
                    print(message)
                elif choice == '5':
                    log_message(f'User {current_account_obj.owner} (Account: {current_account_obj.account_number}) logged out.')
                    current_account_obj = None
                    print('Logged out successfully.')
                elif choice == '6':
                    print('Exiting. Thank you!')
                    break
                else:
                    print('Invalid choice. Please try again.')
            elif choice == '1':
                owner = input('Enter your name to create an account: ')
                initial_bal_str = input('Enter initial balance (optional, press Enter for 0): ')
                initial_bal = float(initial_bal_str) if initial_bal_str else 0.0
                _, message = banking_system.create_account(owner, initial_bal)
                print(message)
            elif choice == '2':
                owner = input('Enter your name to login: ')
                account_obj, message = banking_system.login(owner)
                if account_obj:
                    current_account_obj = account_obj
                print(message)
            elif choice == '3':
                print('Exiting. Thank you!')
                break
            else:
                print('Invalid choice. Please try again.')
        except (ValueError, InsufficientFundsError, AccountNotFoundError, AccountExistsError) as e:
            print(f'Error: {e}')
        except Exception as e:
            logger.error(f'An unexpected error occurred: {e}', exc_info=True)
            print('An unexpected error occurred. Please check the logs.')
if __name__ == '__main__':
    main_oop()
