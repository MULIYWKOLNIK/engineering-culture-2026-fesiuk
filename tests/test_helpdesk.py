from fastapi.testclient import TestClient

from app.main import app
from app.storage import storage

client = TestClient(app)


def test_filter_and_sort_after_resolving_ticket():
    storage.clear()
    first = client.post("/items", json={"title": "Пошта"}).json()
    client.post("/items", json={"title": "Розклад"})
    last = client.post("/items", json={"title": "Вхід", "status": "done"}).json()
    response = client.patch(f"/items/{first['id']}", json={"status": "done"})
    assert response.status_code == 200
    result = client.get("/items?status=done&sort=-created_at")
    assert result.status_code == 200
    assert [row["id"] for row in result.json()] == [last["id"], first["id"]]


def test_invalid_requests_do_not_create_tickets():
    storage.clear()
    assert client.post("/items", json={"title": ""}).status_code == 422
    assert client.get("/items?status=missing").status_code == 422
    assert client.get("/items?sort=--created_at").status_code == 422
    assert client.get("/items/999").status_code == 404
    assert client.get("/items").json() == []
