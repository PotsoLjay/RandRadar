import pytest
from app.services.hybrid import categorise_transaction


@pytest.mark.parametrize("description, expected", [
    ("KFC MENLYN", "Dining"),
    ("ESKOM PREPAID 3321", "Utilities"),
    ("NU METRO CINEMAS SANDTON", "Entertainment"),
    ("UNISA REGISTRATION", "Education"),
    ("CLICKS PHARMACY ROSEBANK", "Health & Pharmacy"),
])
def test_model_handles_merchants_the_rules_miss(description, expected):
    assert categorise_transaction(description, "debit") == expected


def test_gibberish_stays_uncategorised():
    assert categorise_transaction("XJQ ZZZ 99", "debit") == "Uncategorised"


def test_rules_still_take_priority():
    assert categorise_transaction("WOOLWORTHS SANDTON", "debit") == "Groceries"
    assert categorise_transaction("SALARY ACME PTY LTD", "credit") == "Income"