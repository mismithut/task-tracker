#!/usr/bin/env python3
"""
Budget Tracker - A simple command-line tool to track income and expenses.
"""

import argparse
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

    def _next_id(self):
        return max((t['id'] for t in self.transactions), default=0) + 1

    def add_income(self, description, amount, category='Income'):
        """Record a source of income."""
        transaction = {
            'id': self._next_id(),
            'type': 'income',
            'description': description,
            'amount': round(float(amount), 2),
            'category': category,
            'date': datetime.now().strftime('%Y-%m-%d'),
        }
        self.transactions.append(transaction)
        self.save_transactions()
        print(f"+ Income added: {description} (${transaction['amount']:.2f}) [{category}]")

    def add_expense(self, description, amount, category='General'):
        """Record an expense."""
        transaction = {
            'id': self._next_id(),
            'type': 'expense',
            'description': description,
            'amount': round(float(amount), 2),
            'category': category,
            'date': datetime.now().strftime('%Y-%m-%d'),
        }
        self.transactions.append(transaction)
        self.save_transactions()
        print(f"- Expense added: {description} (${transaction['amount']:.2f}) [{category}]")

    def list_transactions(self, month=None, category=None, type_filter=None):
        """Display transactions, with optional filters."""
        results = self.transactions

        if month:
            results = [t for t in results if t['date'].startswith(month)]
        if category:
            results = [t for t in results if t['category'].lower() == category.lower()]
        if type_filter:
            results = [t for t in results if t['type'] == type_filter]

        if not results:
            if month or category or type_filter:
                print("No transactions match those filters.")
            else:
                print("No transactions yet! Try:")
                print("  python budget_tracker.py income 'Paycheck' 1500")
                print("  python budget_tracker.py expense 'Rent' 800")
            return

        filter_desc = _build_filter_desc(month, category, type_filter)
        print(f"\n💰 Transactions{filter_desc}:")
        print("-" * 65)
        for t in results:
            sign = "+" if t['type'] == 'income' else "-"
            label = "INC" if t['type'] == 'income' else "EXP"
            cat = t.get('category', '')
            print(
                f"[{t['id']:>3}] {t['date']}  [{label}]  {sign}${t['amount']:>8.2f}"
                f"  {t['description']:<22} [{cat}]"
            )
        print("-" * 65)

    def summary(self, month=None):
        """Print a summary of income, expenses, balance, and category breakdown."""
        transactions = self.transactions
        if month:
            transactions = [t for t in transactions if t['date'].startswith(month)]

        if not transactions:
            label = f" for {month}" if month else ""
            print(f"No transactions{label} to summarize.")
            return

        income_items = [t for t in transactions if t['type'] == 'income']
        expense_items = [t for t in transactions if t['type'] == 'expense']
        total_income = sum(t['amount'] for t in income_items)
        total_expenses = sum(t['amount'] for t in expense_items)
        balance = total_income - total_expenses

        month_label = f" ({month})" if month else ""
        print(f"\n📊 Budget Summary{month_label}:")
        print("-" * 38)
        print(f"  Total Income:    +${total_income:>8.2f}")
        print(f"  Total Expenses:  -${total_expenses:>8.2f}")
        print("-" * 38)
        if balance >= 0:
            print(f"  Balance:          ${balance:>8.2f}  ✓")
        else:
            print(f"  Balance:         -${abs(balance):>8.2f}  ⚠ Overspent!")
        print("-" * 38)

        # Category breakdown
        categories = {}
        for t in expense_items:
            cat = t.get('category', 'General')
            categories[cat] = categories.get(cat, 0) + t['amount']

        if categories:
            print("\n  Expenses by category:")
            for cat, total in sorted(categories.items(), key=lambda x: -x[1]):
                pct = (total / total_expenses * 100) if total_expenses else 0
                print(f"    {cat:<20} ${total:>8.2f}  ({pct:.0f}%)")
            print()

    def search(self, keyword):
        """Find transactions whose description contains keyword (case-insensitive)."""
        keyword_lower = keyword.lower()
        results = [t for t in self.transactions if keyword_lower in t['description'].lower()]

        if not results:
            print(f"No transactions found matching '{keyword}'.")
            return

        print(f"\n🔍 Results for '{keyword}':")
        print("-" * 65)
        for t in results:
            sign = "+" if t['type'] == 'income' else "-"
            label = "INC" if t['type'] == 'income' else "EXP"
            cat = t.get('category', '')
            print(
                f"[{t['id']:>3}] {t['date']}  [{label}]  {sign}${t['amount']:>8.2f}"
                f"  {t['description']:<22} [{cat}]"
            )
        print("-" * 65)

    def edit_transaction(self, transaction_id, description=None, amount=None, category=None):
        """Edit fields of an existing transaction."""
        for t in self.transactions:
            if t['id'] == transaction_id:
                if description is not None:
                    t['description'] = description
                if amount is not None:
                    t['amount'] = round(float(amount), 2)
                if category is not None:
                    t['category'] = category
                self.save_transactions()
                print(f"Updated [{t['id']}]: {t['description']} | ${t['amount']:.2f} | [{t.get('category', '')}]")
                return
        print(f"Transaction {transaction_id} not found.")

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


