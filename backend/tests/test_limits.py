from fastapi.testclient import TestClient
from app.main import app
from app.services import corrections
from app.services.demo_data import generate_bank1_csv

client = TestClient(app)


def test_normal_upload_still_works():
    res = client.post("/upload", files={"file": ("a.csv", generate_bank1_csv().encode(), "text/csv")})
    assert res.status_code == 200


def test_oversized_upload_is_rejected():
    big = b"Date,Description,Amount,Balance\n" + b"x" * 2_100_000
    res = client.post("/upload", files={"file": ("big.csv", big, "text/csv")})
    assert res.status_code == 413


def test_overlong_description_is_rejected():
    res = client.post("/correct", json={"description": "A" * 101, "category": "Dining"})
    assert res.status_code == 422


def test_corrections_are_capped():
    for i in range(corrections.MAX_CORRECTIONS + 25):
        corrections.save_correction(f"SHOP {i}", "Shopping")
    assert len(corrections.load_corrections()) == corrections.MAX_CORRECTIONS
    assert corrections.lookup("SHOP 0") is None
    assert corrections.lookup(f"SHOP {corrections.MAX_CORRECTIONS + 24}") == "Shopping"