"""Module for banking system."""

import json
import os
import random

from src.accounts.manage_accounts import BankAccount

from app_utils.i18n.get_text import get_text


class BankingSystem:
    """A class to manage the banking system."""

    def __init__(self, filename="bank_accounts.json"):
        self.accounts = {}
        self.next_id = 1
        _project_root = os.path.dirname(
            os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        )
        self.data_file = os.path.join(_project_root, filename)
        self.load_accounts()

    def load_accounts(self):
        if os.path.exists(self.data_file):
            try:
                with open(self.data_file, "r", encoding="utf-8") as file:
                    data = json.load(file)
                    self.next_id = data.get("next_id", 1)
                    accounts_data = data.get("accounts", {})
                    for acc_id, acc_data in accounts_data.items():
                        self.accounts[int(acc_id)] = BankAccount.from_dict(acc_data)
                if self.accounts:
                    self.next_id = max(self.accounts.keys()) + 1
                print(f"Loaded {len(self.accounts)} accounts from {self.data_file}.")
            except (json.JSONDecodeError, FileNotFoundError) as e:
                print(
                    f"Could not load accounts from {self.data_file}: {e}. Starting fresh."
                )
                self.accounts = {}
                self.next_id = 1

    def save_accounts(self):
        try:
            data = {
                "next_id": self.next_id,
                "accounts": {
                    acc_id: acc.to_dict() for acc_id, acc in self.accounts.items()
                },
            }
            with open(self.data_file, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=4)
            return True
        except Exception as e:
            print(f"Error saving accounts: {e}")
            return False

    def generate_customer_number(self):
        while True:
            customer_number_as_int = random.randint(10000000, 99999999)
            customer_number_as_str = str(customer_number_as_int)
            if not any(
                (
                    acc.customer_number == customer_number_as_str
                    for acc in self.accounts.values()
                )
            ):
                return customer_number_as_str

    def create_account(
        self,
        owner,
        initial_balance=0.0,
        account_type="Checking",
        address=None,
        verbose: bool = True,
    ):
        customer_number = self.generate_customer_number()
        account = BankAccount(
            account_id=self.next_id,
            owner=owner,
            initial_balance=initial_balance,
            account_type=account_type,
            address=address,
            customer_number=customer_number,
        )
        self.accounts[self.next_id] = account
        self.next_id += 1
        self.save_accounts()
        if verbose:
            print(
                get_text("account_created_successfully").format(
                    name=owner, id=account.id, customer_nr=account.customer_number
                )
            )
        return account

    def get_account(self, account_id):
        try:
            return self.accounts.get(int(account_id))
        except (ValueError, TypeError):
            return None

    def get_accounts_by_owner(self, owner):
        return [
            acc for acc in self.accounts.values() if acc.owner.lower() == owner.lower()
        ]

    def get_account_by_customer_number(self, customer_number_str):
        if (
            not isinstance(customer_number_str, str)
            or not customer_number_str.isdigit()
        ):
            return None
        for account in self.accounts.values():
            if account.customer_number == customer_number_str:
                return account
        return None

    def delete_account(self, account_id):
        try:
            account_id_int = int(account_id)
            if account_id_int in self.accounts:
                del self.accounts[account_id_int]
                self.save_accounts()
                return (True, f"Account {account_id_int} deleted successfully.")
            return (False, "Account not found.")
        except (ValueError, TypeError):
            return (False, "Invalid account ID format.")

    def list_all_accounts(self):
        return list(self.accounts.values())

    def check_name_exists(self, owner_name: str) -> list:
        """
        Check if an account owner name exists in the system.

        Args:
            owner_name (str): The name to check

        Returns:
            list: List of accounts with matching owner names
        """
        return [
            acc
            for acc in self.accounts.values()
            if acc.owner.lower() == owner_name.lower()
        ]

    def update_account(
        self,
        account_id: int,
        owner: str = None,
        account_type: str = None,
        address: dict = None,
    ) -> tuple[bool, str]:
        """
        Update account details.

        Args:
            account_id (int): The ID of the account to update
            owner (str, optional): New owner name
            account_type (str, optional): New account type
            address (dict, optional): New address

        Returns:
            tuple[bool, str]: (success, message)
        """
        account = self.get_account(account_id)
        if not account:
            return (False, "Account not found.")
        if owner is not None:
            account.owner = owner
        if account_type is not None:
            account.account_type = account_type
        if address is not None:
            account.address = address
        self.save_accounts()
        return (True, "Account updated successfully.")

    def transfer_between_customers(
        self,
        from_account_id: int,
        from_sub_account_name: str,
        to_account_id: int,
        to_sub_account_name: str,
        amount: float,
    ) -> tuple[bool, str]:
        """
        Transfers an amount between two different customers and logs detailed transaction records for both.
        """
        if amount <= 0:
            return (False, "Transfer amount must be positive.")
        from_account = self.get_account(from_account_id)
        to_account = self.get_account(to_account_id)
        if not from_account:
            return (False, f"Source account ID {from_account_id} not found.")
        if not to_account:
            return (False, f"Target account ID {to_account_id} not found.")
        if from_account.id == to_account.id:
            return (
                False,
                "Cannot use this function to transfer within the same main account.",
            )
        if from_account.get_balance(from_sub_account_name) < amount:
            return (False, f"Insufficient funds in {from_sub_account_name}.")
        try:
            from_account.sub_accounts[from_sub_account_name] -= amount
            if to_sub_account_name not in to_account.sub_accounts:
                to_account.create_sub_account(to_sub_account_name, initial_balance=0)
            to_account.sub_accounts[to_sub_account_name] += amount
            from_account._add_transaction(
                transaction_type="Transfer Sent",
                amount=amount,
                currency="EUR",
                sub_account_name=from_sub_account_name,
                recipient_name=to_account.owner,
                recipient_customer_number=to_account.customer_number,
            )
            to_account._add_transaction(
                transaction_type="Transfer Received",
                amount=amount,
                currency="EUR",
                sub_account_name=to_sub_account_name,
                sender_name=from_account.owner,
                sender_customer_number=from_account.customer_number,
            )
            self.save_accounts()
            return (
                True,
                f"Successfully transferred {amount:.2f} to {to_account.owner}.",
            )
        except Exception as e:
            print(f"ERROR: Transaction failed: {e}. Rolling back...")
            from_account.sub_accounts[from_sub_account_name] += amount
            return (False, "Transaction failed and was rolled back.")
