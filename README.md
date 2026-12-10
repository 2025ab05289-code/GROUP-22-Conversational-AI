# SmartFin — Conversational Personal Finance Assistant

**Assignment selection:** Appendix A, Finance, Project 14 — Personal Budget Assistant.

SmartFin is a local conversational budgeting application. Users can describe income and expenses in everyday language instead of memorising a small set of command templates. The assistant extracts intent, amount and category, asks follow-up questions when information is missing, supports corrections, and updates a SQLite-backed budget dashboard.

## Features
- Streamlit conversational UI and financial dashboard.
- **Flexible local NLU:** text normalization, phrase-based intent detection, category aliases and numeric slot extraction.
- Amount formats include values such as `₹1,250`, `8k`, `2 thousand`, and `1.5 lakh`.
- Multi-turn clarification when an amount or category is missing.
- Conversational correction of the latest expense in a category.
- Persistent SQLite storage for income, transactions, category limits and savings goals.
- Budget summaries with category-wise spending percentages and the largest-spending category; questions such as “Where is most of my salary going?
What takes most of my pay?
Which category am I spending the most on?” map to this analysis.
- Savings rate, category-limit alerts and month-wise spending comparison.
- Savings-goal contribution calculation and a transparent month-end run-rate estimate.
- Automated tests for core flows, persistence, natural-language variations, corrections and edge cases.

## Requirements
- Python 3.10+
- Windows, macOS or Linux

## Windows PowerShell setup
```powershell
py --version
py -m venv .venv
.\.venv\Scripts\Activate.ps1
py -m pip install -r requirements.txt
py -m streamlit run app.py
```
If `py` is unavailable, install Python from https://www.python.org/downloads/ and enable **Add Python to PATH** during installation. You can then use `python -m pip` instead of `py -m pip`.

## Run tests
```powershell
py -m pytest -q
```

## Natural-language examples
These are examples, not the only accepted command templates:
```text
I got paid 80k this month
I went out for dinner yesterday and paid 650
My groceries were around 8k
I paid 2 thousand for electricity
Where is most of my salary going?
What takes most of my pay?
Which category am I spending the most on?
Actually, that dinner expense was 450, not 650
I want to save 1.5 lakh in 18 months
Can you show my spending summary?
```

For clarification, reply with the missing value. For example, if the assistant asks how much you spent on food, reply `4500` and it will use the pending category from the conversation.

## Architecture
```text
Streamlit UI + dashboard
        ↓
Conversation service / dialogue state
        ↓
Text normalization + phrase-based intent detection
        ↓
Amount / category extraction + deterministic validation
        ↓
Budget rules, corrections, goals and insights
        ↓
SQLite persistence → analytics → response
```

### Source layout
- `app.py` — Streamlit interface, dashboard and manual expense form.
- `src/assistant.py` — conversation routing, clarifications, corrections and response generation.
- `src/nlp.py` — local hybrid NLU: normalization, intent phrase scoring, category aliases, amount magnitudes and month extraction.
- `src/storage.py` — SQLite repository layer.
- `src/insights.py` — category aggregation, goal arithmetic and forecasting.
- `src/dialogue_manager.py` — original Phase I dialogue manager retained for backward compatibility/tests.
- `src/budget_calculator.py`, `src/validators.py`, `src/context_manager.py` — original calculation and validation modules.
- `tests/` — automated tests.

## Data and privacy
The app creates `data/smartfin.db` locally. It uses a single demo identity (`demo`) and synthetic/user-entered data. Do not use real bank credentials or sensitive personal information. Before multi-user deployment, implement authentication, per-user authorization, secure hosting, backups, retention/deletion controls and privacy review. Do not expose the demo database publicly.

## Important limitations
- NLU is deterministic and local, not an LLM or trained neural model. It supports varied phrasings, synonyms and common numeric formats, but the intent/category vocabulary is finite; unfamiliar language may still need clarification.
- Amount extraction does not currently interpret arbitrary number words such as “five hundred”.
- A correction updates the latest transaction matching the named category; selecting older transactions by date or merchant is not implemented.
- Follow-up state is held in the Streamlit session; financial records persist in SQLite.
- The month-end estimate is a simple run-rate, not a trained forecasting model.
- Savings goal calculations assume no interest, inflation or investment returns and are not investment advice.
- The demo uses a single local profile; it is not production-ready for multiple users.

## Assignment evidence checklist
Run the app and tests in BITS Prayogshala, capture genuine screenshots, record actual outputs and update the report. Each of the four members should own and explain a real module, contribute commits and demonstrate their code. Do not claim unverified results or contributions.

## AI assistance disclosure
Update the submission report to describe the actual AI assistance used. The team must review, understand, execute and take responsibility for all submitted code and results.
