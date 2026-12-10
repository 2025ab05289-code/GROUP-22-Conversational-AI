# Microsoft Stream demonstration plan (12–20 minutes)

**Target duration: 16 minutes.** Replace names and timestamps after recording.

- 00:00–01:30 — Team introduction, problem, target users and project scope.
- 01:30–04:30 — Member 1: Streamlit UI (`app.py`), start the app, explain chat and sidebar, demonstrate a message.
- 04:30–07:30 — Member 2: Dialogue manager (`src/dialogue_manager.py`), demonstrate intent/rule handling, clarification and correction.
- 07:30–10:30 — Member 3: Context manager and validators, explain session state, pending fields and negative input handling.
- 10:30–13:30 — Member 4: Budget calculator and pytest suite, run tests and explain expected/actual results.
- 13:30–15:15 — Run the five core conversation scenarios end-to-end; show the summary and a correction.
- 15:15–16:00 — Limitations, Phase II plan and close.

Each member must show their own actual code and Git commit/PR, execute their module or test, explain one design decision and describe a genuine challenge and its resolution. Upload to Microsoft Stream and verify faculty permissions.

## Suggested live conversation
1. `salary 80000`
2. `rent` (assistant asks for missing amount)
3. `15000` (assistant fills pending rent field)
4. `food 8000`
5. `change rent to 18000` (assistant replaces the old value)
6. `show summary`
7. `salary -5000` (assistant rejects negative input)
