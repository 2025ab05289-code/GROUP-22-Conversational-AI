"""Conversation state management. State is session-scoped in the Streamlit app."""

DEFAULT_CATEGORIES = ["rent", "food", "transport", "utilities", "shopping", "other"]


def new_budget_state():
    return {"income": None, "expenses": {}, "pending_field": None, "history": []}


def set_income(state, amount):
    state["income"] = float(amount)
    return state


def set_expense(state, category, amount):
    state["expenses"][category.lower()] = float(amount)
    return state


def missing_categories(state):
    return [c for c in DEFAULT_CATEGORIES if c not in state["expenses"]]
