from typing import Any

from app.core.config import settings
from app.core.database import DbConnection
from app.core.errors import AppError
from app.core.rate_limit import login_limiter
from app.core.security import DUMMY_HASH, create_access_token, verify_password
from app.repositories import user_repo
from app.schemas.auth import TokenOut, UserOut


def login(conn: DbConnection, email: str, password: str, ip: str | None) -> TokenOut:
    key = f"{email.strip().lower()}|{ip or '-'}"
    login_limiter.cek(key)

    user = user_repo.get_by_email(conn, email)
    hash_dicek = user["password_hash"] if user else DUMMY_HASH
    password_cocok = verify_password(password, hash_dicek)

    if user is None or not password_cocok:
        login_limiter.catat_gagal(key)
        raise AppError(401, "LOGIN_GAGAL", "Email atau password salah")

    if not user["aktif"]:
        raise AppError(403, "AKUN_NONAKTIF", "Akun ini sudah dinonaktifkan. Hubungi admin.")

    login_limiter.reset(key)
    return TokenOut(
        access_token=create_access_token(user["id"], user["role"]),
        expires_in=settings.JWT_EXPIRE_JAM * 3600,
    )


def profil(conn: DbConnection, user: dict[str, Any]) -> UserOut:
    return UserOut(
        id=user["id"],
        nama=user["nama"],
        email=user["email"],
        role=user["role"],
        aktif=user["aktif"],
        zona_ids=user_repo.list_zona_ids(conn, user["id"]),
    )
