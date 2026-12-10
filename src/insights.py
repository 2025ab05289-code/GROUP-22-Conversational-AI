from collections import defaultdict
from datetime import date


def month_totals(transactions):
    totals = defaultdict(float)
    for row in transactions: totals[row["txn_date"][:7]] += float(row["amount"])
    return dict(sorted(totals.items()))


def forecast_month_end(transactions, today=None):
    today = today or date.today()
    month = today.strftime("%Y-%m")
    spent = sum(float(t["amount"]) for t in transactions if t["txn_date"][:7] == month)
    days_elapsed = max(today.day, 1)
    days_in_month = 31 if today.month in (1,3,5,7,8,10,12) else 30 if today.month in (4,6,9,11) else 29 if today.month == 2 and today.year % 4 == 0 else 28 if today.month == 2 else 30
    return round(spent / days_elapsed * days_in_month, 2)


def category_totals(transactions):
    result = defaultdict(float)
    for t in transactions: result[t["category"]] += float(t["amount"])
    return dict(result)


def goal_monthly_contribution(target, current, deadline, today=None):
    today = today or date.today()
    end = date.fromisoformat(deadline)
    months = max((end.year-today.year)*12 + end.month-today.month, 1)
    return round(max(float(target)-float(current), 0)/months, 2), months
