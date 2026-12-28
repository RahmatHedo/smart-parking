"""Runner migrasi SQL sederhana untuk MySQL / MariaDB (tanpa ORM).

Menjalankan file `db/migrations/NNNN_*.sql` yang belum tercatat di tabel
`schema_migrations` secara berurutan. Setiap blok statement dipisahkan oleh
penanda `-- //@SPLIT`.
"""

from pathlib import Path

from app.core.database import connect_db

MIGRATIONS_DIR = Path(__file__).resolve().parents[2] / "db" / "migrations"


def daftar_file() -> list[Path]:
    return sorted(MIGRATIONS_DIR.glob("[0-9][0-9][0-9][0-9]_*.sql"))


def _pecah_statement(sql: str) -> list[str]:
    hasil: list[str] = []
    for blok in sql.split("-- //@SPLIT"):
        baris_aktif = [
            b for b in blok.splitlines() if b.strip() and not b.strip().startswith("--")
        ]
        bersih = "\n".join(baris_aktif).strip()
        if bersih.endswith(";"):
            bersih = bersih[:-1].strip()
        if bersih:
            hasil.append(bersih)
    return hasil


def migrate(database_url: str, cetak=print) -> list[str]:
    diterapkan: list[str] = []
    conn = connect_db(database_url)
    try:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS schema_migrations (
              versi           VARCHAR(128) PRIMARY KEY,
              diterapkan_pada DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
            """
        )
        sudah = {r["versi"] for r in conn.execute("SELECT versi FROM schema_migrations").fetchall()}

        for file in daftar_file():
            versi = file.stem
            if versi in sudah:
                continue
            sql = file.read_text(encoding="utf-8")
            for stmt in _pecah_statement(sql):
                conn.execute(stmt)
            conn.execute("INSERT INTO schema_migrations (versi) VALUES (%s)", (versi,))
            diterapkan.append(versi)
            cetak(f"  diterapkan: {versi}")
    finally:
        conn.close()

    if not diterapkan:
        cetak("  tidak ada migrasi baru")
    return diterapkan
