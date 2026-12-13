from fastapi.testclient import TestClient

from app.main import app
from app.storage import storage

client = TestClient(app)


def test_delete_only_one_duplicate():
    storage.clear()
    first = client.post("/items", json={"title": "Доступ"}).json()
    duplicate = client.post("/items", json={"title": "Доступ"}).json()
    path = f"/items/{duplicate['id']}"
    response = client.delete(path)
    assert response.status_code == 204
    assert response.content == b""
    assert client.get("/items").json() == [first]
    assert client.get(path).status_code == 404
    assert client.delete(path).status_code == 404
