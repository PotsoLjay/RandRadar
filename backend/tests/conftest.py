import pytest
from app.services import corrections
from app.services.ml_categoriser import retrain


@pytest.fixture(autouse=True)
def no_real_corrections(tmp_path, monkeypatch):
    monkeypatch.setattr(corrections, "CORRECTIONS_PATH", tmp_path / "corrections.json")
    retrain()
    yield
    retrain()