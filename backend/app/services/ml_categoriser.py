from functools import lru_cache
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from app.services.training_data import build_dataset
from app.services.corrections import load_corrections

CORRECTION_WEIGHT = 10  # each correction counts as 10 training examples


@lru_cache(maxsize=1)
def get_model():
    texts, labels = build_dataset()
    for item in load_corrections():
        texts += [item["description"]] * CORRECTION_WEIGHT
        labels += [item["category"]] * CORRECTION_WEIGHT
    model = make_pipeline(
        TfidfVectorizer(analyzer="char_wb", ngram_range=(2, 4), lowercase=True),
        LogisticRegression(max_iter=1000),
    )
    model.fit(texts, labels)
    return model


def retrain() -> None:
    get_model.cache_clear()


def predict(description: str) -> tuple[str, float]:
    model = get_model()
    probs = model.predict_proba([description.upper()])[0]
    best = int(probs.argmax())
    return str(model.classes_[best]), float(probs[best])