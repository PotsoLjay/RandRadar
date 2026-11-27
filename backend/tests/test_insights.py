from decimal import Decimal
from fastapi.testclient import TestClient
from app.main import app
from app.parsers.bank1 import Bank1Parser
from app.services.demo_data import generate_bank1_csv
from app.services.hybrid import categorise_transaction
from app.services.insights import build_insights

client = TestClient(app)


def demo_transactions():
    txs = Bank1Parser().parse(generate_bank1_csv())
    for tx in txs:
        tx.category = categorise_transaction(tx.description, tx.direction)
    return txs


def test_monthly_trend_covers_three_months():
    trend = build_insights(demo_transactions())["monthly_trend"]
    assert [m["month"] for m in trend] == ["2026-08", "2026-09", "2026-10"]
    assert all(Decimal(m["money_in"]) == Decimal("18000.00") for m in trend)


def test_fees_are_detected():
    fees = build_insights(demo_transactions())["fees"]
    assert fees["count"] == 3
    assert fees["total"] == "207.00"


def test_recurring_debits_found_and_groceries_excluded():
    recurring = build_insights(demo_transactions())["recurring"]
    names = {r["description"] for r in recurring["items"]}
    assert {"NETFLIX", "SPOTIFY", "VODACOM CONTRACT", "MONTHLY ACCOUNT FEE"} <= names
    assert "WOOLWORTHS SANDTON" not in names
    assert "UBER TRIP" not in names


def test_big_grocery_shop_is_flagged_as_anomaly():
    flagged = build_insights(demo_transactions())["anomalies"]
    assert any(a["amount"] == "4200.00" and a["category"] == "Groceries" for a in flagged)


def test_normal_spending_is_not_flagged():
    flagged = build_insights(demo_transactions())["anomalies"]
    assert len(flagged) == 1
    assert not any(a["description"] in ("ENGEN FUEL", "UBER TRIP") for a in flagged)


def test_forecast_is_average_of_monthly_spend():
    insights = build_insights(demo_transactions())
    forecast = insights["forecast"]
    assert forecast["next_month"] == "2026-11"
    assert forecast["months_used"] == 3
    average = sum(Decimal(m["money_out"]) for m in insights["monthly_trend"]) / 3
    assert abs(Decimal(forecast["total"]) - average) <= Decimal("0.02")


def test_empty_statement_gives_no_forecast():
    assert build_insights([])["forecast"] is None


def test_analyse_endpoint():
    content = generate_bank1_csv().encode()
    res = client.post("/analyse", files={"file": ("demo.csv", content, "text/csv")})
    assert res.status_code == 200
    body = res.json()
    assert body["bank"] == "bank1"
    assert set(body["insights"]) == {"monthly_trend", "category_totals", "fees",
                                     "recurring", "anomalies", "forecast"}