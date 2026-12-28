"""Runner migrasi SQL sederhana (pengganti Alembic karena proyek tanpa ORM).

Menjalankan file `db/migrations/NNNN_*.sql` yang belum tercatat di tabel
`schema_migrations`, berurutan, masing-masing dalam satu transaksi.
"""

from pathlib import Path

import psycopg

MIGRATIONS_DIR = Path(__file__).resolve().parents[2] / "db" / "migrations"


def daftar_file() -> list[Path]:
    return sorted(MIGRATIONS_DIR.glob("[0-9][0-9][0-9][0-9]_*.sql"))


def migrate(database_url: str, cetak=print) -> list[str]:
    diterapkan: list[str] = []
    with psycopg.connect(database_url, autocommit=True) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS schema_migrations (
              versi          text PRIMARY KEY,
              diterapkan_pada timestamptz NOT NULL DEFAULT now()
            )
            """
        )
        sudah = {r[0] for r in conn.execute("SELECT versi FROM schema_migrations")}

        for file in daftar_file():
            versi = file.stem
            if versi in sudah:
                continue
            sql = file.read_text(encoding="utf-8")
            with conn.transaction():
                conn.execute(sql)
                conn.execute("INSERT INTO schema_migrations (versi) VALUES (%s)", (versi,))
            diterapkan.append(versi)
            cetak(f"  diterapkan: {versi}")

    if not diterapkan:
        cetak("  tidak ada migrasi baru")
    return diterapkan
