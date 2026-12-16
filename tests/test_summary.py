import secrets

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.storage import storage

client = TestClient(app)


@pytest.fixture(autouse=True)
def empty_queue():
    storage.clear()
    yield
    storage.clear()


@pytest.mark.parametrize("value", [None, "", "  "])
def test_summary_disabled_without_configuration(monkeypatch, value):
    if value is None:
        monkeypatch.delenv("INTERNAL_API_KEY", raising=False)
    else:
        monkeypatch.setenv("INTERNAL_API_KEY", value)
    assert client.get("/summary").status_code == 503
    assert client.get("/health").status_code == 200


def test_summary_rejects_missing_or_incorrect_header(monkeypatch):
    monkeypatch.setenv("INTERNAL_API_KEY", secrets.token_hex(32))
    assert client.get("/summary").status_code == 401
    headers = {"X-Internal-Key": secrets.token_hex(32)}
    assert client.get("/summary", headers=headers).status_code == 401


def test_summary_lists_items_and_reads_rotated_key(monkeypatch):
    initial = secrets.token_hex(32)
    monkeypatch.setenv("INTERNAL_API_KEY", initial)
    client.post("/items", json={"title": "Перший запис"})
    headers = {"X-Internal-Key": initial}
    response = client.get("/summary", headers=headers)
    assert response.status_code == 200
    assert "Записів: 1" in response.text
    assert "Перший запис" in response.text
    assert initial not in response.text

    replacement = secrets.token_hex(32)
    monkeypatch.setenv("INTERNAL_API_KEY", replacement)
    assert client.get("/summary", headers=headers).status_code == 401
    assert client.get("/summary", headers={"X-Internal-Key": replacement}).status_code == 200
