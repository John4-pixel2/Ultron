"""Module for manage accounts."""

import logging
from datetime import datetime
from typing import Any, Dict, List, Optional

logger = logging.getLogger(__name__)


class BankAccount:
    """Represents a bank account with detailed, flexible transaction logging."""

    def __init__(
        self,
        account_id: int,
        owner: str,
        initial_balance: float = 0.0,
        account_type: str = "Checking",
        address: Optional[Dict[str, str]] = None,
        customer_number: Optional[int] = None,
        sub_accounts: Optional[Dict[str, float]] = None,
        transaction_history: Optional[List[Dict]] = None,
        notes: Optional[List[Dict]] = None,
        ai_assistant_enabled: bool = True,
        is_developer: bool = False,
    ):
        self.id = account_id
        self.owner = owner
        self.account_type = account_type
        self.address = address if address is not None else {}
        self.customer_number = (
            str(customer_number) if customer_number is not None else None
        )
        self.is_manager = False
        self.is_developer = is_developer
        if sub_accounts is None:
            self.sub_accounts: Dict[str, float] = {"Main": float(initial_balance)}
        else:
            self.sub_accounts: Dict[str, float] = {
                k: float(v) for k, v in sub_accounts.items()
            }
        self.transaction_history: List[Dict] = (
            transaction_history if transaction_history is not None else []
        )
        self.notes: List[Dict] = notes if notes is not None else []
        self.ai_assistant_enabled = ai_assistant_enabled
        self.balance = sum(self.sub_accounts.values())
        if not transaction_history:
            self._add_transaction("Account created", 0, "Main")

    def _add_transaction(
        self,
        transaction_type: str,
        amount: float,
        sub_account_name: str = "Main",
        currency: str = "EUR",
        **details: Any,
    ) -> None:
        """
        Adds a transaction to the history with flexible additional details, including currency.
        """
        balance_after_sub_account = self.sub_accounts.get(sub_account_name, 0.0)
        transaction = {
            "timestamp": datetime.now().strftime("%d.%m.%Y %H:%M:%S"),
            "type": transaction_type,
            "amount": float(amount),
            "currency": currency,
            "sub_account": sub_account_name,
            "new_balance_sub": float(balance_after_sub_account),
            "new_balance_total": self.get_total_balance(),
        }
        transaction.update(details)
        self.transaction_history.append(transaction)

    def deposit(
        self, amount: float, sub_account_name: str = "Main"
    ) -> tuple[bool, str]:
        amount = float(amount)
        if amount <= 0:
            return (False, "Deposit amount must be positive.")
        if sub_account_name not in self.sub_accounts:
            self.sub_accounts[sub_account_name] = 0.0
        self.sub_accounts[sub_account_name] += amount
        self.balance = sum(self.sub_accounts.values())
        self._add_transaction("Deposit", amount, sub_account_name)
        return (True, f"Deposited {amount} to {sub_account_name}.")

    def withdraw(
        self, amount: float, sub_account_name: str = "Main"
    ) -> tuple[bool, str]:
        amount = float(amount)
        if amount <= 0:
            return (False, "Withdrawal amount must be positive.")
        if sub_account_name not in self.sub_accounts:
            return (False, f"Sub-account '{sub_account_name}' not found.")
        current_sub_balance = self.sub_accounts[sub_account_name]
        if amount > current_sub_balance:
            return (False, f"Insufficient funds in {sub_account_name}.")
        self.sub_accounts[sub_account_name] -= amount
        self.balance = sum(self.sub_accounts.values())
        self._add_transaction("Withdrawal", amount, sub_account_name)
        return (True, f"Withdrew {amount} from {sub_account_name}.")

    def transfer_between_sub_accounts(
        self, from_account_name: str, to_account_name: str, amount: float
    ) -> tuple[bool, str]:
        amount = float(amount)
        if amount <= 0:
            return (False, "Transfer amount must be positive.")
        if from_account_name == to_account_name:
            return (False, "Cannot transfer to the same sub-account.")
        if from_account_name not in self.sub_accounts:
            return (False, f"Source sub-account '{from_account_name}' not found.")
        if to_account_name not in self.sub_accounts:
            self.sub_accounts[to_account_name] = 0.0
        if self.sub_accounts[from_account_name] < amount:
            return (
                False,
                f"Insufficient funds in {from_account_name} to transfer {amount}.",
            )
        self.sub_accounts[from_account_name] -= amount
        self.sub_accounts[to_account_name] += amount
        self.balance = sum(self.sub_accounts.values())
        self._add_transaction(
            "Internal Transfer",
            amount,
            from_account_name,
            details=f"Moved from '{from_account_name}' to '{to_account_name}'",
        )
        return (
            True,
            f"Transferred {amount} from {from_account_name} to {to_account_name}.",
        )

    def get_balance(self, sub_account_name: str = "Main") -> Optional[float]:
        return self.sub_accounts.get(sub_account_name)

    def get_total_balance(self) -> float:
        self.balance = sum(self.sub_accounts.values())
        return self.balance

    def create_sub_account(
        self, name: str, initial_balance: float = 0.0
    ) -> tuple[bool, str]:
        initial_balance = float(initial_balance)
        if not name or not name.strip():
            return (False, "Sub-account name cannot be empty.")
        if name in self.sub_accounts:
            return (False, f"Sub-account '{name}' already exists.")
        if initial_balance < 0:
            return (False, "Initial balance for sub-account cannot be negative.")
        if initial_balance > 0:
            if self.sub_accounts.get("Main", 0.0) < initial_balance:
                return (
                    False,
                    f"Insufficient funds in Main to transfer {initial_balance} to new sub-account {name}.",
                )
            self.sub_accounts["Main"] -= initial_balance
            self._add_transaction(
                "Transfer to new sub-account", initial_balance, "Main"
            )
        self.sub_accounts[name] = initial_balance
        self.balance = sum(self.sub_accounts.values())
        self._add_transaction("Sub-account created", initial_balance, name)
        return (True, f"Sub-account '{name}' created with balance {initial_balance}.")

    def rename_sub_account(self, old_name: str, new_name: str) -> tuple[bool, str]:
        if old_name == "Main":
            return (False, "Cannot rename the 'Main' sub-account.")
        if old_name not in self.sub_accounts:
            return (False, f"Sub-account '{old_name}' not found.")
        if new_name in self.sub_accounts:
            return (False, f"Sub-account name '{new_name}' already exists.")
        balance = self.sub_accounts.pop(old_name)
        self.sub_accounts[new_name] = balance
        self._add_transaction(
            "Sub-account renamed", 0, new_name, old_name=old_name, new_name=new_name
        )
        return (True, f"Sub-account '{old_name}' renamed to '{new_name}'.")

    def to_dict(self) -> Dict:
        return {
            "id": self.id,
            "owner": self.owner,
            "balance": self.get_total_balance(),
            "account_type": self.account_type,
            "address": self.address,
            "customer_number": self.customer_number,
            "sub_accounts": self.sub_accounts,
            "transaction_history": self.transaction_history,
            "notes": self.notes,
            "ai_assistant_enabled": self.ai_assistant_enabled,
            "is_developer": self.is_developer,
        }

    @classmethod
    def from_dict(cls, data: Dict) -> "BankAccount":
        return cls(
            account_id=data["id"],
            owner=data["owner"],
            initial_balance=float(data.get("balance", 0.0)),
            account_type=data["account_type"],
            address=data.get("address"),
            customer_number=data.get("customer_number"),
            sub_accounts=data.get("sub_accounts"),
            transaction_history=data.get("transaction_history", []),
            notes=data.get("notes", []),
            ai_assistant_enabled=data.get("ai_assistant_enabled", True),
            is_developer=data.get("is_developer", False),
        )
