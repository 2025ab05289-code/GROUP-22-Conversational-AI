"""Input validation helpers for the Personal Budget Assistant."""


def parse_amount(value):
    """Parse a non-negative monetary amount from a user-provided value."""
    if isinstance(value, bool):
        raise ValueError("Please enter a valid non-negative number.")
    try:
        amount = float(str(value).replace(",", "").replace("₹", "").strip())
    except (TypeError, ValueError):
        raise ValueError("I couldn't read that amount. Please enter a number, e.g. 25000.")
    if amount < 0:
        raise ValueError("Amounts cannot be negative. Please enter zero or a positive amount.")
    if amount != amount or amount == float("inf"):
        raise ValueError("Please enter a finite amount.")
    return round(amount, 2)


def normalize_category(category):
    if not isinstance(category, str) or not category.strip():
        raise ValueError("Please provide an expense category, such as rent or food.")
    return category.strip().lower()
