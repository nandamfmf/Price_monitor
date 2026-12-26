from fastapi.testclient import TestClient

from app.db import connection as db
from app.main import app


def test_get_monitor_by_id(tmp_path, monkeypatch):
    monkeypatch.setattr(db, "DATABASE_PATH", tmp_path / "test.db")
    monkeypatch.setattr("app.main.validate_trip", lambda *args: True)

    with TestClient(app) as client:
        client.post(
            "/api/signup",
            json={"name": "Test User", "email": "test@example.com", "password": "password123"},
        )
        signin = client.post(
            "/api/signin",
            json={"email": "test@example.com", "password": "password123"},
        )
        assert signin.status_code == 200

        created = client.post(
            "/api/monitors",
            json={
                "origin": "GRU",
                "destination": "REC",
                "date_flight": "2099-03-15",
                "price_target": 800,
            },
        )

        monitor_id = created.json()["id"]
        response = client.get(f"/api/monitors/{monitor_id}")
        missing = client.get("/api/monitors/999")

    assert created.status_code == 201
    assert response.status_code == 200
    assert response.json()["id"] == monitor_id
    assert missing.status_code == 404