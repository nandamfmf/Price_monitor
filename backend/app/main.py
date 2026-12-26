from contextlib import asynccontextmanager
from datetime import date
import re
import sqlite3

from fastapi import Depends, FastAPI, status
from pydantic import BaseModel, Field, field_validator

from auth.main import router as auth_router
from app.db.connection import get_db, initialize_database

@asynccontextmanager
async def lifespan(app: FastAPI):
    initialize_database()
    yield

app = FastAPI(title="price_monitor", lifespan=lifespan)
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
def create_monitor(monitor: MonitorCreate, db: sqlite3.Connection = Depends(get_db)):
    cursor = db.cursor()
    cursor.execute(
        "INSERT INTO monitors (origin, destination, date_flight, price_target, currency) VALUES (?, ?, ?, ?, ?)",
        (monitor.origin, monitor.destination, monitor.date_flight, monitor.price_target, monitor.currency),
    )
    monitor_id = cursor.lastrowid
    db.commit()

    created_monitor = db.execute(
        "SELECT * FROM monitors WHERE id = ?", (monitor_id,)
    ).fetchone()
    return dict(created_monitor)


@app.get("/api/monitors", response_model=list[Monitor])
def list_monitors(db: sqlite3.Connection = Depends(get_db)):
    rows = db.execute("SELECT * FROM monitors ORDER BY id").fetchall()
    return [dict(row) for row in rows]
