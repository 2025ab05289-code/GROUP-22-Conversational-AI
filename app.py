"""Streamlit chat interface for the Personal Budget Assistant."""
import streamlit as st
from src.context_manager import new_budget_state
from src.dialogue_manager import handle_message

st.set_page_config(page_title="Personal Budget Assistant", page_icon="💰", layout="centered")
st.title("💰 Personal Budget Assistant")
st.caption("A task-oriented conversational assistant for tracking a monthly budget. Uses synthetic/user-entered amounts; it is not financial advice.")

if "budget_state" not in st.session_state:
    st.session_state.budget_state = new_budget_state()
if "chat" not in st.session_state:
    st.session_state.chat = [{"role": "assistant", "content": "Hello! Let's build your monthly budget. What is your monthly income? You can say 'salary 80000'."}]

with st.sidebar:
    st.subheader("Current budget")
    state = st.session_state.budget_state
    st.metric("Monthly income", f"₹{state['income']:,.0f}" if state["income"] is not None else "Not entered")
    st.write("**Recorded expenses**")
    if state["expenses"]:
        for category, amount in sorted(state["expenses"].items()):
            st.write(f"{category.title()}: ₹{amount:,.0f}")
    else:
        st.caption("No expenses recorded yet.")
    if st.button("Start a new budget"):
        st.session_state.budget_state = new_budget_state()
        st.session_state.chat = [{"role": "assistant", "content": "Budget cleared. What is your monthly income?"}]
        st.rerun()

for item in st.session_state.chat:
    with st.chat_message(item["role"]):
        st.markdown(item["content"])

prompt = st.chat_input("For example: rent 15000")
if prompt:
    st.session_state.chat.append({"role": "user", "content": prompt})
    response = handle_message(st.session_state.budget_state, prompt)
    st.session_state.chat.append({"role": "assistant", "content": response})
    st.rerun()
