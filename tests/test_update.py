from fastapi.testclient import TestClient

from app.main import app
from app.storage import storage

client = TestClient(app)


def test_only_status_changes():
    storage.clear()
    data = {"title": "Збій пошти", "description": "Лист не надходить"}
    original = client.post("/items", json=data).json()
    path = f"/items/{original['id']}"
    response = client.patch(path, json={"status": "done"})
    assert response.status_code == 200
    assert response.json() == client.get(path).json() == {**original, "status": "done"}


def test_unknown_ticket_cannot_be_updated():
    storage.clear()
    assert client.patch("/items/42", json={"title": "Доступ"}).status_code == 404
    assert client.get("/items").json() == []


def test_bad_patch_preserves_ticket():
    storage.clear()
    original = client.post("/items", json={"title": "Доступ"}).json()
    path = f"/items/{original['id']}"
    for invalid in ({"status": "bad"}, {"title": ""}, {"description": None}, {"id": 3}):
        assert client.patch(path, json=invalid).status_code == 422
    assert client.get(path).json() == original
