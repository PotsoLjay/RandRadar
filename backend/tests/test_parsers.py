from decimal import Decimal
from pathlib import Path
from app.parsers.bank1 import Bank1Parser
from app.parsers.bank2 import Bank2Parser

FIXTURES = Path(__file__).parent / "fixtures"
BANK1 = (FIXTURES / "bank1_sample.csv").read_text()
BANK2 = (FIXTURES / "bank2_sample.csv").read_text()


def test_bank1_detects_only_its_own_format():
    assert Bank1Parser().detect(BANK1)
    assert not Bank1Parser().detect(BANK2)


def test_bank2_detects_only_its_own_format():
    assert Bank2Parser().detect(BANK2)
    assert not Bank2Parser().detect(BANK1)


def test_bank1_parses_rows():
    txs = Bank1Parser().parse(BANK1)
    assert len(txs) == 6
    assert txs[0].direction == "debit"
    assert txs[0].amount == Decimal("245.90")
    assert txs[1].direction == "credit"
    assert txs[1].amount == Decimal("12000.00")


def test_bank2_parses_rows():
    txs = Bank2Parser().parse(BANK2)
    assert len(txs) == 5
    assert txs[0].direction == "debit"
    assert txs[0].amount == Decimal("312.45")
    assert txs[1].direction == "credit"
    assert txs[1].amount == Decimal("4500.00")
    assert txs[3].amount == Decimal("1249.00")
    assert txs[3].balance == Decimal("10838.55")