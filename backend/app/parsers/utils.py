from decimal import Decimal


def to_decimal(text: str) -> Decimal:
    cleaned = text.strip().replace(" ", "").replace("\u00a0", "")
    if "," in cleaned and "." in cleaned:
        cleaned = cleaned.replace(",", "")      # 1,234.56
    elif "," in cleaned:
        cleaned = cleaned.replace(",", ".")     # 1234,56
    return Decimal(cleaned)