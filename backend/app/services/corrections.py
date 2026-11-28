import json
from pathlib import Path

MAX_CORRECTIONS = 200
CORRECTIONS_PATH = Path(__file__).resolve().parents[2] / "data" / "corrections.json"


def normalise(description: str) -> str:
    return " ".join(description.upper().split())


def load_corrections() -> list[dict]:
    if not CORRECTIONS_PATH.exists():
        return []
    return json.loads(CORRECTIONS_PATH.read_text(encoding="utf-8"))


def save_correction(description: str, category: str) -> None:
    key = normalise(description)
    items = [c for c in load_corrections() if c["description"] != key]
    items.append({"description": key, "category": category})
    items = items[-MAX_CORRECTIONS:]
    CORRECTIONS_PATH.parent.mkdir(parents=True, exist_ok=True)
    CORRECTIONS_PATH.write_text(json.dumps(items, indent=2), encoding="utf-8")


def lookup(description: str) -> str | None:
    key = normalise(description)
    for item in load_corrections():
        if item["description"] == key:
            return item["category"]
    return None