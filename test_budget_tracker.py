#!/usr/bin/env python3
"""Tests for the Budget Tracker."""

import json
import os
import unittest
from budget_tracker import BudgetTracker


class TestBudgetTracker(unittest.TestCase):

    def setUp(self):
        """Create a fresh tracker using a temp file before each test."""
        self.test_file = 'test_budget.json'
        self.tracker = BudgetTracker(filename=self.test_file)

    def tearDown(self):
        """Remove the temp file after each test."""
        if os.path.exists(self.test_file):
            os.remove(self.test_file)

    def test_add_income(self):
        self.tracker.add_income('Paycheck', 2000)
        self.assertEqual(len(self.tracker.transactions), 1)
        t = self.tracker.transactions[0]
        self.assertEqual(t['type'], 'income')
        self.assertEqual(t['description'], 'Paycheck')
        self.assertEqual(t['amount'], 2000.0)

    def test_add_expense(self):
        self.tracker.add_expense('Rent', 800)
        self.assertEqual(len(self.tracker.transactions), 1)
        t = self.tracker.transactions[0]
        self.assertEqual(t['type'], 'expense')
        self.assertEqual(t['description'], 'Rent')
        self.assertEqual(t['amount'], 800.0)

    def test_balance_positive(self):
        self.tracker.add_income('Salary', 3000)
        self.tracker.add_expense('Rent', 1000)
        self.tracker.add_expense('Groceries', 200)
        total_income = sum(t['amount'] for t in self.tracker.transactions if t['type'] == 'income')
        total_expenses = sum(t['amount'] for t in self.tracker.transactions if t['type'] == 'expense')
        self.assertEqual(total_income - total_expenses, 1800.0)

    def test_balance_negative(self):
        self.tracker.add_income('Gig', 100)
        self.tracker.add_expense('Rent', 800)
        total_income = sum(t['amount'] for t in self.tracker.transactions if t['type'] == 'income')
        total_expenses = sum(t['amount'] for t in self.tracker.transactions if t['type'] == 'expense')
        self.assertLess(total_income - total_expenses, 0)

    def test_delete_transaction(self):
        self.tracker.add_income('Bonus', 500)
        self.tracker.add_expense('Coffee', 5)
        self.assertEqual(len(self.tracker.transactions), 2)
        self.tracker.delete_transaction(1)
        self.assertEqual(len(self.tracker.transactions), 1)
        self.assertEqual(self.tracker.transactions[0]['description'], 'Coffee')

    def test_delete_nonexistent(self):
        # Should not raise an error
        self.tracker.delete_transaction(99)

    def test_amount_rounded_to_cents(self):
        self.tracker.add_expense('Snack', 1.999)
        self.assertEqual(self.tracker.transactions[0]['amount'], 2.0)

    def test_transactions_saved_and_loaded(self):
        self.tracker.add_income('Freelance', 750)
        # Create a new tracker from the same file — it should load the saved data
        reloaded = BudgetTracker(filename=self.test_file)
        self.assertEqual(len(reloaded.transactions), 1)
        self.assertEqual(reloaded.transactions[0]['description'], 'Freelance')

    def test_empty_list(self):
        # Should not raise any errors
        self.tracker.list_transactions()

    def test_empty_summary(self):
        # Should not raise any errors
        self.tracker.summary()


if __name__ == '__main__':
    unittest.main()
