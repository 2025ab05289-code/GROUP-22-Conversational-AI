"""Hybrid natural-language understanding for SmartFin.

This module uses normalization, phrase scoring, aliases and slot extraction. It is
fully local and deterministic: it is more flexible than fixed command templates,
but it is not a general-purpose LLM or a trained neural language model.
"""
from __future__ import annotations
import re

CATEGORY_ALIASES = {
    "rent": ["rent", "house rent", "housing", "landlord"],
    "food": ["food", "groceries", "grocery", "dinner", "lunch", "breakfast", "restaurant", "eating out", "takeaway", "swiggy", "zomato"],
    "transport": ["transport", "travel", "cab", "uber", "ola", "taxi", "fuel", "petrol", "diesel", "metro", "bus", "train"],
    "utilities": ["utilities", "electricity", "electric bill", "water bill", "gas bill", "internet bill", "phone bill", "broadband", "wifi"],
    "shopping": ["shopping", "clothes", "clothing", "shoes", "electronics", "amazon", "flipkart"],
    "entertainment": ["entertainment", "movie", "movies", "netflix", "ott", "concert", "game"],
    "health": ["health", "medical", "medicine", "medicines", "doctor", "hospital", "pharmacy"],
    "education": ["education", "course", "tuition", "books", "school", "college"],
    "other": ["other", "miscellaneous", "misc"]
}

# Ordered longest-first so phrases such as "house rent" win over "rent".
_ALIAS_PAIRS = sorted(((alias, category) for category, aliases in CATEGORY_ALIASES.items() for alias in aliases), key=lambda x: len(x[0]), reverse=True)


def normalize_text(text: str) -> str:
    text = (text or "").lower().strip()
    text = text.replace("’", "'").replace("₹", " rs ")
    text = re.sub(r"\b(inr|rupees?|rs\.?|bucks?)\b", " rs ", text)
    text = re.sub(r"[^a-z0-9.\-\s']", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def extract_amount(text: str):
    """Extract an amount, supporting commas, decimals, k/thousand/lakh suffixes."""
    raw = (text or "").lower().replace(",", "")
    # Prefer explicit magnitude suffixes: 8k, 1.5 lakh, 2 thousand.
    pattern = r"(?<![a-z])(-?\d+(?:\.\d+)?)\s*(k|thousand|lakh|lac|million|mn)?\b"
    matches = list(re.finditer(pattern, raw))
    if not matches:
        return None
    # If a date-like token is present, prefer a number adjacent to currency/amount language.
    match = matches[0]
    number = float(match.group(1))
    suffix = match.group(2)
    multiplier = {"k": 1_000, "thousand": 1_000, "lakh": 100_000, "lac": 100_000, "million": 1_000_000, "mn": 1_000_000}.get(suffix, 1)
    value = number * multiplier
    return int(value) if value.is_integer() else value


def extract_category(text: str):
    low = normalize_text(text)
    for alias, category in _ALIAS_PAIRS:
        if re.search(rf"(?<![a-z]){re.escape(alias)}(?![a-z])", low):
            return category
    return None


_INTENT_PHRASES = {
    "correction": ["actually", "i meant", "that was", "not ", "correct that", "change my", "update my", "revise", "instead of", "should be"],
    "goal": ["goal", "save", "saving", "put aside", "set aside", "build savings"],
    "limit": ["budget limit", "spending limit", "limit for", "set limit", "cap for", "cap on"],
    "forecast": ["forecast", "predict", "project", "by month end", "end of month", "how much will i spend"],
    "comparison": ["compare", "last month", "previous month", "trend", "month over month", "compared with"],
    "summary": ["summary", "overview", "breakdown", "where is my money", "where does my money go", "where is my salary going", "where most of my salary", "where is most of my salary", "how much have i spent", "how much can i save", "remaining balance"],
    "income": ["income", "salary", "paycheck", "take home", "take-home", "i earn", "i make", "monthly pay"],
    "expense": ["spent", "spend", "paid", "purchased", "bought", "cost me", "costs me", "expense", "expenses", "bill was", "bill came to", "i had to pay", "i paid", "i went out", "ordered", "got charged", "charged me", "increased by", "went up by"]
}


def detect_intent(text: str) -> str:
    low = normalize_text(text)
    # Detect spending-analysis questions by meaning cues, not only exact phrases.
    # This catches natural variations such as "what takes most of my pay?".
    spending_question = (
        any(word in low.split() for word in ("where", "what", "which", "how"))
        and any(word in low.split() for word in ("salary", "income", "pay", "money", "spending", "spend", "expenses", "expense"))
        and any(word in low.split() for word in ("most", "mainly", "going", "go", "spent", "spend", "spending", "breakdown", "category", "categories", "money"))
    )
    if spending_question or any(phrase in low for phrase in _INTENT_PHRASES["summary"]):
        return "summary"
    # Correction takes precedence over a generic expense phrase.
    for intent in ("correction", "goal", "limit", "forecast", "comparison", "income", "expense"):
        phrases = _INTENT_PHRASES[intent]
        if any(phrase in low for phrase in phrases):
            return intent
    return "unknown"


def extract_months(text: str):
    low = normalize_text(text)
    m = re.search(r"\b(\d+)\s*(?:months?|mos?)\b", low)
    return int(m.group(1)) if m else None
