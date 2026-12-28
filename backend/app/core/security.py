"""Hash password, JWT dashboard, API key worker, dan signed URL foto."""

import hashlib
import secrets
from datetime import datetime, timedelta, timezone
from typing import Any

import bcrypt
import jwt

from app.core.config import settings

_ALGORITMA = "HS256"


# ---------- Password ----------

def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")


def verify_password(password: str, password_hash: str) -> bool:
    try:
        return bcrypt.checkpw(password.encode("utf-8"), password_hash.encode("utf-8"))
    except ValueError:
        return False


# Dipakai saat email tidak ditemukan agar waktu respons login tetap mirip.
DUMMY_HASH = hash_password(secrets.token_urlsafe(16))


# ---------- JWT dashboard ----------

def create_access_token(user_id: int, role: str) -> str:
    sekarang = datetime.now(timezone.utc)
    payload = {
        "sub": str(user_id),
        "role": role,
        "tipe": "akses",
        "iat": sekarang,
        "exp": sekarang + timedelta(hours=settings.JWT_EXPIRE_JAM),
    }
    return jwt.encode(payload, settings.JWT_SECRET, algorithm=_ALGORITMA)


def decode_access_token(token: str) -> dict[str, Any] | None:
    try:
        payload = jwt.decode(token, settings.JWT_SECRET, algorithms=[_ALGORITMA])
    except jwt.PyJWTError:
        return None
    if payload.get("tipe") != "akses":
        return None
    return payload


# ---------- API key worker ----------

def generate_api_key() -> str:
    return "spk_" + secrets.token_urlsafe(32)


def hash_api_key(api_key: str) -> str:
    # API key acak berentropi tinggi, jadi SHA-256 cukup (tidak perlu bcrypt).
    return hashlib.sha256(api_key.encode("utf-8")).hexdigest()


# ---------- Signed URL foto ----------

def create_foto_token(path: str) -> str:
    sekarang = datetime.now(timezone.utc)
    payload = {
        "tipe": "foto",
        "path": path,
        "exp": sekarang + timedelta(minutes=settings.FOTO_URL_EXPIRE_MENIT),
    }
    return jwt.encode(payload, settings.JWT_SECRET, algorithm=_ALGORITMA)


def decode_foto_token(token: str) -> str | None:
    try:
        payload = jwt.decode(token, settings.JWT_SECRET, algorithms=[_ALGORITMA])
    except jwt.PyJWTError:
        return None
    if payload.get("tipe") != "foto":
        return None
    return payload.get("path")
