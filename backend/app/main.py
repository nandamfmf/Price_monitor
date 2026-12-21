from contextlib import asynccontextmanager
import re
import sqlite3
from datetime import date
from decimal import Decimal
from typing import Annotated

from fastapi import Depends, FastAPI, HTTPException, status
from pydantic import BaseModel, Field, ValidationInfo, field_validator

from app.db.connection import get_db, initialize_database


@asynccontextmanager
async def lifespan(_app: FastAPI):
    initialize_database()
    yield


app = FastAPI(title="Price Monitor API", lifespan=lifespan)
Database = Annotated[sqlite3.Connection, Depends(get_db)]


class MonitorCreate(BaseModel):
    origin: str = Field(min_length=3, max_length=3)
    destination: str = Field(min_length=3, max_length=3)
    date_flight: date
    price_target: Decimal = Field(gt=0, max_digits=10, decimal_places=2)
    currency: str = Field(default="BRL", min_length=3, max_length=3)

    @field_validator("origin", "destination", "currency")
    @classmethod
    def normalize_code(cls, value: str) -> str:
        value = value.strip().upper()
        if not re.fullmatch(r"[A-Z]{3}", value):
            raise ValueError("Use um código de três letras.")
        return value

    @field_validator("destination")
    @classmethod
    def destination_must_differ(
        cls, value: str, info: ValidationInfo
    ) -> str:
        if info.data.get("origin") == value:
            raise ValueError("Origem e destino devem ser diferentes.")
        return value


class MonitorResponse(BaseModel):
    id: int
    origin: str
    destination: str
    date_flight: date
    price_target: Decimal
    currency: str
    active: bool
    create_when: str


@app.post(
    "/api/monitors",
    response_model=MonitorResponse,
    status_code=status.HTTP_201_CREATED,
    tags=["monitors"],
)
def create_monitor(monitor: MonitorCreate, db: Database) -> dict:
    cursor = db.execute(
        """
        INSERT INTO monitors (
            origin, destination, date_flight, price_target, currency, create_when
        )
        VALUES (?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
        """,
        (
            monitor.origin,
            monitor.destination,
            monitor.date_flight.isoformat(),
            str(monitor.price_target),
            monitor.currency,
        ),
    )
    db.commit()
    row = db.execute(
        "SELECT * FROM monitors WHERE id = ?",
        (cursor.lastrowid,),
    ).fetchone()
    if row is None:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Não foi possível carregar o monitoramento criado.",
        )
    return dict(row)


@app.get("/api/monitors", response_model=list[MonitorResponse], tags=["monitors"])
def list_monitors(db: Database) -> list[dict]:
    rows = db.execute("SELECT * FROM monitors ORDER BY id DESC").fetchall()
    return [dict(row) for row in rows]


@app.get("/health", tags=["health"])
def health_check(db: Database) -> dict[str, str]:
    db.execute("SELECT 1")
    return {"status": "ok"}
