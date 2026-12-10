# Personal Budget Assistant — Conversational AI Assignment 1 (Phase I)

## Project selection
Appendix A, Finance, Project 14: Personal budget assistant. The system collects synthetic/user-entered monthly income and expenses, asks for missing category amounts, maintains context across turns, supports corrections, and calculates remaining savings.

## Features
- Streamlit conversational interface.
- Multi-turn session state for income, expense categories, and pending clarification.
- Deterministic dialogue manager with basic category aliases.
- Input validation, negative amount rejection, and unrecognized-input guidance.
- Budget calculations: total expenses, remaining amount, savings rate, and over-budget flag.
- Automated pytest suite (10 tests).

## Requirements and setup
Python 3.10 or newer is recommended.

```bash
python -m venv .venv
# Windows PowerShell: .venv\\Scripts\\Activate.ps1
# macOS/Linux: source .venv/bin/activate
python -m pip install -r requirements.txt
```

## Run the application
```bash
streamlit run app.py
```

## Run tests
```bash
pytest -q
```

## Example conversation
1. `salary 80000`
2. `rent 15000`
3. `food 8000`
4. `change rent to 18000` (correction replaces the earlier rent amount)
5. `show summary`

The assistant remembers entered values during the active Streamlit session. Use **Start a new budget** to clear the session.

## Architecture
User → Streamlit UI → Dialogue Manager → Context Manager / Validators → Budget Calculator → response. Session state is held in Streamlit session state; there is no external database or LLM API in Phase I.

## Test coverage
The tests cover calculation accuracy, savings rate, multi-turn state, missing information, pending-field completion, corrections, negative amounts, unrecognized input, over-budget behavior, and invalid amount text. Record actual test output in the report after running in the required BITS Prayogshala environment.

## Reproducibility
Record the exact Python and package versions used in your BITS Prayogshala run. Save screenshots of the application, tests, and environment in `docs/screenshots/`.

## Team contributions
Replace the member placeholders in the report with the four actual students. Each member must make meaningful commits for their assigned module and demonstrate their own code in the Stream recording. Do not claim work or evidence that a member did not complete.

## Submission notes
Create the required Git tag after the final verified commit:
```bash
git add .
git commit -m "Complete Phase I Personal Budget Assistant"
git tag assignment-1
```
Push commits and tag to the team's GitHub repository. Add the actual repository and Microsoft Stream links to the report. The team must record the 12–20 minute demonstration and verify faculty access.

## Limitations and Phase II ideas
Phase I uses deterministic rule-based dialogue rather than an LLM. It does not connect to bank accounts, persist budgets after the session, or provide investment recommendations. Phase II could add persistent storage, richer intent handling, multilingual support, explainable spending insights, and a retrieval-backed FAQ. Any such additions should be implemented and tested before being claimed.

## AI assistance disclosure
Generative AI was used to assist with project scaffolding, code drafting, test design, and report preparation. The team must review, understand, execute, modify as needed, and accurately disclose its actual use.
