# Current limitations and Phase II opportunities

## Phase I limitations
- Dialogue understanding is rule-based and supports a deliberately small set of phrases and categories.
- State is held in Streamlit session state and is not durable across sessions or devices.
- There is no bank integration, external transaction import, or real payment action.
- Amounts are user-entered; the system does not verify financial records.
- The tool provides arithmetic summaries only and does not provide regulated financial, tax, credit, or investment advice.
- No multilingual support or LLM/RAG integration is included in this Phase I baseline.

## Possible Phase II extensions
- Add persistent, user-consented storage and exportable monthly summaries.
- Add a more robust intent/slot parser and multilingual support.
- Add retrieval over a curated budgeting FAQ with source citations.
- Add explainable spending trends and configurable budget thresholds.
- Add privacy, retention, deletion, and access-control tests before storing sensitive information.
