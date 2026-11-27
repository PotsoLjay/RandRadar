from app.services.categoriser import categorise
from app.services.corrections import lookup
from app.services.ml_categoriser import predict

CONFIDENCE_THRESHOLD = 0.5


def categorise_transaction(description: str, direction: str) -> str:
    corrected = lookup(description)
    if corrected:
        return corrected
    category = categorise(description, direction)
    if category != "Uncategorised":
        return category
    label, confidence = predict(description)
    return label if confidence >= CONFIDENCE_THRESHOLD else "Uncategorised"