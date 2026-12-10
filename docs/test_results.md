# Initial automated test results

Command: `python -m pytest -q`

Observed result in the preparation environment: **10 passed**. This verifies the included Python logic and tests in that environment. It is not a substitute for the required BITS Prayogshala execution evidence; rerun there and capture screenshots/logs.

| Test | Expected result | Actual result |
|---|---|---|
| Budget arithmetic | 80,000 income less 15,000 rent and 8,000 food = 57,000 | Passed |
| Savings rate | 20,000 expenses on 100,000 income = 80% | Passed |
| Multi-turn income and expense | Context retains income when rent is entered next | Passed |
| Missing amount | Category without amount triggers clarification | Passed |
| Pending field | Bare amount fills previously requested category | Passed |
| Correction | New rent amount replaces old amount | Passed |
| Negative input | Negative salary is rejected; state unchanged | Passed |
| Unrecognized input | Assistant returns usage guidance | Passed |
| Over-budget | Expenses above income set over-budget flag | Passed |
| Invalid amount text | Non-numeric amount raises validation error | Passed |
