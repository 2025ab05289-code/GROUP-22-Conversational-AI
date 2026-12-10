"""SmartFin conversational service: intent routing, clarifications and persisted actions."""
from datetime import date, timedelta
from .nlp import detect_intent, extract_amount, extract_category, extract_months
from .validators import parse_amount
from .storage import get_income, set_income, add_transaction, update_transaction, list_transactions, set_budget, list_budgets, add_goal, list_goals
from .insights import forecast_month_end, goal_monthly_contribution, category_totals


def _money(value): return f"₹{value:,.2f}"


def _summary(user_id):
    income = get_income(user_id)
    tx = list_transactions(user_id, date.today().strftime("%Y-%m"))
    total = sum(x["amount"] for x in tx)
    balance = income-total
    rate = (balance/income*100) if income else 0
    result = (f"**This month's snapshot**\n\n- Monthly income: **{_money(income)}**\n- Recorded expenses: **{_money(total)}**\n- Remaining balance: **{_money(balance)}**\n- Savings rate: **{rate:.1f}%**\n\n" + ("⚠️ Expenses exceed income." if balance < 0 else "You are within your recorded income."))
    by_category = category_totals(tx)
    if by_category:
        ranked = sorted(by_category.items(), key=lambda item: item[1], reverse=True)
        result += "\n\n**Where your money is going (this month):**\n"
        result += "\n".join(f"- {category.title()}: **{_money(value)}** ({value / total * 100:.1f}% of expenses)" for category, value in ranked)
        top_category, top_amount = ranked[0]
        result += f"\n\nYour biggest spending category is **{top_category.title()}** at **{_money(top_amount)}**."
    else:
        result += "\n\nI don't have any expenses recorded for this month yet. Add a few expenses and I'll identify your biggest spending category."
    return result


