import datetime as dt
import random
from decimal import Decimal
from pathlib import Path


def _money(value: float) -> Decimal:
    return Decimal(str(round(value, 2)))


def generate_bank1_csv(months: int = 3, seed: int = 7, start_year: int = 2026, start_month: int = 8) -> str:
    rng = random.Random(seed)
    rows: list[tuple[dt.date, str, Decimal]] = []

    for i in range(months):
        index = start_month - 1 + i
        year, month = start_year + index // 12, index % 12 + 1
        day = lambda d: dt.date(year, month, d)
        last_month = i == months - 1

        rows.append((day(25), "SALARY ACME PTY LTD", Decimal("18000.00")))
        rows.append((day(3), "NETFLIX", Decimal("-199.00")))
        rows.append((day(5), "SPOTIFY", Decimal("-79.99")))
        rows.append((day(10), "VODACOM CONTRACT", Decimal("-399.00")))
        rows.append((day(28), "MONTHLY ACCOUNT FEE", Decimal("-69.00")))

        for _ in range(6):
            shop = rng.choice(["WOOLWORTHS SANDTON", "CHECKERS HYPER", "PICK N PAY MENLYN"])
            rows.append((day(rng.randint(1, 27)), shop, -_money(rng.uniform(150, 900))))
        for _ in range(5):
            rows.append((day(rng.randint(1, 27)), "UBER TRIP", -_money(rng.uniform(45, 180))))
        for _ in range(2):
            rows.append((day(rng.randint(1, 27)), "ENGEN FUEL", -_money(rng.uniform(600, 950))))
        for _ in range(3):
            rows.append((day(rng.randint(1, 27)), "KFC MENLYN", -_money(rng.uniform(80, 140))))
        if rng.random() < 0.6:
            rows.append((day(rng.randint(1, 27)), "TAKEALOT.COM", -_money(rng.uniform(300, 1200))))
        if last_month:
            rows.append((day(15), "CHECKERS HYPER", Decimal("-4200.00")))

    rows.sort(key=lambda r: r[0])
    balance = Decimal("8000.00")
    lines = ["Date,Description,Amount,Balance"]
    for date, desc, amount in rows:
        balance += amount
        lines.append(f"{date.isoformat()},{desc},{amount},{balance}")
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    target = Path(__file__).resolve().parents[2] / "tests" / "fixtures" / "bank1_demo_3months.csv"
    target.write_text(generate_bank1_csv(), encoding="utf-8")
    print(f"Wrote {target}")