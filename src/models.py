"""
Mini Banking System — Business Logic
OOP Concepts: Encapsulation, Inheritance, Polymorphism, Abstraction
"""

from __future__ import annotations
from abc import ABC, abstractmethod
from datetime import date
from typing import Dict, List, Tuple

# Type alias for a transaction record
Txn = Tuple[str, str, float, float]  # (iso_date, type, amount, balance_after)

MIN_AMOUNT: float = 0.0


class Account(ABC):
    """Abstract base class representing a bank account."""

    def __init__(self, account_id: str, owner: str) -> None:
        if not account_id or not account_id.strip():
            raise ValueError("account_id must be a non-empty string.")
        if not owner or not owner.strip():
            raise ValueError("owner must be a non-empty string.")

        self.account_id: str = account_id
        self.owner: str = owner
        self.__balance: float = 0.0
        self._history: List[Txn] = []

    # ------------------------------------------------------------------ #
    # Private / Protected Helpers                                          #
    # ------------------------------------------------------------------ #

    def _record(self, typ: str, amount: float) -> None:
        """Append a transaction record to the history."""
        txn: Txn = (date.today().isoformat(), typ, amount, self.__balance)
        self._history.append(txn)

    def _set_balance(self, new_balance: float) -> None:
        """Protected setter so subclasses can update the private balance."""
        self.__balance = new_balance

    def _validate_amount(self, amount: float) -> None:
        """Raise ValueError if amount is not strictly positive."""
        if amount <= MIN_AMOUNT:
            raise ValueError(f"Amount must be positive, got {amount}.")

    # ------------------------------------------------------------------ #
    # Public Interface                                                     #
    # ------------------------------------------------------------------ #

    def get_balance(self) -> float:
        """Return the current balance (read-only access)."""
        return self.__balance

    def deposit(self, amount: float) -> None:
        """Deposit a positive amount into the account."""
        self._validate_amount(amount)
        self._set_balance(self.__balance + amount)
        self._record("deposit", amount)

    @abstractmethod
    def withdraw(self, amount: float) -> None:
        """Withdraw money; rules differ per account type."""
        ...

    def transfer(self, to: "Account", amount: float) -> None:
        """
        Atomically transfer *amount* to another account.
        If the withdrawal fails the deposit is never executed.
        """
        if to is self:
            raise ValueError("Cannot transfer to the same account.")
        self._validate_amount(amount)
        # Withdraw first — raises if insufficient funds.
        self.withdraw(amount)
        # Only reached if withdraw succeeded.
        to.deposit(amount)

    def statement(self) -> List[Txn]:
        """Return a copy of the transaction history."""
        return list(self._history)

    def __repr__(self) -> str:
        return (
            f"{self.__class__.__name__}("
            f"id={self.account_id!r}, owner={self.owner!r}, "
            f"balance={self.__balance:.2f})"
        )


class SavingsAccount(Account):
    """Savings account — balance may never go below zero."""

    def __init__(
        self,
        account_id: str,
        owner: str,
        interest_rate: float = 0.03,
    ) -> None:
        super().__init__(account_id, owner)
        if interest_rate < 0:
            raise ValueError("interest_rate cannot be negative.")
        self.interest_rate: float = interest_rate

    def withdraw(self, amount: float) -> None:
        """Withdraw, rejecting any request that would cause an overdraft."""
        self._validate_amount(amount)
        if self.get_balance() - amount < 0:
            raise ValueError(
                f"Insufficient funds: balance {self.get_balance():.2f}, "
                f"requested {amount:.2f}."
            )
        self._set_balance(self.get_balance() - amount)
        self._record("withdrawal", amount)

    def apply_interest(self) -> None:
        """Credit interest to the account based on the current balance."""
        interest = round(self.get_balance() * self.interest_rate, 2)
        self._set_balance(self.get_balance() + interest)
        self._record("interest", interest)


class CurrentAccount(Account):
    """Current account — may overdraft up to *overdraft_limit*."""

    def __init__(
        self,
        account_id: str,
        owner: str,
        overdraft_limit: float = 500.0,
    ) -> None:
        super().__init__(account_id, owner)
        if overdraft_limit < 0:
            raise ValueError("overdraft_limit cannot be negative.")
        self.overdraft_limit: float = overdraft_limit

    def withdraw(self, amount: float) -> None:
        """Withdraw, allowing the balance to go as low as -overdraft_limit."""
        self._validate_amount(amount)
        if self.get_balance() - amount < -self.overdraft_limit:
            raise ValueError(
                f"Overdraft limit exceeded: limit {self.overdraft_limit:.2f}, "
                f"balance {self.get_balance():.2f}, requested {amount:.2f}."
            )
        self._set_balance(self.get_balance() - amount)
        self._record("withdrawal", amount)