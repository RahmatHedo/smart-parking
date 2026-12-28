"""Query tabel users dan pengawas_zona. Satu-satunya tempat SQL untuk user."""

from typing import Any

from app.core.database import DbConnection

_KOLOM = "id, nama, email, password_hash, role, aktif, created_at, updated_at"


def _normalisasi(row: dict[str, Any] | None) -> dict[str, Any] | None:
    if row is not None:
        row["aktif"] = bool(row["aktif"])
    return row


def get_by_id(conn: DbConnection, user_id: int) -> dict[str, Any] | None:
    row = conn.execute(f"SELECT {_KOLOM} FROM users WHERE id = %s", (user_id,)).fetchone()
    return _normalisasi(row)


def get_by_email(conn: DbConnection, email: str) -> dict[str, Any] | None:
    row = conn.execute(
        f"SELECT {_KOLOM} FROM users WHERE email = %s", (email.strip().lower(),)
    ).fetchone()
    return _normalisasi(row)


def create(conn: DbConnection, nama: str, email: str, password_hash: str, role: str) -> dict[str, Any]:
    cur = conn.execute(
        "INSERT INTO users (nama, email, password_hash, role) VALUES (%s, %s, %s, %s)",
        (nama, email.strip().lower(), password_hash, role),
    )
    user = get_by_id(conn, int(cur.lastrowid))
    assert user is not None
    return user


def list_zona_ids(conn: DbConnection, user_id: int) -> list[int]:
    rows = conn.execute(
        "SELECT zona_id FROM pengawas_zona WHERE user_id = %s ORDER BY zona_id", (user_id,)
    ).fetchall()
    return [int(r["zona_id"]) for r in rows]
