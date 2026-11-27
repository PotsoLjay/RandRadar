from fastapi import FastAPI, UploadFile, HTTPException
from app.parsers.registry import get_parser
from app.services.hybrid import categorise_transaction
from pydantic import BaseModel
from app.services.training_data import MERCHANTS
from app.services.corrections import save_correction
from app.services.ml_categoriser import retrain

app = FastAPI(title="RandRadar")


@app.get("/health")
def health():
    return {"status": "ok"}

VALID_CATEGORIES = set(MERCHANTS) | {"Income"}


class Correction(BaseModel):
    description: str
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

@app.post("/upload")
async def upload(file: UploadFile):
    raw = await file.read()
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
    
    return {
        "bank": parser.name,
        "count": len(transactions),
        "transactions": transactions,
    }