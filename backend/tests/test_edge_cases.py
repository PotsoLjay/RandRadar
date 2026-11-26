from decimal import Decimal
from app.parsers.bank1 import Bank1Parser
from app.parsers.bank2 import Bank2Parser
from app.parsers.utils import to_decimal


def test_to_decimal_handles_both_formats():
    assert to_decimal("1,234.56") == Decimal("1234.56")
    assert to_decimal("1 234,56") == Decimal("1234.56")
    assert to_decimal("1234,56") == Decimal("1234.56")
    assert to_decimal("-245.90") == Decimal("-245.90")


def test_missing_balance_becomes_none():
    content = "Date,Description,Amount,Balance\n2026-10-01,TEST SHOP,-10.00,\n"
    txs = Bank1Parser().parse(content)
    assert len(txs) == 1
    assert txs[0].balance is None


def test_header_only_file_returns_no_transactions():
    content = "Date,Description,Amount,Balance\n"
    assert Bank1Parser().parse(content) == []


def test_whitespace_only_file_is_not_detected():
    assert not Bank1Parser().detect("   \n  ")
    assert not Bank2Parser().detect("   \n  ")


def test_duplicate_rows_are_kept():
    # Two identical purchases on the same day are legitimate, so we keep both.
    content = (
        "Date,Description,Amount,Balance\n"
        "2026-10-01,UBER TRIP,-50.00,950.00\n"
        "2026-10-01,UBER TRIP,-50.00,950.00\n"
    )
    txs = Bank1Parser().parse(content)
    assert len(txs) == 2


def test_bank2_credit_row_with_empty_debit():
    content = (
        "Transaction Date;Details;Debit;Credit;Running Balance\n"
        "03/10/2026;PAYMENT RECEIVED;;1 000,00;2 000,00\n"
    )
    txs = Bank2Parser().parse(content)
    assert txs[0].direction == "credit"
    assert txs[0].amount == Decimal("1000.00")