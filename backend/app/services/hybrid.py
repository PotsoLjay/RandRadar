from app.services.categoriser import categorise
from app.services.ml_categoriser import predict

CONFIDENCE_THRESHOLD = 0.5


def categorise_transaction(description: str, direction: str) -> str:
    category = categorise(description, direction)
    if category != "Uncategorised":
        return category
    label, confidence = predict(description)
    return label if confidence >= CONFIDENCE_THRESHOLD else "Uncategorised"