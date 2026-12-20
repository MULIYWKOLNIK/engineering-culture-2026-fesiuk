import io
import json
from datetime import datetime

import pytest
from fastapi.testclient import TestClient

from app.main import app, storage
from app.observability import Metrics, handler


@pytest.fixture
def events(monkeypatch):
    output = io.StringIO()
    monkeypatch.setattr(handler, "stream", output)
    return lambda: [json.loads(line) for line in output.getvalue().splitlines()]


def test_correlation_and_codes(events):
    client = TestClient(app)
    before = client.get("/metrics").json()
    created = client.post("/items", json={"title": "private title"})
    invalid = client.post("/items", json={"title": ""})
    after = client.get("/metrics").json()
    assert after["requests_total"] == before["requests_total"] + 3
    assert after["errors_total"] == before["errors_total"]
    rows = events()
    requests = [row for row in rows if row["event"] == "request"]
    assert len({row["request_id"] for row in requests}) == 4
    assert all(
        datetime.fromisoformat(row["ts"]).utcoffset().total_seconds() == 0 for row in requests
    )
    assert requests[1]["request_id"] == created.headers["X-Request-ID"]
    assert requests[2]["request_id"] == invalid.headers["X-Request-ID"]
    assert requests[2]["level"] == "warning"
    assert requests[2]["status"] == 422
    assert "private title" not in str(rows)
    assert (
        next(row for row in rows if row["event"] == "item.created")["request_id"]
        == requests[1]["request_id"]
    )


def test_unhandled_exception(events, monkeypatch):
    def broken():
        raise RuntimeError("private details")

    monkeypatch.setattr(storage, "list_all", broken)
    client = TestClient(app, raise_server_exceptions=False)
    before = client.get("/metrics").json()
    response = client.get("/items")
    assert response.status_code == 500
    assert client.get("/metrics").json()["errors_total"] == before["errors_total"] + 1
    failures = [e for e in events() if e.get("status") == 500]
    assert len(failures) == 1
    assert failures[0]["level"] == "error"
    assert failures[0]["exception"] == "RuntimeError"
    assert failures[0]["request_id"] == response.headers["X-Request-ID"]
    assert "private details" not in str(failures)
    with pytest.raises(RuntimeError):
        TestClient(app).get("/items")


def test_nearest_rank():
    metrics = Metrics()
    assert metrics.snapshot()["duration_ms_p95"] == 0
    for n in range(20, 0, -1):
        metrics.record(200, n)
    assert metrics.snapshot()["duration_ms_p95"] == 19
