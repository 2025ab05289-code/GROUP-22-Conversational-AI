"""A deterministic, multi-turn dialogue manager for budget conversations."""
import re
from .budget_calculator import calculate_budget, format_inr
from .context_manager import DEFAULT_CATEGORIES, set_income, set_expense
from .validators import parse_amount

CATEGORY_ALIASES = {
    "housing": "rent", "house": "rent", "accommodation": "rent",
    "groceries": "food", "dining": "food", "travel": "transport",
    "electricity": "utilities", "bills": "utilities", "misc": "other",
}


def _category_in(text):
    lowered = text.lower()
    candidates = sorted(set(DEFAULT_CATEGORIES) | set(CATEGORY_ALIASES), key=len, reverse=True)
    for candidate in candidates:
        if re.search(rf"\b{re.escape(candidate)}\b", lowered):
            return CATEGORY_ALIASES.get(candidate, candidate)
    return None


def _amount_in(text):
    match = re.search(r"(?:₹\s*)?(-?\d[\d,]*(?:\.\d{1,2})?)", text)
    return match.group(1) if match else None


def handle_message(state, message):
    """Update state and return a response. Never discards prior context on correction."""
    text = (message or "").strip()
    if not text:
        return "Please enter a message so I can help with your budget."

    lowered = text.lower()
    amount_text = _amount_in(text)
    category = _category_in(text)

    # Explicit reset is the only command that clears the conversation budget.
    if lowered in {"reset", "start over", "clear budget"}:
        state.update({"income": None, "expenses": {}, "pending_field": None, "history": []})
        return "I've cleared this budget. Let's start again. What is your monthly income?"

    if any(word in lowered for word in ["income", "salary", "earn"]):
        if amount_text is None:
            state["pending_field"] = "income"
            return "What is your monthly income? Please enter an amount in rupees."
        try:
            amount = parse_amount(amount_text)
        except ValueError as exc:
            return str(exc)
        set_income(state, amount)
        state["pending_field"] = None
        if not state["expenses"]:
            return f"Got it. Your monthly income is {format_inr(amount)}. Tell me an expense, for example: rent 12000."
        return _summary(state)

    if lowered in {"summary", "show summary", "calculate", "calculate savings", "how much can i save?", "how much can i save"}:
        if state["income"] is None:
            state["pending_field"] = "income"
            return "I need your monthly income first. What is your monthly income in rupees?"
        if not state["expenses"]:
            return "I have your income, but no expenses yet. Tell me an expense, for example: food 5000."
        return _summary(state)

    if amount_text is not None and category is not None:
        try:
            amount = parse_amount(amount_text)
        except ValueError as exc:
            return str(exc)
        set_expense(state, category, amount)
        state["pending_field"] = None
        return f"Updated {category} to {format_inr(amount)}. " + (_summary(state) if state["income"] is not None else "What is your monthly income?")

    if category is not None and amount_text is None:
        state["pending_field"] = f"expense:{category}"
        return f"How much do you spend on {category} each month?"

    if amount_text is not None and state.get("pending_field"):
        try:
            amount = parse_amount(amount_text)
        except ValueError as exc:
            return str(exc)
        pending = state["pending_field"]
        if pending == "income":
            set_income(state, amount)
            state["pending_field"] = None
            return f"Thanks. Monthly income set to {format_inr(amount)}. Now tell me your expenses, such as rent 12000."
        if pending.startswith("expense:"):
            category = pending.split(":", 1)[1]
            set_expense(state, category, amount)
            state["pending_field"] = None
            return f"Thanks. {category.title()} set to {format_inr(amount)}. " + (_summary(state) if state["income"] is not None else "What is your monthly income?")

    if "invest" in lowered or "save" in lowered:
        if state["income"] is None:
            return "I can estimate that after we add your monthly income and expenses. What is your monthly income?"
        return _summary(state)

    return "I can help track monthly income and expenses. Try 'salary 80000', 'rent 15000', 'food 6000', or 'show summary'. You can correct an amount at any time."


def _summary(state):
    result = calculate_budget(state["income"], state["expenses"])
    expenses_text = ", ".join(f"{k}: {format_inr(v)}" for k, v in sorted(state["expenses"].items()))
    status = "You are over budget." if result["over_budget"] else "This is the amount left after recorded expenses."
    return (
        f"Your monthly income is {format_inr(result['income'])}. Recorded expenses total "
        f"{format_inr(result['total_expenses'])} ({expenses_text}). Your remaining amount is "
        f"{format_inr(result['remaining_savings'])}, with a savings rate of "
        f"{result['savings_rate_percent']:.1f}%. {status}"
    )