def respond(message, session, user_id="demo"):
    text = (message or "").strip()
    if not text: return "Please enter a message."
    low = text.lower()
    intent = detect_intent(text)
    amount = extract_amount(text)
    category = extract_category(text)

    if session.get("pending"):
        pending = session.pop("pending")
        if amount is None: session["pending"] = pending; return "Please provide a numeric amount, for example ₹4,500."
        try: amount = parse_amount(amount)
        except ValueError as e: session["pending"] = pending; return str(e)
        if pending == "income": set_income(amount,user_id); return f"Monthly income saved as {_money(amount)}. You can now add expenses, set category limits or create a savings goal."
        if pending.startswith("expense:"):
            cat=pending.split(":",1)[1]; add_transaction(cat,amount,user_id=user_id); return f"Recorded {_money(amount)} under **{cat}**.\n\n"+_summary(user_id)
        if pending.startswith("limit:"):
            cat=pending.split(":",1)[1]; set_budget(cat,amount,user_id); return f"Monthly **{cat}** limit set to {_money(amount)}."
        if pending.startswith("correction:"):
            cat=pending.split(":",1)[1]
            match=next((x for x in list_transactions(user_id) if x["category"] == cat), None)
            if not match: return f"I couldn't find a recorded {cat} expense to correct."
            update_transaction(match["id"], cat, amount, "Corrected through conversation", user_id)
            return f"Updated your latest **{cat}** expense to **{_money(amount)}**.\n\n" + _summary(user_id)

    if intent == "correction":
        if amount is None:
            if category:
                session["pending"] = f"correction:{category}"
                return f"What is the correct amount for your latest **{category}** expense?"
            return "Which expense should I correct, and what is its correct amount? For example: `Actually, dinner was 450, not 650`."
        try:
            amount = parse_amount(amount)
        except ValueError as e:
            return str(e)
        if not category:
            recent = list_transactions(user_id)
            category = recent[0]["category"] if recent else None
        if not category:
            return "Which expense should I correct? Mention its category, such as food, rent or transport."
        recent_match = next((x for x in list_transactions(user_id) if x["category"] == category), None)
        if not recent_match:
            return f"I couldn't find a recorded {category} expense to correct. Add it first, then I can revise it."
        update_transaction(recent_match["id"], category, amount, text, user_id)
        return f"Updated your latest **{category}** expense to **{_money(amount)}**.\n\n" + _summary(user_id)

    if intent == "income":
        if amount is None: session["pending"]="income"; return "What is your monthly take-home income in rupees?"
        try: amount=parse_amount(amount)
        except ValueError as e: return str(e)
        set_income(amount,user_id); return f"Monthly income updated to **{_money(amount)}**. Existing transactions are preserved."

    if intent == "expense" or (intent not in {"limit", "goal", "income", "summary", "forecast", "comparison", "correction"} and amount is not None and category is not None):
        if amount is None:
            if category: session["pending"]=f"expense:{category}"; return f"How much did you spend on **{category}**?"
            return "I found an expense but couldn't identify its amount or category. Try: `I spent 450 on dinner`."
        if not category:
            session["pending"]="expense:other"; return "What category should I use for this expense? For example: food, rent, transport or shopping."
        try: amount=parse_amount(amount)
        except ValueError as e: return str(e)
        add_transaction(category,amount,note=text,user_id=user_id)
        limits={x["category"]:x["monthly_limit"] for x in list_budgets(user_id)}
        spent=category_totals(list_transactions(user_id,date.today().strftime("%Y-%m"))).get(category,0)
        alert=f"\n\n⚠️ This exceeds your **{category}** monthly limit of {_money(limits[category])}." if category in limits and spent>limits[category] else ""
        return f"Recorded **{_money(amount)}** under **{category}**. Category spending this month: {_money(spent)}.{alert}\n\n"+_summary(user_id)

    if intent == "summary": return _summary(user_id)

    if intent == "limit":
        if not category: return "Which category should have a limit? Example: `set food budget limit 10000`."
        if amount is None: session["pending"]=f"limit:{category}"; return f"What monthly limit should I set for {category}?"
        try: amount=parse_amount(amount)
        except ValueError as e: return str(e)
        set_budget(category,amount,user_id); return f"Monthly **{category}** limit set to **{_money(amount)}**. I'll flag recorded spending above it."

    if intent == "goal":
        if amount is None: return "Tell me the target amount, for example: `I want to save 500000 in 12 months`."
        # Interpret an explicit number of months, otherwise ask for a deadline.
        months = extract_months(low)
        if not months: return "How many months do you have? For example: `I want to save 500000 in 12 months`."
        months=max(months,1); monthly=amount/months
        today=date.today(); month_index=today.month-1+months; year=today.year+month_index//12; month=month_index%12+1
        deadline=date(year,month,min(today.day,28)).isoformat()
        add_goal("Savings goal",amount,0,deadline,user_id)
        return f"I created your savings goal of **{_money(amount)}** for {deadline}. You need to set aside approximately **{_money(monthly)} per month** (assuming no interest or investment returns)."

    if intent == "forecast":
        estimate=forecast_month_end(list_transactions(user_id))
        return f"Based on spending recorded so far this month, your simple run-rate estimate for month-end expenses is **{_money(estimate)}**. This assumes spending continues at the average daily pace; it is not a predictive ML model."

    if intent == "comparison":
        tx=list_transactions(user_id)
        totals={}
        for row in tx:
            month=row["txn_date"][:7]; totals[month]=totals.get(month,0)+row["amount"]
        if not totals: return "I don't have enough transaction history to compare months yet. Add a few expenses first."
        return "Recorded monthly spending: " + "; ".join(f"**{m}: {_money(v)}**" for m,v in sorted(totals.items())) + ". More history will make comparisons more useful."

    if any(k in low for k in ("help","what can you do")):
        return "I can understand varied descriptions of income and expenses, clarify missing details, correct recorded amounts, show a budget summary, set category limits, estimate month-end spending and calculate savings-goal contributions. Try: `I spent 450 on dinner`."
    return "I didn't fully understand that. Try describing it naturally, e.g. **'I got paid 80k this month'**, **'I went out for dinner and paid 650'**, **'my groceries were around 8k'**, **'where is most of my salary going?'**, or **'actually dinner was 450, not 650'**."
