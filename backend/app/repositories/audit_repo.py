"""Pencatatan audit log (tabel append-only)."""

from typing import Any

from psycopg import Connection
from psycopg.types.json import Jsonb


def catat(
    conn: Connection,
    *,
    user_id: int | None,
    entitas: str,
    entitas_id: Any,
    aksi: str,
    sebelum: dict | None = None,
    sesudah: dict | None = None,
    alasan: str | None = None,
) -> None:
    conn.execute(
        """
        INSERT INTO audit_log (user_id, entitas, entitas_id, aksi, sebelum, sesudah, alasan)
        VALUES (%s, %s, %s, %s, %s, %s, %s)
        """,
        (
            user_id,
            entitas,
            str(entitas_id),
            aksi,
            Jsonb(sebelum) if sebelum is not None else None,
            Jsonb(sesudah) if sesudah is not None else None,
            alasan,
        ),
    )
