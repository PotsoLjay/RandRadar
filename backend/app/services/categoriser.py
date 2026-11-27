import re

RULES: list[tuple[str, list[str]]] = [
    ("Bank Fees", ["FEE", "ACCOUNT FEE", "SERVICE FEE"]),
    ("Groceries", ["WOOLWORTHS", "CHECKERS", "PICK N PAY", "SPAR", "SHOPRITE"]),
    ("Transport & Fuel", ["UBER", "BOLT", "ENGEN", "SHELL", "BP", "SASOL", "TOTAL"]),
    ("Subscriptions", ["NETFLIX", "SHOWMAX", "SPOTIFY", "DSTV", "YOUTUBE"]),
    ("Airtime & Data", ["VODACOM", "MTN", "TELKOM", "CELL C", "AIRTIME"]),
    ("Shopping", ["TAKEALOT", "AMAZON", "SHEIN", "MR PRICE"]),
]


def categorise(description: str, direction: str) -> str:
    if direction == "credit":
        return "Income"
    text = description.upper()
    for category, keywords in RULES:
        for keyword in keywords:
            if re.search(rf"\b{re.escape(keyword)}\b", text):
                return category
    return "Uncategorised"