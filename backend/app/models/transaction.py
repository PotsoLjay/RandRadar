import datetime as dt
from decimal import Decimal
from typing import Literal, Optional
from pydantic import BaseModel


class Transaction(BaseModel):
    date: dt.date
    description: str
    amount: Decimal              # always positive
    balance: Optional[Decimal] = None
    direction: Literal["debit", "credit"]
    raw_text: str
    category: Optional[str] = None