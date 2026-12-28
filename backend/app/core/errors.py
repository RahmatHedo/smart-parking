"""Format error seragam: {"error": {"kode", "pesan", "detail"}} (PRD bagian 11)."""

import logging
from typing import Any

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from psycopg import OperationalError
from psycopg_pool import PoolTimeout
from starlette.exceptions import HTTPException as StarletteHTTPException

log = logging.getLogger("app.errors")

_KODE_HTTP = {
    400: "PERMINTAAN_TIDAK_VALID",
    401: "BELUM_LOGIN",
    403: "AKSES_DITOLAK",
    404: "TIDAK_DITEMUKAN",
    405: "METODE_TIDAK_DIIZINKAN",
    409: "KONFLIK",
    429: "TERLALU_BANYAK_PERMINTAAN",
}


class AppError(Exception):
    def __init__(self, status_code: int, kode: str, pesan: str, detail: Any = None):
        super().__init__(pesan)
        self.status_code = status_code
        self.kode = kode
        self.pesan = pesan
        self.detail = detail


def error_body(kode: str, pesan: str, detail: Any = None) -> dict:
    return {"error": {"kode": kode, "pesan": pesan, "detail": detail}}


def register_error_handlers(app: FastAPI) -> None:
    @app.exception_handler(AppError)
    async def _app_error(_: Request, exc: AppError):
        return JSONResponse(
            status_code=exc.status_code, content=error_body(exc.kode, exc.pesan, exc.detail)
        )

    @app.exception_handler(RequestValidationError)
    async def _validation_error(_: Request, exc: RequestValidationError):
        detail = [
            {"lokasi": list(e.get("loc", [])), "pesan": e.get("msg"), "tipe": e.get("type")}
            for e in exc.errors()
        ]
        return JSONResponse(
            status_code=422,
            content=error_body("VALIDASI_GAGAL", "Format request tidak valid", detail),
        )

    @app.exception_handler(StarletteHTTPException)
    async def _http_error(_: Request, exc: StarletteHTTPException):
        kode = _KODE_HTTP.get(exc.status_code, f"HTTP_{exc.status_code}")
        pesan = exc.detail if isinstance(exc.detail, str) else kode
        return JSONResponse(
            status_code=exc.status_code, content=error_body(kode, pesan), headers=exc.headers
        )

    @app.exception_handler(PoolTimeout)
    @app.exception_handler(OperationalError)
    async def _db_unavailable(_: Request, exc: Exception):
        log.error("database tidak tersedia: %s", exc)
        return JSONResponse(
            status_code=503,
            content=error_body("DATABASE_TIDAK_TERSEDIA", "Database sedang tidak dapat dihubungi"),
        )

    @app.exception_handler(Exception)
    async def _unhandled(_: Request, exc: Exception):
        log.exception("kesalahan tidak tertangani", exc_info=exc)
        return JSONResponse(
            status_code=500,
            content=error_body("KESALAHAN_SERVER", "Terjadi kesalahan pada server"),
        )
