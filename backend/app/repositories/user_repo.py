"""Query tabel users dan pengawas_zona. Satu-satunya tempat SQL untuk user."""

from typing import Any

from psycopg import Connection

_KOLOM = "id, nama, email, password_hash, role::text AS role, aktif, created_at, updated_at"


def get_by_id(conn: Connection, user_id: int) -> dict[str, Any] | None:
    return conn.execute(f"SELECT {_KOLOM} FROM users WHERE id = %s", (user_id,)).fetchone()


def get_by_email(conn: Connection, email: str) -> dict[str, Any] | None:
    return conn.execute(
        f"SELECT {_KOLOM} FROM users WHERE email = %s", (email.strip().lower(),)
    ).fetchone()


def create(conn: Connection, nama: str, email: str, password_hash: str, role: str) -> dict[str, Any]:
    return conn.execute(
        f"""
        INSERT INTO users (nama, email, password_hash, role)
        VALUES (%s, %s, %s, %s)
        RETURNING {_KOLOM}
        """,
        (nama, email.strip().lower(), password_hash, role),
    ).fetchone()


def list_zona_ids(conn: Connection, user_id: int) -> list[int]:
    rows = conn.execute(
        "SELECT zona_id FROM pengawas_zona WHERE user_id = %s ORDER BY zona_id", (user_id,)
    ).fetchall()
    return [r["zona_id"] for r in rows]
