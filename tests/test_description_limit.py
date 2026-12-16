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


def test_create_description_limit():
    payload = {"title": "Розклад", "description": "я" * 2000}
    created = client.post("/items", json=payload)
    assert created.status_code == 201
    assert created.json()["description"] == payload["description"]

    payload["description"] += "я"
    rejected = client.post("/items", json=payload)
    assert rejected.status_code == 422
    assert len(client.get("/items").json()) == 1


def test_patch_description_limit_keeps_last_valid_value():
    item = client.post("/items", json={"title": "Розклад"}).json()
    path = f"/items/{item['id']}"
    valid = "я" * 2000
    assert client.patch(path, json={"description": valid}).status_code == 200
    assert client.patch(path, json={"description": valid + "я"}).status_code == 422
    assert client.get(path).json()["description"] == valid
