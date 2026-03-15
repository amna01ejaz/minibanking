"""
Unit Tests — Mini Banking System
Covers: deposits, withdrawals, overdraft rules, transfers, atomicity, history.
Run: python -m pytest tests/ -v  OR  python -m unittest discover tests/
"""

import sys
import os
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from src.models import SavingsAccount, CurrentAccount
from src.services import Bank


class TestDeposit(unittest.TestCase):

    def setUp(self) -> None:
        self.acc = SavingsAccount("S001", "Alice")

    def test_deposit_increases_balance(self) -> None:
        self.acc.deposit(500.0)
        self.assertEqual(self.acc.get_balance(), 500.0)

    def test_deposit_zero_raises(self) -> None:
        with self.assertRaises(ValueError):
            self.acc.deposit(0)

    def test_deposit_negative_raises(self) -> None:
        with self.assertRaises(ValueError):
            self.acc.deposit(-100)

    def test_deposit_records_transaction(self) -> None:
        self.acc.deposit(200.0)
        history = self.acc.statement()
        self.assertEqual(len(history), 1)
        self.assertEqual(history[0][1], "deposit")
        self.assertEqual(history[0][2], 200.0)


class TestSavingsWithdraw(unittest.TestCase):

    def setUp(self) -> None:
        self.acc = SavingsAccount("S002", "Bob")
        self.acc.deposit(1000.0)

    def test_withdraw_reduces_balance(self) -> None:
        self.acc.withdraw(400.0)
        self.assertEqual(self.acc.get_balance(), 600.0)

    def test_savings_overdraft_rejected(self) -> None:
        """Savings balance must never go below 0."""
        with self.assertRaises(ValueError):
            self.acc.withdraw(1001.0)

    def test_savings_exact_balance_withdrawal_allowed(self) -> None:
        self.acc.withdraw(1000.0)
        self.assertEqual(self.acc.get_balance(), 0.0)

    def test_withdraw_zero_raises(self) -> None:
        with self.assertRaises(ValueError):
            self.acc.withdraw(0)


class TestCurrentAccountOverdraft(unittest.TestCase):

    def setUp(self) -> None:
        self.acc = CurrentAccount("C001", "Carol", overdraft_limit=500.0)
        self.acc.deposit(100.0)

    def test_overdraft_within_limit_allowed(self) -> None:
        """Balance can go negative up to -overdraft_limit."""
        self.acc.withdraw(500.0)  # balance becomes -400
        self.assertEqual(self.acc.get_balance(), -400.0)

    def test_overdraft_at_exact_limit_allowed(self) -> None:
        self.acc.withdraw(600.0)  # balance becomes -500 (exactly at limit)
        self.assertEqual(self.acc.get_balance(), -500.0)

    def test_overdraft_exceeds_limit_rejected(self) -> None:
        with self.assertRaises(ValueError):
            self.acc.withdraw(601.0)  # would exceed -500 limit


class TestTransfer(unittest.TestCase):

    def setUp(self) -> None:
        self.sender = SavingsAccount("S010", "Dave")
        self.receiver = SavingsAccount("S011", "Eve")
        self.sender.deposit(800.0)

    def test_transfer_moves_money(self) -> None:
        self.sender.transfer(self.receiver, 300.0)
        self.assertEqual(self.sender.get_balance(), 500.0)
        self.assertEqual(self.receiver.get_balance(), 300.0)

    def test_transfer_atomicity_on_failure(self) -> None:
        """If withdraw fails, receiver must NOT receive any money."""
        initial_receiver_balance = self.receiver.get_balance()
        with self.assertRaises(ValueError):
            self.sender.transfer(self.receiver, 9000.0)
        self.assertEqual(self.receiver.get_balance(), initial_receiver_balance)

    def test_transfer_to_same_account_raises(self) -> None:
        with self.assertRaises(ValueError):
            self.sender.transfer(self.sender, 100.0)

    def test_transfer_negative_raises(self) -> None:
        with self.assertRaises(ValueError):
            self.sender.transfer(self.receiver, -50.0)


class TestTransactionHistory(unittest.TestCase):

    def setUp(self) -> None:
        self.acc = SavingsAccount("S020", "Frank")

    def test_history_grows_with_each_operation(self) -> None:
        self.assertEqual(len(self.acc.statement()), 0)
        self.acc.deposit(100)
        self.assertEqual(len(self.acc.statement()), 1)
        self.acc.deposit(50)
        self.assertEqual(len(self.acc.statement()), 2)
        self.acc.withdraw(30)
        self.assertEqual(len(self.acc.statement()), 3)

    def test_statement_returns_copy(self) -> None:
        """Mutating the returned list must not affect internal history."""
        self.acc.deposit(100)
        history = self.acc.statement()
        history.clear()
        self.assertEqual(len(self.acc.statement()), 1)


class TestBank(unittest.TestCase):

    def setUp(self) -> None:
        self.bank = Bank()
        self.bank.open_account(SavingsAccount("S100", "Grace"))
        self.bank.open_account(CurrentAccount("C100", "Hank"))

    def test_duplicate_account_id_raises(self) -> None:
        with self.assertRaises(ValueError):
            self.bank.open_account(SavingsAccount("S100", "Other"))

    def test_get_nonexistent_account_raises(self) -> None:
        with self.assertRaises(KeyError):
            self.bank.get_account("XXXX")

    def test_bank_transfer_updates_both_accounts(self) -> None:
        self.bank.deposit("S100", 1000)
        self.bank.transfer("S100", "C100", 400)
        self.assertEqual(self.bank.get_account("S100").get_balance(), 600)
        self.assertEqual(self.bank.get_account("C100").get_balance(), 400)


if __name__ == "__main__":
    unittest.main()