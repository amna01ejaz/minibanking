"""
Mini Banking System — Command Line Interface
All input()/print() calls live here; business logic stays in src/.
"""

from __future__ import annotations
import sys
import os

# Allow running from project root
sys.path.insert(0, os.path.dirname(__file__))

from src.models import SavingsAccount, CurrentAccount
from src.services import Bank


def print_menu() -> None:
    print("\n========== Mini Banking System ==========")
    print("1. Open Savings Account")
    print("2. Open Current Account")
    print("3. Deposit")
    print("4. Withdraw")
    print("5. Transfer")
    print("6. View Balance")
    print("7. View Statement")
    print("8. List All Accounts")
    print("0. Exit")
    print("=========================================")


def get_float(prompt: str) -> float:
    while True:
        try:
            return float(input(prompt))
        except ValueError:
            print("  Please enter a valid number.")


def run_cli() -> None:
    bank = Bank()

    while True:
        print_menu()
        choice = input("Select option: ").strip()

        try:
            if choice == "1":
                acc_id = input("Account ID: ").strip()
                owner = input("Owner name: ").strip()
                rate = get_float("Interest rate (e.g. 0.03): ")
                account = SavingsAccount(acc_id, owner, interest_rate=rate)
                bank.open_account(account)
                print(f"  Savings account '{acc_id}' opened for {owner}.")

            elif choice == "2":
                acc_id = input("Account ID: ").strip()
                owner = input("Owner name: ").strip()
                limit = get_float("Overdraft limit (default 500): ")
                account = CurrentAccount(acc_id, owner, overdraft_limit=limit)
                bank.open_account(account)
                print(f"  Current account '{acc_id}' opened for {owner}.")

            elif choice == "3":
                acc_id = input("Account ID: ").strip()
                amount = get_float("Amount to deposit: ")
                bank.deposit(acc_id, amount)
                bal = bank.get_account(acc_id).get_balance()
                print(f"  Deposited {amount:.2f}. New balance: {bal:.2f}")

            elif choice == "4":
                acc_id = input("Account ID: ").strip()
                amount = get_float("Amount to withdraw: ")
                bank.withdraw(acc_id, amount)
                bal = bank.get_account(acc_id).get_balance()
                print(f"  Withdrew {amount:.2f}. New balance: {bal:.2f}")

            elif choice == "5":
                from_id = input("From Account ID: ").strip()
                to_id = input("To Account ID: ").strip()
                amount = get_float("Amount to transfer: ")
                bank.transfer(from_id, to_id, amount)
                print(f"  Transferred {amount:.2f} from '{from_id}' to '{to_id}'.")

            elif choice == "6":
                acc_id = input("Account ID: ").strip()
                bal = bank.get_account(acc_id).get_balance()
                print(f"  Balance for '{acc_id}': {bal:.2f}")

            elif choice == "7":
                acc_id = input("Account ID: ").strip()
                history = bank.statement(acc_id)
                if not history:
                    print("  No transactions yet.")
                else:
                    print(f"\n  {'Date':<12} {'Type':<12} {'Amount':>10} {'Balance':>10}")
                    print("  " + "-" * 46)
                    for date_s, typ, amt, bal in history:
                        print(f"  {date_s:<12} {typ:<12} {amt:>10.2f} {bal:>10.2f}")

            elif choice == "8":
                accounts = bank.list_accounts()
                if not accounts:
                    print("  No accounts registered.")
                else:
                    for acc in accounts:
                        print(f"  {acc}")

            elif choice == "0":
                print("Goodbye!")
                break

            else:
                print("  Invalid option, please try again.")

        except (ValueError, KeyError) as e:
            print(f"  Error: {e}")


if __name__ == "__main__":
    run_cli()