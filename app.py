#!/usr/bin/env python3
"""
Budget Tracker Web App - Flask server that wraps BudgetTracker.
Run with: python app.py
Then open http://localhost:5000 in any browser.
"""

from flask import Flask, jsonify, redirect, render_template, request, url_for
from budget_tracker import BudgetTracker

app = Flask(__name__)
tracker = BudgetTracker()


@app.route('/')
def index():
    month = request.args.get('month', '')
    category = request.args.get('category', '')
    type_filter = request.args.get('type', '')
    search = request.args.get('search', '').strip()

    transactions = tracker.transactions

    if search:
        transactions = [t for t in transactions if search.lower() in t['description'].lower()]
    if month:
        transactions = [t for t in transactions if t['date'].startswith(month)]
    if category:
        transactions = [t for t in transactions if t['category'].lower() == category.lower()]
    if type_filter:
        transactions = [t for t in transactions if t['type'] == type_filter]

    # Summary figures (unfiltered for the balance cards)
    all_t = tracker.transactions
    total_income = sum(t['amount'] for t in all_t if t['type'] == 'income')
    total_expenses = sum(t['amount'] for t in all_t if t['type'] == 'expense')
    balance = total_income - total_expenses

    # Category breakdown for expenses
    categories = {}
    for t in all_t:
        if t['type'] == 'expense':
            cat = t.get('category', 'General')
            categories[cat] = categories.get(cat, 0) + t['amount']
    categories = sorted(categories.items(), key=lambda x: -x[1])

    # All unique categories for filter dropdown
    all_categories = sorted({t.get('category', '') for t in all_t if t.get('category')})

    return render_template(
        'index.html',
        transactions=list(reversed(transactions)),
        total_income=total_income,
        total_expenses=total_expenses,
        balance=balance,
        categories=categories,
        all_categories=all_categories,
        filters={'month': month, 'category': category, 'type': type_filter, 'search': search},
    )


@app.route('/add', methods=['POST'])
def add():
    t_type = request.form.get('type')
    description = request.form.get('description', '').strip()
    category = request.form.get('category', '').strip()
    try:
        amount = float(request.form.get('amount', 0))
    except ValueError:
        return redirect(url_for('index'))

    if not description or amount <= 0:
        return redirect(url_for('index'))

    if t_type == 'income':
        tracker.add_income(description, amount, category or 'Income')
    elif t_type == 'expense':
        tracker.add_expense(description, amount, category or 'General')

    return redirect(url_for('index'))


@app.route('/delete/<int:transaction_id>', methods=['POST'])
def delete(transaction_id):
    tracker.delete_transaction(transaction_id)
    return redirect(url_for('index'))


@app.route('/edit/<int:transaction_id>', methods=['POST'])
def edit(transaction_id):
    description = request.form.get('description', '').strip() or None
    category = request.form.get('category', '').strip() or None
    amount_raw = request.form.get('amount', '').strip()
    amount = float(amount_raw) if amount_raw else None
    tracker.edit_transaction(transaction_id, description=description, amount=amount, category=category)
    return redirect(url_for('index'))


if __name__ == '__main__':
    # host='0.0.0.0' makes it reachable on your local network (e.g. from iPhone on same Wi-Fi)
    app.run(host='0.0.0.0', port=5000, debug=False)
