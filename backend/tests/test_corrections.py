import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.services import corrections
from app.services.hybrid import categorise_transaction
from app.services.ml_categoriser import retrain

client = TestClient(app)


@pytest.fixture(autouse=True)
def isolated_corrections(tmp_path, monkeypatch):
    monkeypatch.setattr(corrections, "CORRECTIONS_PATH", tmp_path / "corrections.json")
    retrain()
    yield
    retrain()


def test_correction_changes_future_results():
    assert categorise_transaction("XJQ ZZZ 99", "debit") == "Uncategorised"
    res = client.post("/correct", json={"description": "XJQ ZZZ 99", "category": "Groceries"})
    assert res.status_code == 200
    assert categorise_transaction("XJQ ZZZ 99", "debit") == "Groceries"


def test_correction_beats_the_rules():
    assert categorise_transaction("UBER EATS", "debit") == "Transport & Fuel"
    client.post("/correct", json={"description": "uber eats", "category": "Dining"})
    assert categorise_transaction("UBER EATS", "debit") == "Dining"


def test_invalid_category_is_rejected():
    res = client.post("/correct", json={"description": "FOO", "category": "Nonsense"})
    assert res.status_code == 422


def test_corrections_are_saved_to_disk():
    client.post("/correct", json={"description": "FOO BAR", "category": "Shopping"})
    assert corrections.lookup("  foo   bar ") == "Shopping"


def test_categories_endpoint():
    assert "Dining" in client.get("/categories").json()