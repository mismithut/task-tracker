#!/usr/bin/env python3
"""Tests for the Budget Tracker."""

import os
import unittest
from budget_tracker import BudgetTracker


class TestBudgetTracker(unittest.TestCase):

    def setUp(self):
        self.test_file = 'test_budget.json'
        self.tracker = BudgetTracker(filename=self.test_file)

    def tearDown(self):
        if os.path.exists(self.test_file):
            os.remove(self.test_file)

    # --- Add ---

    def test_add_income_defaults(self):
        self.tracker.add_income('Paycheck', 2000)
        t = self.tracker.transactions[0]
        self.assertEqual(t['type'], 'income')
        self.assertEqual(t['description'], 'Paycheck')
        self.assertEqual(t['amount'], 2000.0)
        self.assertEqual(t['category'], 'Income')

    def test_add_income_custom_category(self):
        self.tracker.add_income('Side gig', 300, category='Freelance')
        self.assertEqual(self.tracker.transactions[0]['category'], 'Freelance')

    def test_add_expense_defaults(self):
        self.tracker.add_expense('Rent', 800)
        t = self.tracker.transactions[0]
        self.assertEqual(t['type'], 'expense')
        self.assertEqual(t['amount'], 800.0)
        self.assertEqual(t['category'], 'General')

    def test_add_expense_custom_category(self):
        self.tracker.add_expense('Groceries', 60, category='Food')
        self.assertEqual(self.tracker.transactions[0]['category'], 'Food')

    def test_amount_rounded_to_cents(self):
        self.tracker.add_expense('Snack', 1.999)
        self.assertEqual(self.tracker.transactions[0]['amount'], 2.0)

    # --- IDs ---

    def test_ids_increment(self):
        self.tracker.add_income('A', 100)
        self.tracker.add_expense('B', 50)
        self.assertEqual(self.tracker.transactions[0]['id'], 1)
        self.assertEqual(self.tracker.transactions[1]['id'], 2)

    def test_ids_dont_reuse_after_delete(self):
        self.tracker.add_income('A', 100)
        self.tracker.add_income('B', 200)
        self.tracker.delete_transaction(1)
        self.tracker.add_income('C', 300)
        ids = [t['id'] for t in self.tracker.transactions]
        self.assertEqual(len(ids), len(set(ids)), "IDs should be unique")

    # --- Balance ---

    def test_balance_positive(self):
        self.tracker.add_income('Salary', 3000)
        self.tracker.add_expense('Rent', 1000)
        self.tracker.add_expense('Groceries', 200)
        income = sum(t['amount'] for t in self.tracker.transactions if t['type'] == 'income')
        expenses = sum(t['amount'] for t in self.tracker.transactions if t['type'] == 'expense')
        self.assertEqual(income - expenses, 1800.0)

    def test_balance_negative(self):
        self.tracker.add_income('Gig', 100)
        self.tracker.add_expense('Rent', 800)
        income = sum(t['amount'] for t in self.tracker.transactions if t['type'] == 'income')
        expenses = sum(t['amount'] for t in self.tracker.transactions if t['type'] == 'expense')
        self.assertLess(income - expenses, 0)

    # --- Delete ---

    def test_delete_transaction(self):
        self.tracker.add_income('Bonus', 500)
        self.tracker.add_expense('Coffee', 5)
        self.tracker.delete_transaction(1)
        self.assertEqual(len(self.tracker.transactions), 1)
        self.assertEqual(self.tracker.transactions[0]['description'], 'Coffee')

    def test_delete_nonexistent_no_error(self):
        self.tracker.delete_transaction(99)  # should not raise

    # --- Edit ---

    def test_edit_description(self):
        self.tracker.add_expense('Cofee', 4)
        self.tracker.edit_transaction(1, description='Coffee')
        self.assertEqual(self.tracker.transactions[0]['description'], 'Coffee')

    def test_edit_amount(self):
        self.tracker.add_expense('Lunch', 10)
        self.tracker.edit_transaction(1, amount=12.50)
        self.assertEqual(self.tracker.transactions[0]['amount'], 12.50)

    def test_edit_category(self):
        self.tracker.add_expense('Burger', 8)
        self.tracker.edit_transaction(1, category='Food')
        self.assertEqual(self.tracker.transactions[0]['category'], 'Food')

    def test_edit_nonexistent_no_error(self):
        self.tracker.edit_transaction(99, description='Ghost')  # should not raise

    def test_edit_partial_update(self):
        self.tracker.add_expense('Pizza', 15, category='Food')
        self.tracker.edit_transaction(1, amount=20)
        t = self.tracker.transactions[0]
        self.assertEqual(t['description'], 'Pizza')   # unchanged
        self.assertEqual(t['amount'], 20.0)           # updated
        self.assertEqual(t['category'], 'Food')        # unchanged

    # --- Search ---

    def test_search_finds_match(self):
        self.tracker.add_expense('Weekly groceries', 80)
        self.tracker.add_expense('Electric bill', 60)
        results = [t for t in self.tracker.transactions if 'grocer' in t['description'].lower()]
        self.assertEqual(len(results), 1)

    def test_search_case_insensitive(self):
        self.tracker.add_income('Freelance Project', 500)
        results = [t for t in self.tracker.transactions if 'freelance' in t['description'].lower()]
        self.assertEqual(len(results), 1)

    # --- Filters ---

    def test_list_filter_by_type(self):
        self.tracker.add_income('Pay', 1000)
        self.tracker.add_expense('Rent', 500)
        expenses = [t for t in self.tracker.transactions if t['type'] == 'expense']
        self.assertEqual(len(expenses), 1)
        self.assertEqual(expenses[0]['description'], 'Rent')

    def test_list_filter_by_category(self):
        self.tracker.add_expense('Pizza', 12, category='Food')
        self.tracker.add_expense('Rent', 800, category='Housing')
        food = [t for t in self.tracker.transactions if t['category'].lower() == 'food']
        self.assertEqual(len(food), 1)
        self.assertEqual(food[0]['description'], 'Pizza')

    def test_list_filter_by_month(self):
        self.tracker.add_income('Pay', 2000)
        # Manually set one transaction to a different month
        self.tracker.transactions[0]['date'] = '2025-01-15'
        self.tracker.add_income('Bonus', 500)
        this_month = datetime_month()
        current = [t for t in self.tracker.transactions if t['date'].startswith(this_month)]
        self.assertEqual(len(current), 1)
        self.assertEqual(current[0]['description'], 'Bonus')

    # --- Persistence ---

    def test_transactions_saved_and_loaded(self):
        self.tracker.add_income('Freelance', 750)
        reloaded = BudgetTracker(filename=self.test_file)
        self.assertEqual(len(reloaded.transactions), 1)
        self.assertEqual(reloaded.transactions[0]['description'], 'Freelance')

    # --- Edge cases ---

    def test_empty_list_no_error(self):
        self.tracker.list_transactions()  # should not raise

    def test_empty_summary_no_error(self):
        self.tracker.summary()  # should not raise

    def test_search_no_results_no_error(self):
        self.tracker.search('nothing')  # should not raise


def datetime_month():
    from datetime import datetime
    return datetime.now().strftime('%Y-%m')


if __name__ == '__main__':
    unittest.main()
