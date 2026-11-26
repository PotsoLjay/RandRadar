import pytest
from pathlib import Path
from app.parsers.registry import get_parser

FIXTURES = Path(__file__).parent / "fixtures"


def test_picks_bank1():
    content = (FIXTURES / "bank1_sample.csv").read_text()
    assert get_parser(content).name == "bank1"


def test_picks_bank2():
    content = (FIXTURES / "bank2_sample.csv").read_text()
    assert get_parser(content).name == "bank2"


def test_rejects_unknown_and_empty():
    with pytest.raises(ValueError):
        get_parser("")
    with pytest.raises(ValueError):
        get_parser("foo,bar\n1,2")