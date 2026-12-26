from fastapi.testclient import TestClient

from app.db import connection as db
from app.main import app


def _signup(client: TestClient, email: str) -> None:
    response = client.post(
        "/api/signup",
        json={"name": "Test User", "email": email, "password": "password123"},
    )
    assert response.status_code == 201, response.text


def test_monitor_endpoints_require_a_session(tmp_path, monkeypatch):
    monkeypatch.setattr(db, "DATABASE_PATH", tmp_path / "test.db")

    with TestClient(app) as client:
        assert client.get("/api/monitors").status_code == 401
        assert client.get("/api/monitors/1").status_code == 401
        assert client.post(
            "/api/monitors",
            json={
                "origin": "GRU",
                "destination": "REC",
                "date_flight": "2099-03-15",
                "price_target": 800,
            },
        ).status_code == 401


def test_signin_creates_session_and_signout_clears_it(tmp_path, monkeypatch):
    monkeypatch.setattr(db, "DATABASE_PATH", tmp_path / "test.db")

    with TestClient(app) as client:
        _signup(client, "person@example.com")
        response = client.post(
            "/api/signin",
            json={"email": "person@example.com", "password": "password123"},
        )

        assert response.status_code == 200
        assert "httponly" in response.headers["set-cookie"].lower()
        assert client.get("/api/auth/me").json()["email"] == "person@example.com"

        assert client.post("/api/signout").status_code == 204
        assert client.get("/api/auth/me").status_code == 401


def test_monitor_data_is_scoped_to_owner(tmp_path, monkeypatch):
    monkeypatch.setattr(db, "DATABASE_PATH", tmp_path / "test.db")

    with TestClient(app) as first_client, TestClient(app) as second_client:
        _signup(first_client, "first@example.com")
        _signup(second_client, "second@example.com")
        assert first_client.post(
            "/api/signin",
            json={"email": "first@example.com", "password": "password123"},
        ).status_code == 200
        assert second_client.post(
            "/api/signin",
            json={"email": "second@example.com", "password": "password123"},
        ).status_code == 200

        with monkeypatch.context() as patcher:
            patcher.setattr("app.main.validate_trip", lambda *args: True)
            created = first_client.post(
                "/api/monitors",
                json={
                    "origin": "GRU",
                    "destination": "REC",
                    "date_flight": "2099-03-15",
                    "price_target": 800,
                },
            )

        assert created.status_code == 201, created.text
        monitor_id = created.json()["id"]
        assert len(first_client.get("/api/monitors").json()) == 1
        assert second_client.get("/api/monitors").json() == []
        assert first_client.get(f"/api/monitors/{monitor_id}").status_code == 200
        assert second_client.get(f"/api/monitors/{monitor_id}").status_code == 404


def test_database_migrates_existing_monitors_table(tmp_path, monkeypatch):
    monkeypatch.setattr(db, "DATABASE_PATH", tmp_path / "legacy.db")
    with db.get_connection() as connection:
        connection.execute(
            """CREATE TABLE monitors (
                id INTEGER PRIMARY KEY,
                origin TEXT NOT NULL,
                destination TEXT NOT NULL,
                date_flight TEXT NOT NULL,
                price_target REAL NOT NULL,
                currency TEXT NOT NULL DEFAULT 'BRL',
                active INTEGER NOT NULL DEFAULT 1,
                create_when TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )"""
        )

    db.initialize_database()

    with db.get_connection() as connection:
        columns = {row["name"] for row in connection.execute("PRAGMA table_info(monitors)")}
    assert "owner_id" in columns