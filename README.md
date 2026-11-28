# RandRadar

![CI](https://github.com/PotsoLjay/RandRadar/actions/workflows/ci.yml/badge.svg)

Upload a South African bank statement and RandRadar shows you where your money goes.

**Live demo:** https://randradar.onrender.com

The demo runs on a free server that sleeps when nobody is using it, so the first load can take about a minute.

![RandRadar dashboard](docs/dashboard.png)

## What it does

- Detects which bank a CSV statement came from and turns it into one clean format
- Puts every transaction in a category, using keyword rules first and a small machine learning model for merchants the rules don't know
- Learns from corrections. Change a category and the model retrains
- Shows money in and out per month, spending by category, recurring debits, bank fees, unusual spending and a forecast for next month

It also works on a phone:

<img src="docs/dashboard-mobile.png" width="260" alt="RandRadar on a phone">

## How it works

```
CSV upload
  -> bank detection and parsing   (one parser class per bank)
  -> categorising                 (your corrections > rules > ML model)
  -> insights                     (trends, fees, recurring, anomalies, forecast)
  -> JSON API
  -> React dashboard
```

Some choices worth explaining:

- **Money is stored as `Decimal`, not `float`**, so cents never drift.
- **Each bank is one class** with `detect()` and `parse()`. Adding a bank means adding one file and registering it. Nothing else changes.
- **Rules run before the model.** The model only handles what the rules miss, and if it is less than 50% sure the transaction stays "Uncategorised" instead of guessing.
- **Unusual spending is judged per merchant.** A transaction is flagged when it is more than 2.5 times the median for that merchant, so regular fuel and Uber trips don't trigger it.
- **Privacy:** statements are processed in memory and never stored. The only thing saved is your category corrections.

## Tech stack

Python 3.13, FastAPI, pydantic, scikit-learn, React, Vite, Docker, GitHub Actions, Render.

## Run it locally

Backend:

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate        # Mac/Linux: source .venv/bin/activate
pip install -r requirements.txt
python -m uvicorn app.main:app --reload
```

Frontend, in a second terminal:

```bash
cd frontend
npm install
npm run dev
```

Open http://localhost:5173 and click "Try the demo statement".

Run the tests (48 of them) from the `backend` folder:

```bash
python -m pytest
```

## API

| Endpoint          | What it does                                                |
| ----------------- | ----------------------------------------------------------- |
| `POST /upload`    | Parses a statement and returns the categorised transactions |
| `POST /analyse`   | Returns the insights for a statement                        |
| `POST /correct`   | Saves a category correction and retrains the model          |
| `GET /categories` | Lists the categories                                        |
| `GET /health`     | Health check                                                |

Interactive docs are at `/docs`.

## Limitations

- The two bank formats are realistic but made up. Real bank exports will differ, so each real bank needs its own parser. PDF statements aren't supported yet.
- The model is trained on a merchant list I wrote, not on real statements, so I don't claim an accuracy figure for it.
- Every credit is labelled "Income", so a refund from a shop counts as income.
- Corrections match the exact merchant text, so "KFC MENLYN" and "KFC SANDTON" are separate. On the live demo, corrections are shared by all visitors and reset when the server restarts.
- The forecast is a plain average of the last three months, so a half-finished month pulls it down.
- Recurring debits need at least two months of data.
- All the data in this repo is synthetic. There is no real bank data in it.

## What's next

- Parsers for real bank exports and PDF statements
- Per-user corrections
- Handling refunds and transfers properly
