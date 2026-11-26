import csv
import io
import datetime as dt
from app.models.transaction import Transaction
from app.parsers.base import StatementParser
from app.parsers.utils import to_decimal


class Bank2Parser(StatementParser):
    name = "bank2"

    def detect(self, content: str) -> bool:
        if not content.strip():
            return False
        first_line = content.splitlines()[0].lower()
        return ";" in first_line and "transaction date" in first_line and "running balance" in first_line

    def parse(self, content: str) -> list[Transaction]:
        reader = csv.DictReader(io.StringIO(content), delimiter=";")
        transactions = []
        for row in reader:
            row = {k.strip().lower(): (v or "").strip() for k, v in row.items()}
            debit, credit = row["debit"], row["credit"]
            is_debit = bool(debit)
            transactions.append(Transaction(
                date=dt.datetime.strptime(row["transaction date"], "%d/%m/%Y").date(),
                description=row["details"],
                amount=to_decimal(debit if is_debit else credit),
                balance=to_decimal(row["running balance"]) if row["running balance"] else None,
                direction="debit" if is_debit else "credit",
                raw_text=";".join(row.values()),
            ))
        return transactions