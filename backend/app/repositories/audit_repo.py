"""Pencatatan audit log (tabel append-only)."""

import json
from typing import Any

from app.core.database import DbConnection


def catat(
    conn: DbConnection,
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
            json.dumps(sebelum, ensure_ascii=False, default=str) if sebelum is not None else None,
            json.dumps(sesudah, ensure_ascii=False, default=str) if sesudah is not None else None,
            alasan,
        ),
    )
