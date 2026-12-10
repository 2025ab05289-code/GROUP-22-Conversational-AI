# Current limitations

- Natural-language understanding is local and deterministic (phrase scoring, aliases and regular-expression slot extraction), not an LLM or trained neural intent model.
- The supported intent and category vocabularies are finite; unfamiliar phrasing can still require clarification.
- Amount extraction supports numeric values, commas, decimals, `k`, thousand and lakh/lac suffixes; it does not interpret arbitrary number words such as “five hundred”.
- A correction updates the latest transaction matching the named category. It does not yet support selecting an older transaction by date or merchant.
- Conversation follow-up state is held in Streamlit session state; the financial records persist in local SQLite.
- Forecasting is a simple month-to-date run-rate estimate, not a trained predictive model.
- The demo uses a single local profile and is not production-ready for multi-user use.
- No bank connection, payment initiation or regulated financial advice is provided.
