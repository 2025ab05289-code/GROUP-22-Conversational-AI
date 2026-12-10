"""Pure calculations used by the Personal Budget Assistant."""


def calculate_budget(income, expenses):
    total_expenses = round(sum(float(v) for v in expenses.values()), 2)
    savings = round(float(income) - total_expenses, 2)
    savings_rate = round((savings / income) * 100, 2) if income > 0 else 0.0
    return {
        "income": round(float(income), 2),
        "total_expenses": total_expenses,
        "remaining_savings": savings,
        "savings_rate_percent": savings_rate,
        "over_budget": savings < 0,
    }


def format_inr(amount):
    return f"₹{amount:,.2f}"
