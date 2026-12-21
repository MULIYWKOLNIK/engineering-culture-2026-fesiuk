from fastapi.testclient import TestClient

from app.main import app
from app.storage import storage

client = TestClient(app)


def test_search_title_with_status_and_empty_query():
    storage.clear()
    for title, status in [
        ("Немає wifi", "new"),
        ("WiFi у залі", "done"),
        ("Мережа", "done"),
    ]:
        response = client.post(
            "/items", json={"title": title, "description": "wifi", "status": status}
        )
        assert response.status_code == 201

    def titles(**params):
        response = client.get("/items", params=params)
        assert response.status_code == 200
        return [item["title"] for item in response.json()]

    assert titles(q="WiFi") == ["Немає wifi", "WiFi у залі"]
    assert titles(q="ifi", status="done") == ["WiFi у залі"]
    assert titles(q="ЗАЛІ") == ["WiFi у залі"]
    assert titles(q="") == titles() == ["Немає wifi", "WiFi у залі", "Мережа"]
    assert titles(q="кабель") == []
