import pytest
from src.budget_calculator import calculate_budget
from src.context_manager import new_budget_state
from src.dialogue_manager import handle_message
from src.validators import parse_amount


def test_calculates_remaining_savings():
    assert calculate_budget(80000, {"rent": 15000, "food": 8000})["remaining_savings"] == 57000


def test_calculates_savings_rate():
    assert calculate_budget(100000, {"rent": 20000})["savings_rate_percent"] == 80


def test_income_then_expense_multi_turn():
    state = new_budget_state()
    handle_message(state, "salary 80000")
    response = handle_message(state, "rent 15000")
    assert state["income"] == 80000
    assert "remaining amount" in response


def test_missing_expense_amount_prompts_clarification():
    state = new_budget_state()
    response = handle_message(state, "food")
    assert "How much" in response
    assert state["pending_field"] == "expense:food"


def test_followup_amount_fills_pending_field():
    state = new_budget_state()
    handle_message(state, "food")
    handle_message(state, "4500")
    assert state["expenses"]["food"] == 4500


def test_user_correction_replaces_existing_expense():
    state = new_budget_state()
    handle_message(state, "salary 90000")
    handle_message(state, "rent 15000")
    handle_message(state, "change rent to 18000")
    assert state["expenses"]["rent"] == 18000


def test_negative_amount_is_rejected():
    state = new_budget_state()
    response = handle_message(state, "salary -5000")
    assert "cannot be negative" in response
    assert state["income"] is None


def test_unrecognized_input_returns_help():
    state = new_budget_state()
    response = handle_message(state, "hello there")
    assert "I can help track" in response


def test_over_budget_flag():
    result = calculate_budget(20000, {"rent": 25000})
    assert result["over_budget"] is True
    assert result["remaining_savings"] == -5000


def test_invalid_text_amount_rejected():
    with pytest.raises(ValueError):
        parse_amount("many rupees")
