import os
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, UploadFile, HTTPException
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from app.parsers.registry import get_parser
from app.services.hybrid import categorise_transaction
from app.services.insights import build_insights
from app.services.training_data import MERCHANTS
from app.services.corrections import save_correction
from app.services.ml_categoriser import get_model, retrain

MAX_UPLOAD_BYTES = 2_000_000  # 2 MB is plenty for a CSV statement


@asynccontextmanager
async def lifespan(app: FastAPI):
    get_model()  # train once at startup so the first request is fast
    yield


app = FastAPI(title="RandRadar", lifespan=lifespan)


@app.get("/health")
def health():
    return {"status": "ok"}


VALID_CATEGORIES = set(MERCHANTS) | {"Income"}


class Correction(BaseModel):
    description: str = Field(min_length=1, max_length=100)
    category: str


@app.get("/categories")
def categories():
    return sorted(VALID_CATEGORIES)


@app.post("/correct")
def correct(body: Correction):
    if body.category not in VALID_CATEGORIES:
        raise HTTPException(status_code=422, detail=f"Unknown category: {body.category}")
    save_correction(body.description, body.category)
    retrain()
    return {"status": "saved", "description": body.description, "category": body.category}


async def read_statement(file: UploadFile):
    raw = await file.read(MAX_UPLOAD_BYTES + 1)
    if len(raw) > MAX_UPLOAD_BYTES:
        raise HTTPException(status_code=413, detail="File too large (2 MB limit)")
    try:
        content = raw.decode("utf-8-sig")
    except UnicodeDecodeError:
        raise HTTPException(status_code=400, detail="File must be a UTF-8 text/CSV file")

    try:
        parser = get_parser(content)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    try:
        transactions = parser.parse(content)
    except (KeyError, ValueError) as e:
        raise HTTPException(status_code=422, detail=f"Could not read statement rows: {e}")

    for tx in transactions:
        tx.category = categorise_transaction(tx.description, tx.direction)
    return parser, transactions


@app.post("/upload")
async def upload(file: UploadFile):
    parser, transactions = await read_statement(file)
    return {
        "bank": parser.name,
        "count": len(transactions),
        "transactions": transactions,
    }


@app.post("/analyse")
async def analyse(file: UploadFile):
    parser, transactions = await read_statement(file)
    return {
        "bank": parser.name,
        "count": len(transactions),
        "insights": build_insights(transactions),
    }


# Serve the built dashboard when STATIC_DIR is set (used in the Docker image).
# This must stay last so the API routes above take priority.
_static = os.environ.get("STATIC_DIR")
if _static and Path(_static).is_dir():
    app.mount("/", StaticFiles(directory=_static, html=True), name="frontend")