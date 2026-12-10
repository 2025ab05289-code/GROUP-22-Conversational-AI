"""SmartFin: conversational personal finance assistant."""
from datetime import date
import streamlit as st
from src.storage import init_db, get_income, list_transactions, list_budgets, list_goals, add_transaction
from src.assistant import respond
from src.insights import category_totals, forecast_month_end

st.set_page_config(page_title="SmartFin | Personal Finance Assistant", page_icon="💠", layout="wide")
init_db()
USER_ID = "demo"  # Replace with authenticated identity before any multi-user deployment.

if "conversation" not in st.session_state:
    st.session_state.conversation = [{"role":"assistant","content":"Welcome to **SmartFin**. Describe your finances in everyday language. I can track income and expenses, ask follow-up questions, correct entries, manage category limits and analyse spending. For example: `I went out for dinner yesterday and paid 650` or `My groceries are around 8k`."}]
if "dialogue" not in st.session_state: st.session_state.dialogue = {}

st.title("💠 SmartFin")
st.caption("Intelligent personal finance assistant · Local demo data · Not financial advice")

with st.sidebar:
    st.header("Quick actions")
    if st.button("Show monthly summary", use_container_width=True):
        st.session_state.conversation.append({"role":"user","content":"show summary"})
        st.session_state.conversation.append({"role":"assistant","content":respond("show summary",st.session_state.dialogue,USER_ID)})
        st.rerun()
    if st.button("Clear conversation", use_container_width=True):
        st.session_state.conversation=[]; st.session_state.dialogue={}; st.rerun()
    st.divider()
    st.subheader("Add expense manually")
    with st.form("manual_expense"):
        cat=st.selectbox("Category",["food","rent","transport","utilities","shopping","health","education","entertainment","other"])
        val=st.number_input("Amount (₹)",min_value=0.0,step=100.0)
        note=st.text_input("Description (optional)")
        submitted=st.form_submit_button("Save expense")
        if submitted and val>0:
            add_transaction(cat,val,note,user_id=USER_ID)
            st.success("Expense saved.")
            st.rerun()
    st.divider()
    st.caption("Data is stored locally in data/smartfin.db. The demo uses a single local user profile.")

income=get_income(USER_ID)
month=date.today().strftime("%Y-%m")
transactions=list_transactions(USER_ID,month)
spent=sum(t["amount"] for t in transactions)
balance=income-spent
rate=(balance/income*100) if income else 0
m1,m2,m3,m4=st.columns(4)
m1.metric("Monthly income",f"₹{income:,.0f}")
m2.metric("Spent this month",f"₹{spent:,.0f}")
m3.metric("Remaining",f"₹{balance:,.0f}",delta=f"{rate:.1f}% savings rate")
m4.metric("Transactions",len(transactions))

left,right=st.columns([1.25,1])
with left:
    st.subheader("💬 Finance assistant")
    chat_box=st.container(height=430)
    with chat_box:
        for item in st.session_state.conversation:
            with st.chat_message(item["role"]): st.markdown(item["content"])
    prompt=st.chat_input("Describe an income, expense or budget question in your own words...")
    if prompt:
        st.session_state.conversation.append({"role":"user","content":prompt})
        answer=respond(prompt,st.session_state.dialogue,USER_ID)
        st.session_state.conversation.append({"role":"assistant","content":answer})
        st.rerun()
with right:
    st.subheader("📊 Spending breakdown")
    by_category=category_totals(transactions)
    if by_category:
        st.bar_chart(by_category)
    else: st.info("Add expenses through chat or the sidebar to see category analytics.")
    st.subheader("🎯 Savings goals")
    goals=list_goals(USER_ID)
    if goals:
        for g in goals:
            st.write(f"**{g['name']}** · ₹{g['current']:,.0f} / ₹{g['target']:,.0f} · due {g['deadline']}")
            st.progress(min(g['current']/g['target'],1.0))
    else: st.caption("Ask: 'I want to save 500000 in 12 months'.")
    st.subheader("📈 Month-end estimate")
    if transactions: st.metric("Estimated expenses",f"₹{forecast_month_end(list_transactions(USER_ID)):,.0f}")
    else: st.caption("A forecast appears after you record expenses.")

st.divider()
col_a,col_b=st.columns(2)
with col_a:
    st.subheader("Recent transactions")
    if transactions:
        st.dataframe([{ "Date":t["txn_date"],"Category":t["category"].title(),"Amount":f"₹{t['amount']:,.2f}","Note":t["note"]} for t in transactions],use_container_width=True,hide_index=True)
    else: st.info("No transactions recorded this month.")
with col_b:
    st.subheader("Category limits")
    limits=list_budgets(USER_ID)
    if limits:
        for item in limits:
            current=by_category.get(item["category"],0)
            st.write(f"**{item['category'].title()}** · ₹{current:,.0f} / ₹{item['monthly_limit']:,.0f}")
            st.progress(min(current/item["monthly_limit"],1.0) if item["monthly_limit"] else 0)
    else: st.caption("Set one in chat: 'set food budget limit 10000'.")
