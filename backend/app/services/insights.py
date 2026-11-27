from collections import defaultdict
from decimal import Decimal
from statistics import median

from app.models.transaction import Transaction
from app.services.corrections import normalise

TWO_PLACES = Decimal("0.01")


def money(value: Decimal) -> str:
    return str(value.quantize(TWO_PLACES))


def month_key(tx: Transaction) -> str:
    return tx.date.strftime("%Y-%m")


def next_month(key: str) -> str:
    year, month = int(key[:4]), int(key[5:])
    year, month = (year + 1, 1) if month == 12 else (year, month + 1)
    return f"{year}-{month:02d}"


def monthly_trend(txs: list[Transaction]) -> list[dict]:
    totals = defaultdict(lambda: {"in": Decimal(0), "out": Decimal(0)})
    for tx in txs:
        totals[month_key(tx)]["in" if tx.direction == "credit" else "out"] += tx.amount
    return [
        {"month": m, "money_in": money(v["in"]), "money_out": money(v["out"]),
         "net": money(v["in"] - v["out"])}
        for m, v in sorted(totals.items())
    ]


def category_totals(txs: list[Transaction]) -> list[dict]:
    totals = defaultdict(Decimal)
    for tx in txs:
        if tx.direction == "debit":
            totals[tx.category or "Uncategorised"] += tx.amount
    return [{"category": c, "total": money(t)}
            for c, t in sorted(totals.items(), key=lambda kv: kv[1], reverse=True)]


def fees(txs: list[Transaction]) -> dict:
    fee_txs = [t for t in txs if t.direction == "debit" and t.category == "Bank Fees"]
    return {
        "total": money(sum((t.amount for t in fee_txs), Decimal(0))),
        "count": len(fee_txs),
        "items": [{"date": t.date.isoformat(), "description": t.description,
                   "amount": money(t.amount)} for t in fee_txs],
    }


def recurring_debits(txs: list[Transaction]) -> dict:
    groups = defaultdict(list)
    for tx in txs:
        if tx.direction == "debit":
            groups[normalise(tx.description)].append(tx)

    found = []
    for description, items in groups.items():
        months = {month_key(t) for t in items}
        amounts = [t.amount for t in items]
        once_a_month = len(items) <= len(months)
        steady_amount = max(amounts) <= min(amounts) * Decimal("1.10")
        if len(months) >= 2 and once_a_month and steady_amount:
            found.append({
                "description": description,
                "typical_amount": median(amounts),
                "months_seen": len(months),
                "category": items[0].category or "Uncategorised",
            })
    found.sort(key=lambda r: r["typical_amount"], reverse=True)
    monthly_total = sum((r["typical_amount"] for r in found), Decimal(0))
    for r in found:
        r["typical_amount"] = money(r["typical_amount"])
    return {"monthly_total": money(monthly_total), "items": found}


def anomalies(txs: list[Transaction], factor: Decimal = Decimal("2.5"), min_samples: int = 4) -> list[dict]:
    by_merchant = defaultdict(list)
    for tx in txs:
        if tx.direction == "debit":
            by_merchant[normalise(tx.description)].append(tx)

    flagged = []
    for merchant, items in by_merchant.items():
        if len(items) < min_samples:
            continue
        typical = median([t.amount for t in items])
        for t in items:
            if t.amount > typical * factor:
                flagged.append({
                    "date": t.date.isoformat(),
                    "description": t.description,
                    "amount": money(t.amount),
                    "category": t.category or "Uncategorised",
                    "reason": f"More than {factor}x your typical spend at {merchant} ({money(typical)})",
                })
    flagged.sort(key=lambda r: r["date"])
    return flagged


def forecast_next_month(txs: list[Transaction], window: int = 3) -> dict | None:
    spend = defaultdict(lambda: defaultdict(Decimal))
    for tx in txs:
        if tx.direction == "debit":
            spend[month_key(tx)][tx.category or "Uncategorised"] += tx.amount
    months = sorted(spend)[-window:]
    if not months:
        return None

    categories = {c for m in months for c in spend[m]}
    per_category = {
        c: sum((spend[m].get(c, Decimal(0)) for m in months), Decimal(0)) / len(months)
        for c in categories
    }
    return {
        "method": f"average of the last {len(months)} month(s)",
        "next_month": next_month(months[-1]),
        "months_used": len(months),
        "total": money(sum(per_category.values(), Decimal(0))),
        "by_category": [{"category": c, "amount": money(a)}
                        for c, a in sorted(per_category.items(), key=lambda kv: kv[1], reverse=True)],
    }


def build_insights(txs: list[Transaction]) -> dict:
    return {
        "monthly_trend": monthly_trend(txs),
        "category_totals": category_totals(txs),
        "fees": fees(txs),
        "recurring": recurring_debits(txs),
        "anomalies": anomalies(txs),
        "forecast": forecast_next_month(txs),
    }