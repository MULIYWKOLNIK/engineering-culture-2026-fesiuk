import csv
import io

from fastapi.testclient import TestClient

from app.main import app
from app.storage import storage

client = TestClient(app)


def test_summary_counts_statuses():
    storage.clear()
    client.post("/items", json={"title": "Перший"})
    client.post("/items", json={"title": "Другий"})

    assert client.get("/reports/summary").json()["new"] == 2


def test_export_contains_every_item(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    storage.clear()
    items = [
        client.post("/items", json={"title": title}).json()
        for title in ('Заявка, "WiFi"', "Другий")
    ]
    response = client.get("/reports/export.csv")
    assert response.status_code == 200
    assert response.headers["content-type"].startswith("text/csv")
    rows = list(csv.DictReader(io.StringIO(response.text)))
    assert len(rows) == len(items)
    for row, item in zip(rows, items, strict=True):
        assert row["id"] == str(item["id"])
        assert row["title"] == item["title"]
        assert row["status"] == item["status"]
        assert row["created_at"]


def test_empty_export_has_header_and_never_writes_files(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    storage.clear()
    response = client.get("/reports/export.csv", params={"filename": "example.csv"})
    assert response.status_code == 200
    assert list(csv.reader(io.StringIO(response.text))) == [["id", "title", "status", "created_at"]]
    assert list(tmp_path.iterdir()) == []
