from fastapi.testclient import TestClient

from app.db import connection as db
from app.main import app


def test_create_and_list_monitor(tmp_path, monkeypatch):
    monkeypatch.setattr(db, "DATABASE_PATH", tmp_path / "test.db")

    with TestClient(app) as client:
        response = client.post(
            "/api/monitors",
            json={
                "origin": "gru",
                "destination": "rec",
                "date_flight": "2027-03-15",
                "price_target": 800.50,
            },
        )

        assert response.status_code == 201
        assert response.json()["origin"] == "GRU"
        assert response.json()["destination"] == "REC"
        assert response.json()["currency"] == "BRL"

        listed = client.get("/api/monitors")
        assert listed.status_code == 200
        assert len(listed.json()) == 1
        assert listed.json()[0]["date_flight"] == "2027-03-15"


def test_reject_invalid_monitor(tmp_path, monkeypatch):
    monkeypatch.setattr(db, "DATABASE_PATH", tmp_path / "test.db")

    with TestClient(app) as client:
        response = client.post(
            "/api/monitors",
            json={
                "origin": "GRU",
                "destination": "GRU",
                "date_flight": "2027-03-15",
                "price_target": 0,
            },
        )

        assert response.status_code == 422
        assert client.get("/api/monitors").json() == []
