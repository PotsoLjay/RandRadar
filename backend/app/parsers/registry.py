from app.parsers.base import StatementParser
from app.parsers.bank1 import Bank1Parser
from app.parsers.bank2 import Bank2Parser

PARSERS: list[StatementParser] = [Bank1Parser(), Bank2Parser()]


def get_parser(content: str) -> StatementParser:
    for parser in PARSERS:
        if parser.detect(content):
            return parser
    raise ValueError("Unsupported statement format")