import hashlib
import hmac
import re
import secrets
import sqlite3

from fastapi import APIRouter, Depends, HTTPException, Request, status
from pydantic import BaseModel, Field, field_validator

from app.db.connection import get_db


PASSWORD_ITERATIONS = 600_000
EMAIL_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
router = APIRouter(prefix="/api", tags=["auth"])


def _normalize_email(value: str) -> str:
    email = value.strip().lower()
    if not EMAIL_PATTERN.fullmatch(email):
        raise ValueError("Enter a valid email address")
    return email


def _hash_password(password: str) -> str:
    salt = secrets.token_bytes(16)
    digest = hashlib.pbkdf2_hmac(
        "sha256", password.encode("utf-8"), salt, PASSWORD_ITERATIONS
    )
    return f"pbkdf2_sha256${PASSWORD_ITERATIONS}${salt.hex()}${digest.hex()}"


def _verify_password(password: str, encoded_hash: str) -> bool:
    try:
        algorithm, iterations_text, salt_hex, digest_hex = encoded_hash.split("$")
        if algorithm != "pbkdf2_sha256":
            return False
        iterations = int(iterations_text)
        salt = bytes.fromhex(salt_hex)
        expected_digest = bytes.fromhex(digest_hex)
        if iterations < 1 or not salt or not expected_digest:
            return False
    except (AttributeError, TypeError, ValueError):
        return False

    actual_digest = hashlib.pbkdf2_hmac(
        "sha256", password.encode("utf-8"), salt, iterations
    )
    return hmac.compare_digest(actual_digest, expected_digest)


class SignupRequest(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    email: str
    password: str = Field(min_length=8, max_length=128)

    @field_validator("name", mode="before")
    @classmethod
    def normalize_name(cls, value: str) -> str:
        name = value.strip()
        if not name:
            raise ValueError("Name is required")
        return name

    @field_validator("email")
    @classmethod
    def normalize_email(cls, value: str) -> str:
        return _normalize_email(value)


class SigninRequest(BaseModel):
    email: str
    password: str = Field(min_length=1, max_length=128)

    @field_validator("email")
    @classmethod
    def normalize_email(cls, value: str) -> str:
        return _normalize_email(value)


class UserResponse(BaseModel):
    id: int
    name: str
    email: str


class SigninResponse(BaseModel):
    message: str
    user: UserResponse


def require_authenticated_user(
    request: Request, db: sqlite3.Connection = Depends(get_db)
) -> UserResponse:
    user_id = request.session.get("user_id")
    if not isinstance(user_id, int):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required",
        )

    user = db.execute(
        "SELECT id, name, email FROM users WHERE id = ?", (user_id,)
    ).fetchone()
    if user is None:
        request.session.clear()
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required",
        )

    return UserResponse(id=user["id"], name=user["name"], email=user["email"])


@router.post("/signup", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
def signup(payload: SignupRequest, db: sqlite3.Connection = Depends(get_db)) -> UserResponse:
    password_hash = _hash_password(payload.password)
    try:
        cursor = db.execute(
            "INSERT INTO users (name, email, password_hash) VALUES (?, ?, ?)",
            (payload.name, payload.email, password_hash),
        )
        db.commit()
    except sqlite3.IntegrityError as error:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="An account with this email already exists",
        ) from error

    return UserResponse(id=cursor.lastrowid, name=payload.name, email=payload.email)


@router.post("/signin", response_model=SigninResponse)
def signin(
    payload: SigninRequest,
    request: Request,
    db: sqlite3.Connection = Depends(get_db),
) -> SigninResponse:
    user = db.execute(
        "SELECT id, name, email, password_hash FROM users WHERE email = ?",
        (payload.email,),
    ).fetchone()

    if user is None or not _verify_password(payload.password, user["password_hash"]):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
        )

    request.session.clear()
    request.session["user_id"] = user["id"]

    return SigninResponse(
        message="Signed in successfully",
        user=UserResponse(id=user["id"], name=user["name"], email=user["email"]),
    )


@router.post("/signout", status_code=status.HTTP_204_NO_CONTENT)
def signout(request: Request) -> None:
    request.session.clear()


@router.get("/auth/me", response_model=UserResponse)
def current_user(
    user: UserResponse = Depends(require_authenticated_user),
) -> UserResponse:
    return user