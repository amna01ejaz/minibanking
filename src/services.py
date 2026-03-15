"""
Mini Banking System — Bank Service
Manages a collection of accounts with unique IDs.
"""

from __future__ import annotations
from typing import Dict, List
from src.models import Account, SavingsAccount, CurrentAccount, Txn


class Bank:
    """Central registry that manages all accounts."""

    def __init__(self) -> None:
        self.accounts: Dict[str, Account] = {}

    # ------------------------------------------------------------------ #
    # Account Management                                                   #
    # ------------------------------------------------------------------ #

    def open_account(self, account: Account) -> None:
        """Register a new account; raises ValueError if ID already exists."""
        if account.account_id in self.accounts:
            raise ValueError(
                f"Account ID '{account.account_id}' is already in use."
            )
        self.accounts[account.account_id] = account

    def get_account(self, account_id: str) -> Account:
        """Retrieve an account by ID; raises KeyError if not found."""
        if account_id not in self.accounts:
            raise KeyError(f"No account found with ID '{account_id}'.")
        return self.accounts[account_id]

    def close_account(self, account_id: str) -> None:
        """Remove an account from the registry."""
        if account_id not in self.accounts:
            raise KeyError(f"No account found with ID '{account_id}'.")
        del self.accounts[account_id]

    # ------------------------------------------------------------------ #
    # Transactions via the Bank                                            #
    # ------------------------------------------------------------------ #

    def deposit(self, account_id: str, amount: float) -> None:
        """Deposit into an account identified by ID."""
        self.get_account(account_id).deposit(amount)

    def withdraw(self, account_id: str, amount: float) -> None:
        """Withdraw from an account identified by ID."""
        self.get_account(account_id).withdraw(amount)

    def transfer(self, from_id: str, to_id: str, amount: float) -> None:
        """Transfer amount between two accounts atomically."""
        sender = self.get_account(from_id)
        receiver = self.get_account(to_id)
        sender.transfer(receiver, amount)

    # ------------------------------------------------------------------ #
    # Reporting                                                            #
    # ------------------------------------------------------------------ #

    def statement(self, account_id: str) -> List[Txn]:
        """Return the transaction history for an account."""
        return self.get_account(account_id).statement()

    def list_accounts(self) -> List[Account]:
        """Return all registered accounts."""
        return list(self.accounts.values())