def _build_filter_desc(month, category, type_filter):
    parts = []
    if month:
        parts.append(month)
    if category:
        parts.append(category)
    if type_filter:
        parts.append(type_filter)
    return " — " + ", ".join(parts) if parts else ""


def build_parser():
    parser = argparse.ArgumentParser(
        prog='budget_tracker.py',
        description='Budget Tracker — track your income and expenses from the command line.',
    )
    sub = parser.add_subparsers(dest='command', metavar='command')

    # income
    p_income = sub.add_parser('income', help="Add an income transaction")
    p_income.add_argument('description', help="What the income is (e.g. 'Paycheck')")
    p_income.add_argument('amount', type=float, help="Amount (e.g. 2000 or 75.50)")
    p_income.add_argument('--category', default='Income', help="Category label (default: Income)")

    # expense
    p_expense = sub.add_parser('expense', help="Add an expense transaction")
    p_expense.add_argument('description', help="What the expense is (e.g. 'Rent')")
    p_expense.add_argument('amount', type=float, help="Amount (e.g. 800 or 12.99)")
    p_expense.add_argument('--category', default='General', help="Category label (default: General)")

    # list
    p_list = sub.add_parser('list', help="Show transactions")
    p_list.add_argument('--month', metavar='YYYY-MM', help="Filter by month (e.g. 2026-03)")
    p_list.add_argument('--category', help="Filter by category (e.g. Food)")
    p_list.add_argument('--type', dest='type_filter', choices=['income', 'expense'], help="Show only income or expense")

    # summary
    p_summary = sub.add_parser('summary', help="Show totals and category breakdown")
    p_summary.add_argument('--month', metavar='YYYY-MM', help="Limit summary to a specific month")

    # search
    p_search = sub.add_parser('search', help="Find transactions by keyword")
    p_search.add_argument('keyword', help="Word to search for in descriptions")

    # edit
    p_edit = sub.add_parser('edit', help="Edit an existing transaction")
    p_edit.add_argument('id', type=int, help="Transaction ID to edit")
    p_edit.add_argument('--description', help="New description")
    p_edit.add_argument('--amount', type=float, help="New amount")
    p_edit.add_argument('--category', help="New category")

    # delete
    p_delete = sub.add_parser('delete', help="Delete a transaction by ID")
    p_delete.add_argument('id', type=int, help="Transaction ID to delete")

    return parser


def main():
    parser = build_parser()
    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        return

    tracker = BudgetTracker()

    if args.command == 'income':
        tracker.add_income(args.description, args.amount, args.category)
    elif args.command == 'expense':
        tracker.add_expense(args.description, args.amount, args.category)
    elif args.command == 'list':
        tracker.list_transactions(
            month=args.month,
            category=args.category,
            type_filter=args.type_filter,
        )
    elif args.command == 'summary':
        tracker.summary(month=args.month)
    elif args.command == 'search':
        tracker.search(args.keyword)
    elif args.command == 'edit':
        tracker.edit_transaction(args.id, args.description, args.amount, args.category)
    elif args.command == 'delete':
        tracker.delete_transaction(args.id)


if __name__ == '__main__':
    main()
