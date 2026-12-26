from contextlib import asynccontextmanager
from datetime import date
import os
import re
import secrets
import sqlite3

from dotenv import load_dotenv
from fastapi import Depends, FastAPI, HTTPException, status
from pydantic import BaseModel, Field, field_validator
from starlette.middleware.sessions import SessionMiddleware

from auth.main import UserResponse, require_authenticated_user, router as auth_router
from app.db.connection import get_db, initialize_database
from app.travelpayouts import (
    TravelPayoutsError,
    TravelPayoutsNotConfigured,
    UnknownAirportError,
    validate_trip,
)

load_dotenv(dotenv_path=os.path.join(os.path.dirname(__file__), "..", "..", ".env"))

@asynccontextmanager
async def lifespan(app: FastAPI):
    initialize_database()
    yield

app = FastAPI(title="price_monitor", lifespan=lifespan)
app_env = os.getenv("APP_ENV", "development").lower()
session_secret = os.getenv("SESSION_SECRET")
if not session_secret:
    if app_env == "production":
        raise RuntimeError("SESSION_SECRET must be configured in production")
    session_secret = secrets.token_urlsafe(32)

app.add_middleware(
    SessionMiddleware,
    secret_key=session_secret,
    session_cookie="flight_monitor_session",
    max_age=60 * 60 * 24 * 7,
    same_site="lax",
    https_only=app_env == "production",
)
app.include_router(auth_router)

class MonitorCreate(BaseModel):
    origin: str
    destination: str
    date_flight: date
    price_target: float = Field(gt=0)
    currency: str = "BRL"

    @field_validator("origin", "destination")
    @classmethod
    def normalize_airport_code(cls, value: str) -> str:
        code = value.strip().upper()
        if not re.fullmatch(r"[A-Z]{3}", code):
            raise ValueError("Airport codes must contain three letters")
        return code


    @field_validator("date_flight")
    @classmethod
    def validate_date_flight(cls, value: date) -> date:
        if value < date.today():
            raise ValueError("Flight date must be today or in the future")
        return value


class Monitor(BaseModel):
    id: int
    origin: str
    destination: str
    date_flight: date
    price_target: float
    currency: str
    active: bool
    create_when: str


@app.post("/api/monitors", response_model=Monitor, status_code=status.HTTP_201_CREATED)
def create_monitor(
    monitor: MonitorCreate,
    db: sqlite3.Connection = Depends(get_db),
    user: UserResponse = Depends(require_authenticated_user),
):
    try:
        has_flight = validate_trip(
            monitor.origin,
            monitor.destination,
            monitor.date_flight,
            monitor.currency,
        )
    except UnknownAirportError as error:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail=f"Unknown airport code: {error.code}",
        ) from error
    except TravelPayoutsNotConfigured as error:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=str(error),
        ) from error
    except TravelPayoutsError as error:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=str(error),
        ) from error

    if not has_flight:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail="No cached flight offer was found for this route and date",
        )

    cursor = db.cursor()
    cursor.execute(
        "INSERT INTO monitors (owner_id, origin, destination, date_flight, price_target, currency) VALUES (?, ?, ?, ?, ?, ?)",
        (user.id, monitor.origin, monitor.destination, monitor.date_flight, monitor.price_target, monitor.currency),
    )
    monitor_id = cursor.lastrowid
    db.commit()

    created_monitor = db.execute(
        "SELECT * FROM monitors WHERE id = ?", (monitor_id,)
    ).fetchone()
    return dict(created_monitor)


@app.get("/api/monitors", response_model=list[Monitor])
def list_monitors(
    db: sqlite3.Connection = Depends(get_db),
    user: UserResponse = Depends(require_authenticated_user),
):
    rows = db.execute(
        "SELECT * FROM monitors WHERE owner_id = ? ORDER BY id", (user.id,)
    ).fetchall()
    return [dict(row) for row in rows]


@app.get("/api/monitors/{monitor_id}", response_model=Monitor)
def get_monitor(
    monitor_id: int,
    db: sqlite3.Connection = Depends(get_db),
    user: UserResponse = Depends(require_authenticated_user),
):
    row = db.execute(
        "SELECT * FROM monitors WHERE id = ? AND owner_id = ?",
        (monitor_id, user.id),
    ).fetchone()
    if row is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Monitor not found",
        )
    return dict(row)
