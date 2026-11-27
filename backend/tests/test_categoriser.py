from pathlib import Path
from fastapi.testclient import TestClient
from app.main import app
from app.services.categoriser import categorise

client = TestClient(app)
FIXTURES = Path(__file__).parent / "fixtures"


def test_groceries():
    assert categorise("WOOLWORTHS SANDTON", "debit") == "Groceries"


def test_bank_fees():
    assert categorise("MONTHLY ACCOUNT FEE", "debit") == "Bank Fees"


def test_fee_only_matches_whole_word():
    assert categorise("COFFEE SHOP", "debit") == "Uncategorised"


def test_credits_are_income():
    assert categorise("SALARY ACME PTY LTD", "credit") == "Income"


def test_unknown_merchant():
    assert categorise("RANDOM STORE XYZ", "debit") == "Uncategorised"


def test_fixtures_are_fully_categorised_through_api():
    for name in ["bank1_sample.csv", "bank2_sample.csv"]:
        content = (FIXTURES / name).read_bytes()
        res = client.post("/upload", files={"file": (name, content, "text/csv")})
        categories = {tx["category"] for tx in res.json()["transactions"]}
        assert "Uncategorised" not in categories
        assert None not in categories