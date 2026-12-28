"""Koneksi PostgreSQL memakai psycopg 3 + connection pool.

Pool berjalan dalam mode autocommit: query baca langsung jalan, sedangkan
operasi tulis di service wajib dibungkus `with conn.transaction():`.
"""

from collections.abc import Iterator
from contextlib import ExitStack
from typing import Any

from psycopg import Connection
from psycopg.rows import dict_row
from psycopg_pool import ConnectionPool

from app.core.config import settings

_pool: ConnectionPool | None = None


def open_pool() -> ConnectionPool:
    global _pool
    if _pool is None:
        _pool = ConnectionPool(
            settings.DATABASE_URL,
            min_size=0,
            max_size=10,
            timeout=3,
            open=False,
            kwargs={"row_factory": dict_row, "autocommit": True},
        )
        _pool.open(wait=False)
    return _pool


def close_pool() -> None:
    global _pool
    if _pool is not None:
        _pool.close()
        _pool = None


def get_pool() -> ConnectionPool:
    return open_pool()


class LazyDbConnection:
    """Meminjam koneksi dari pool hanya saat benar-benar dipakai.

    Dengan ini validasi Pydantic (422), cek JWT (401), dan rate limit (429)
    tidak perlu menyentuh database terlebih dahulu.
    """

    def __init__(self, stack: ExitStack):
        self._stack = stack
        self._conn: Connection | None = None

    def _ambil(self) -> Connection:
        if self._conn is None:
            self._conn = self._stack.enter_context(get_pool().connection())
        return self._conn

    def __getattr__(self, name: str) -> Any:
        return getattr(self._ambil(), name)


def get_db() -> Iterator[Connection]:
    """Dependency FastAPI: meminjamkan maksimal satu koneksi per request."""
    with ExitStack() as stack:
        yield LazyDbConnection(stack)  # type: ignore[misc]
