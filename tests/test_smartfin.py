from datetime import date
import src.storage as storage
from src.storage import init_db
from src.assistant import respond
from src.nlp import detect_intent, extract_amount, extract_category
from src.insights import goal_monthly_contribution


def setup_function():
    import tempfile
    storage.DB_PATH = __import__('pathlib').Path(tempfile.mkdtemp()) / 'test.db'
    init_db()


def test_natural_language_expense_extraction():
    assert detect_intent('I spent 450 on dinner') == 'expense'
    assert extract_amount('I spent ₹1,250 on dinner') == 1250
    assert extract_category('I spent 450 on dinner') == 'food'


def test_income_and_transaction_persist():
    session={}
    assert 'income updated' in respond('My salary is 80000',session).lower()
    assert 'Recorded' in respond('I spent 450 on dinner',session)
    assert storage.get_income() == 80000
    assert len(storage.list_transactions()) == 1


def test_missing_expense_amount_uses_context():
    session={}
    assert 'How much' in respond('I spent on food',session)
    assert 'Recorded' in respond('550',session)
    assert storage.list_transactions()[0]['amount'] == 550


def test_category_limit_warning():
    session={}
    respond('set food budget limit 1000',session)
    response=respond('I spent 1200 on dinner',session)
    assert 'exceeds' in response.lower()


def test_savings_goal_is_saved():
    response=respond('I want to save 60000 in 12 months',{})
    assert '5,000' in response
    assert len(storage.list_goals()) == 1


def test_invalid_negative_expense_is_not_saved():
    response=respond('I spent -500 on dinner',{})
    assert 'negative' in response.lower()
    assert storage.list_transactions() == []


def test_goal_monthly_contribution_math():
    monthly, months = goal_monthly_contribution(12000, 2000, '2027-06-10', today=date(2027,1,10))
    assert months == 5
    assert monthly == 2000


def test_varied_natural_language_and_magnitude_amounts():
    from src.nlp import extract_months
    assert detect_intent('I went out for dinner yesterday and paid 650') == 'expense'
    assert extract_amount('My groceries were around 8k') == 8000
    assert extract_amount('I need to save 1.5 lakh') == 150000
    assert extract_category('I paid for an Uber ride') == 'transport'
    assert extract_months('I want to save 2 lakh in 18 months') == 18


def test_correction_updates_latest_matching_expense():
    session = {}
    respond('I paid 650 for dinner', session)
    answer = respond('Actually, that dinner expense was 450, not 650', session)
    assert 'updated' in answer.lower()
    tx = storage.list_transactions()
    assert len(tx) == 1
    assert tx[0]['amount'] == 450


def test_contextual_correction_followup():
    session = {}
    respond('I spent 900 on groceries', session)
    assert 'correct amount' in respond('Actually, my grocery expense is wrong', session).lower()
    respond('700', session)
    assert storage.list_transactions()[0]['amount'] == 700


def test_spending_question_maps_to_summary():
    assert detect_intent('Where is most of my salary going?') == 'summary'


def test_spending_analysis_understands_paraphrases():
    for question in (
        'Where is most of my salary going?',
        'Where is my salary mostly going?',
        'What takes most of my pay?',
        'Which category am I spending the most on?',
        'Where does most of my money go?'
    ):
        assert detect_intent(question) == 'summary', question


def test_summary_shows_largest_spending_category():
    session = {}
    respond('My salary is 80000', session)
    respond('I spent 12000 on rent', session)
    respond('I paid 5000 for groceries', session)
    answer = respond('Where is most of my salary going?', session)
    assert 'Where your money is going' in answer
    assert 'Rent' in answer
    assert 'biggest spending category is **Rent**' in answer
