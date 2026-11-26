import csv
import io
import datetime as dt
from app.models.transaction import Transaction
from app.parsers.base import StatementParser
from app.parsers.utils import to_decimal


class Bank1Parser(StatementParser):
    name = "bank1"
    HEADER = ["date", "description", "amount", "balance"]

    def detect(self, content: str) -> bool:
        if not content.strip():
            return False
        first_line = content.splitlines()[0].lower()
        return all(col in first_line for col in self.HEADER)

    def parse(self, content: str) -> list[Transaction]:
        reader = csv.DictReader(io.StringIO(content))
        transactions = []
        for row in reader:
            row = {k.strip().lower(): (v or "").strip() for k, v in row.items()}
            amount = to_decimal(row["amount"])
            transactions.append(Transaction(
                date=dt.datetime.strptime(row["date"], "%Y-%m-%d").date(),
                description=row["description"],
                amount=abs(amount),
                balance=to_decimal(row["balance"]) if row["balance"] else None,
                direction="debit" if amount < 0 else "credit",
                raw_text=",".join(row.values()),
            ))
        return transactions