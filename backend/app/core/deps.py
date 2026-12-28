"""Dependency FastAPI: pengganti middleware auth di Express."""

from typing import Annotated, Any

from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from psycopg import Connection

from app.core.database import get_db
from app.core.errors import AppError
from app.core.security import decode_access_token
from app.repositories import user_repo

_bearer = HTTPBearer(auto_error=False)

Db = Annotated[Connection, Depends(get_db)]


def get_current_user(
    db: Db,
    cred: Annotated[HTTPAuthorizationCredentials | None, Depends(_bearer)],
) -> dict[str, Any]:
    if cred is None:
        raise AppError(401, "BELUM_LOGIN", "Silakan login terlebih dahulu")

    payload = decode_access_token(cred.credentials)
    if payload is None:
        raise AppError(401, "TOKEN_TIDAK_VALID", "Token tidak valid atau sudah kedaluwarsa")

    user = user_repo.get_by_id(db, int(payload["sub"]))
    if user is None or not user["aktif"]:
        raise AppError(401, "TOKEN_TIDAK_VALID", "Akun tidak ditemukan atau nonaktif")
    return user


CurrentUser = Annotated[dict[str, Any], Depends(get_current_user)]


def require_admin(user: CurrentUser) -> dict[str, Any]:
    if user["role"] != "admin":
        raise AppError(403, "BUKAN_ADMIN", "Hanya admin yang dapat melakukan ini")
    return user


AdminUser = Annotated[dict[str, Any], Depends(require_admin)]
