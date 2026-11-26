from abc import ABC, abstractmethod
from app.models.transaction import Transaction


class StatementParser(ABC):
    name: str = "base"

    @abstractmethod
    def detect(self, content: str) -> bool:
        """Return True if this file looks like this bank's format."""

    @abstractmethod
    def parse(self, content: str) -> list[Transaction]:
        """Turn the file content into a list of Transactions."""