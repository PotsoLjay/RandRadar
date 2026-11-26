from pathlib import Path
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)
FIXTURES = Path(__file__).parent / "fixtures"


def upload(filename: str):
    content = (FIXTURES / filename).read_bytes()
    return client.post("/upload", files={"file": (filename, content, "text/csv")})


def test_health():
    assert client.get("/health").json() == {"status": "ok"}


def test_upload_bank1():
    res = upload("bank1_sample.csv")
    assert res.status_code == 200
    body = res.json()
    assert body["bank"] == "bank1"
    assert body["count"] == 6


def test_upload_bank2():
    res = upload("bank2_sample.csv")
    assert res.status_code == 200
    body = res.json()
    assert body["bank"] == "bank2"
    assert body["count"] == 5


def test_both_banks_return_same_shape():
    a = upload("bank1_sample.csv").json()["transactions"][0]
    b = upload("bank2_sample.csv").json()["transactions"][0]
    assert set(a.keys()) == set(b.keys())


def test_unknown_format_is_rejected():
    res = client.post("/upload", files={"file": ("x.csv", b"foo,bar\n1,2", "text/csv")})
    assert res.status_code == 400