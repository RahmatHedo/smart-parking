"""Koneksi MySQL / MariaDB (XAMPP) memakai PyMySQL + connection pool ringan.

- Sesi koneksi selalu diatur `time_zone = '+00:00'` dan `STRICT_TRANS_TABLES`.
- Kolom DATETIME disimpan dalam UTC; saat dibaca otomatis dikembalikan sebagai
  `datetime` ber-`tzinfo=timezone.utc`, dan saat ditulis menerima `datetime`
  ber-zona waktu apa pun lalu menormalisasinya ke UTC.
- Koneksi berjalan dalam mode autocommit. Operasi tulis multi-langkah wajib
  dibungkus `with conn.transaction():`.
"""

from collections.abc import Iterator
from contextlib import ExitStack, contextmanager
from datetime import datetime, timezone
from queue import Empty, Full, LifoQueue
from typing import Any
from urllib.parse import unquote, urlparse

import pymysql
from pymysql.constants import FIELD_TYPE
from pymysql.converters import conversions as default_conversions, convert_datetime
from pymysql.cursors import DictCursor

from app.core.config import settings


def _parse_utc_datetime(val: str | bytes) -> datetime | None:
    if isinstance(val, bytes):
        val = val.decode("utf-8")
    parsed = convert_datetime(val)
    if isinstance(parsed, datetime):
        return parsed.replace(tzinfo=timezone.utc)
    return None


def _escape_tz_datetime(val: datetime, mapping: dict | None = None) -> str:
    if val.tzinfo is None:
        raise ValueError("datetime yang dikirim ke database wajib memiliki tzinfo")
    utc_naive = val.astimezone(timezone.utc).replace(tzinfo=None)
    return f"'{utc_naive.strftime('%Y-%m-%d %H:%M:%S')}'"


_CONVERSIONS = default_conversions.copy()
_CONVERSIONS[FIELD_TYPE.DATETIME] = _parse_utc_datetime
_CONVERSIONS[FIELD_TYPE.TIMESTAMP] = _parse_utc_datetime
_CONVERSIONS[datetime] = _escape_tz_datetime


def parse_mysql_url(url: str) -> dict[str, Any]:
    u = urlparse(url)
    if u.scheme not in ("mysql", "mysql+pymysql", "mariadb"):
        raise ValueError(f"Skema DATABASE_URL harus mysql://, bukan {u.scheme!r}")
    db_name = (u.path or "").lstrip("/")
    return {
        "host": u.hostname or "127.0.0.1",
        "port": u.port or 3306,
        "user": unquote(u.username) if u.username else "root",
        "password": unquote(u.password) if u.password else "",
        "database": db_name or None,
    }


def connect_raw(url: str, *, connect_timeout: int = 3) -> pymysql.connections.Connection:
    cfg = parse_mysql_url(url)
    return pymysql.connect(
        **cfg,
        charset="utf8mb4",
        cursorclass=DictCursor,
        autocommit=True,
        connect_timeout=connect_timeout,
        conv=_CONVERSIONS,
        init_command=(
            "SET SESSION time_zone = '+00:00', "
            "sql_mode = 'STRICT_TRANS_TABLES,ERROR_FOR_DIVISION_BY_ZERO,NO_ENGINE_SUBSTITUTION'"
        ),
    )


class DbConnection:
    """Pembungkus koneksi PyMySQL dengan `.execute()` dan `.transaction()`."""

    def __init__(self, raw: pymysql.connections.Connection):
        self.raw = raw
        self._tx_depth = 0

    def execute(self, sql: str, params: tuple | list | dict | None = None) -> DictCursor:
        cur = self.raw.cursor()
        cur.execute(sql, params)
        return cur

    @contextmanager
    def transaction(self) -> Iterator[None]:
        if self._tx_depth == 0:
            self.raw.autocommit(False)
            self._tx_depth = 1
            try:
                yield
                self.raw.commit()
            except Exception:
                self.raw.rollback()
                raise
            finally:
                self._tx_depth = 0
                self.raw.autocommit(True)
        else:
            sp = f"sp_{self._tx_depth}"
            self._tx_depth += 1
            self.execute(f"SAVEPOINT {sp}")
            try:
                yield
                self.execute(f"RELEASE SAVEPOINT {sp}")
            except Exception:
                self.execute(f"ROLLBACK TO SAVEPOINT {sp}")
                raise
            finally:
                self._tx_depth -= 1

    def ensure_alive(self) -> None:
        self.execute("SELECT 1")

    def close(self) -> None:
        try:
            self.raw.close()
        except Exception:
            pass


class MySQLPool:
    def __init__(self, url: str, max_size: int = 10):
        self.url = url
        self._idle: LifoQueue[DbConnection] = LifoQueue(maxsize=max_size)
        self._closed = False

    @contextmanager
    def connection(self, timeout: int = 3) -> Iterator[DbConnection]:
        conn: DbConnection | None = None
        try:
            conn = self._idle.get_nowait()
            conn.ensure_alive()
        except Empty:
            conn = DbConnection(connect_raw(self.url, connect_timeout=timeout))
        except Exception:
            if conn is not None:
                conn.close()
            conn = DbConnection(connect_raw(self.url, connect_timeout=timeout))

        try:
            yield conn
        finally:
            if self._closed:
                conn.close()
            else:
                try:
                    self._idle.put_nowait(conn)
                except Full:
                    conn.close()

    def close(self) -> None:
        self._closed = True
        while True:
            try:
                self._idle.get_nowait().close()
            except Empty:
                break


_pool: MySQLPool | None = None


def open_pool() -> MySQLPool:
    global _pool
    if _pool is None:
        _pool = MySQLPool(settings.DATABASE_URL, max_size=10)
    return _pool


def close_pool() -> None:
    global _pool
    if _pool is not None:
        _pool.close()
        _pool = None


def get_pool() -> MySQLPool:
    return open_pool()


def connect_db(url: str) -> DbConnection:
    return DbConnection(connect_raw(url))


class LazyDbConnection:
    """Meminjam koneksi dari pool hanya saat query pertama dijalankan."""

    def __init__(self, stack: ExitStack):
        self._stack = stack
        self._conn: DbConnection | None = None

    def _ambil(self) -> DbConnection:
        if self._conn is None:
            self._conn = self._stack.enter_context(get_pool().connection())
        return self._conn

    def __getattr__(self, name: str) -> Any:
        return getattr(self._ambil(), name)


def get_db() -> Iterator[DbConnection]:
    with ExitStack() as stack:
        yield LazyDbConnection(stack)  # type: ignore[misc]
