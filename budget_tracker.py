#!/usr/bin/env python3
"""
Budget Tracker - A simple command-line tool to track income and expenses.
"""

import json
import os
from datetime import datetime


class BudgetTracker:
    """Tracks income and expenses, and reports your balance."""

    def __init__(self, filename='budget.json'):
        self.filename = filename
        self.transactions = self.load_transactions()

    def load_transactions(self):
        """Load transactions from JSON file."""
        if os.path.exists(self.filename):
            with open(self.filename, 'r') as f:
                return json.load(f)
        return []

    def save_transactions(self):
        """Save transactions to JSON file."""
        with open(self.filename, 'w') as f:
            json.dump(self.transactions, f, indent=2)

    def add_income(self, description, amount):
        """Record a source of income."""
        transaction = {
            'id': len(self.transactions) + 1,
            'type': 'income',
            'description': description,
            'amount': round(float(amount), 2),
            'date': datetime.now().strftime('%Y-%m-%d')
        }
        self.transactions.append(transaction)
        self.save_transactions()
        print(f"+ Income added: {description} (${amount:.2f})")

    def add_expense(self, description, amount):
        """Record an expense."""
        transaction = {
            'id': len(self.transactions) + 1,
            'type': 'expense',
            'description': description,
            'amount': round(float(amount), 2),
            'date': datetime.now().strftime('%Y-%m-%d')
        }
        self.transactions.append(transaction)
        self.save_transactions()
        print(f"- Expense added: {description} (${amount:.2f})")

    def list_transactions(self):
        """Display all transactions."""
        if not self.transactions:
            print("No transactions yet! Try:")
            print("  python budget_tracker.py income 'Paycheck' 1500")
            print("  python budget_tracker.py expense 'Rent' 800")
            return

        print("\n💰 Budget Transactions:")
        print("-" * 55)
        for t in self.transactions:
            sign = "+" if t['type'] == 'income' else "-"
            label = "INC" if t['type'] == 'income' else "EXP"
            print(f"[{t['id']:>3}] {t['date']}  [{label}]  {sign}${t['amount']:>8.2f}  {t['description']}")
        print("-" * 55)

    def summary(self):
        """Print a summary of income, expenses, and balance."""
        total_income = sum(t['amount'] for t in self.transactions if t['type'] == 'income')
        total_expenses = sum(t['amount'] for t in self.transactions if t['type'] == 'expense')
        balance = total_income - total_expenses

        print("\n📊 Budget Summary:")
        print("-" * 35)
        print(f"  Total Income:   +${total_income:>8.2f}")
        print(f"  Total Expenses: -${total_expenses:>8.2f}")
        print("-" * 35)
        if balance >= 0:
            print(f"  Balance:         ${balance:>8.2f}  ✓")
        else:
            print(f"  Balance:        -${abs(balance):>8.2f}  ⚠ Overspent!")
        print("-" * 35)

    def delete_transaction(self, transaction_id):
        """Delete a transaction by ID."""
        for i, t in enumerate(self.transactions):
            if t['id'] == transaction_id:
                deleted = self.transactions.pop(i)
                self.save_transactions()
                sign = "+" if deleted['type'] == 'income' else "-"
                print(f"Deleted [{deleted['id']}] {deleted['description']} ({sign}${deleted['amount']:.2f})")
                return
        print(f"Transaction {transaction_id} not found.")


def print_help():
    print("Budget Tracker - Track your income and expenses!")
    print("\nUsage:")
    print("  python budget_tracker.py income 'description' <amount>  - Add income")
    print("  python budget_tracker.py expense 'description' <amount> - Add expense")
    print("  python budget_tracker.py list                           - Show all transactions")
    print("  python budget_tracker.py summary                        - Show balance summary")
    print("  python budget_tracker.py delete <id>                    - Delete a transaction")
    print("\nExamples:")
    print("  python budget_tracker.py income 'Paycheck' 2000")
    print("  python budget_tracker.py expense 'Rent' 800")
    print("  python budget_tracker.py expense 'Groceries' 75.50")
    print("  python budget_tracker.py summary")


def main():
    import sys

    tracker = BudgetTracker()

    if len(sys.argv) < 2:
        print_help()
        return

    command = sys.argv[1].lower()

    if command == 'help':
        print_help()

    elif command == 'income':
        if len(sys.argv) < 4:
            print("Usage: python budget_tracker.py income 'description' <amount>")
        else:
            try:
                amount = float(sys.argv[-1])
                description = ' '.join(sys.argv[2:-1])
                tracker.add_income(description, amount)
            except ValueError:
                print("Amount must be a number (e.g., 1500 or 75.50)")

    elif command == 'expense':
        if len(sys.argv) < 4:
            print("Usage: python budget_tracker.py expense 'description' <amount>")
        else:
            try:
                amount = float(sys.argv[-1])
                description = ' '.join(sys.argv[2:-1])
                tracker.add_expense(description, amount)
            except ValueError:
                print("Amount must be a number (e.g., 800 or 75.50)")

    elif command == 'list':
        tracker.list_transactions()

    elif command == 'summary':
        tracker.summary()

    elif command == 'delete':
        if len(sys.argv) < 3:
            print("Usage: python budget_tracker.py delete <id>")
        else:
            try:
                tracker.delete_transaction(int(sys.argv[2]))
            except ValueError:
                print("ID must be a whole number (e.g., 3)")

    else:
        print(f"Unknown command: {command}")
        print("Run 'python budget_tracker.py help' to see available commands.")


if __name__ == '__main__':
    main()
